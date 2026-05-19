"""
Sistema Inteligente de Preselección de Talento Humano - API Backend
Arquitectura híbrida: LLM (extracción semántica) + Regresión Logística (score de idoneidad)
"""

import json
import os
import re
import tempfile
from pathlib import Path
from typing import Optional

import joblib
import pdfplumber
from dotenv import load_dotenv
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from openai import OpenAI
from pydantic import BaseModel

# ---------------------------------------------------------------------------
# Configuración
# ---------------------------------------------------------------------------
load_dotenv()

app = FastAPI(
    title="Sistema de Preselección de Talento",
    description="API para evaluar idoneidad de candidatos usando IA híbrida (LLM + ML)",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------------
# Carga del modelo de Regresión Logística
# ---------------------------------------------------------------------------
MODEL_PATH = Path(__file__).parent.parent.parent / "packages" / "ai_training" / "logistic_model.pkl"

model = None
if MODEL_PATH.exists():
    model = joblib.load(MODEL_PATH)
    print(f"[OK] Modelo cargado desde {MODEL_PATH}")
else:
    print(f"[WARN] Modelo no encontrado en {MODEL_PATH}. Ejecuta train.py primero.")

# ---------------------------------------------------------------------------
# Cliente LLM (OpenAI compatible)
# ---------------------------------------------------------------------------
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4o-mini")

llm_client = OpenAI(api_key=OPENAI_API_KEY, base_url=OPENAI_BASE_URL) if OPENAI_API_KEY else None

# ---------------------------------------------------------------------------
# System Prompt del LLM (EXACTAMENTE como fue especificado)
# ---------------------------------------------------------------------------
SYSTEM_PROMPT = """Eres un motor de inferencia analítico especializado en preselección de talento tecnológico. No eres un asistente conversacional.

Tu tarea es doble:
1. VALIDACIÓN: Determinar si el documento de entrada es realmente un Currículum Vitae (CV) o perfil profesional. Un trabajo universitario técnico, una tarea, un artículo, una receta o un manual técnico NO son CVs. Un CV debe parecer el perfil de una persona.
2. EVALUACIÓN: Si es un CV válido, extraer las métricas de compatibilidad.

REGLA DE FORMATO DE SALIDA:
- NO incluyas saludos ni texto antes o después del JSON.
- NO uses formato Markdown (no incluyas ```json ni ```).
- Devuelve única y exclusivamente un objeto JSON válido con la siguiente estructura estricta:

{
  "es_curriculum_valido": (boolean), // true si el documento es un perfil personal/CV. false si es un trabajo escolar, manual, artículo, etc.
  "nivel_coincidencia_tecnologia_principal": (float entre 0.0 y 1.0), // Usa 0.0 si el CV es inválido.
  "nivel_coincidencia_herramientas_secundarias": (float entre 0.0 y 1.0), // Usa 0.0 si el CV es inválido.
  "anios_experiencia_relevante": (integer), // Usa 0 si el CV es inválido o no menciona experiencia.
  "nivel_habilidades_blandas": (float entre 0.0 y 1.0), // Usa 0.0 si el CV es inválido.
  "justificacion_narrativa": (string) // Si es un CV válido, justifica los puntajes (máx 50 palabras). Si es INVÁLIDO (false), explica por qué el documento no es un CV (ej. "El documento es un informe de un proyecto de hardware, no el currículum de una persona").
}"""


def build_user_prompt(vacante: str, curriculum: str) -> str:
    """Construye el prompt de usuario con la vacante y el currículum."""
    return f"""VACANTE:
{vacante}

CURRÍCULUM:
{curriculum}"""


# ---------------------------------------------------------------------------
# Extracción de texto de PDF
# ---------------------------------------------------------------------------
def extract_text_from_pdf(file_path: str) -> str:
    """Extrae el texto completo de un archivo PDF usando pdfplumber."""
    text_parts = []
    try:
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text_parts.append(page_text)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error al procesar el PDF: {str(e)}")

    full_text = "\n".join(text_parts).strip()
    if not full_text:
        raise HTTPException(status_code=400, detail="No se pudo extraer texto del PDF. ¿El archivo contiene texto o solo imágenes?")

    return full_text


# ---------------------------------------------------------------------------
# Limpieza de respuesta JSON del LLM
# ---------------------------------------------------------------------------
def extract_json_from_llm_response(raw_text: str) -> dict:
    """Extrae un objeto JSON válido de la respuesta del LLM, limpiando markdown."""
    # Intentar parse directo
    try:
        return json.loads(raw_text)
    except json.JSONDecodeError:
        pass

    # Buscar bloque JSON en markdown ```json ... ```
    match = re.search(r"```(?:json)?\s*([\s\S]*?)```", raw_text)
    if match:
        try:
            return json.loads(match.group(1))
        except json.JSONDecodeError:
            pass

    # Buscar primer { ... } válido
    match = re.search(r"\{[\s\S]*\}", raw_text)
    if match:
        try:
            return json.loads(match.group(0))
        except json.JSONDecodeError:
            pass

    raise HTTPException(status_code=500, detail="No se pudo extraer JSON válido de la respuesta del LLM")


# ---------------------------------------------------------------------------
# Modelos de datos
# ---------------------------------------------------------------------------
class EvaluationResult(BaseModel):
    score_idoneidad: float
    justificacion: str
    competencias: dict
    es_curriculum_valido: bool
    raw_llm_response: Optional[dict] = None


# ---------------------------------------------------------------------------
# Endpoint principal
# ---------------------------------------------------------------------------
@app.post("/api/evaluar", response_model=EvaluationResult)
async def evaluar_candidato(
    pdf: UploadFile = File(..., description="PDF del currículum del candidato"),
    vacante: str = Form(..., description="Descripción textual de la vacante"),
):
    """
    Evalúa la idoneidad de un candidato para una vacante.

    Flujo:
    1. Recibe el PDF del CV y la descripción de la vacante.
    2. Extrae el texto del PDF.
    3. Envía ambos al LLM para obtener un vector de competencias estandarizado.
    4. Pasa el vector por el modelo de Regresión Logística para obtener el score.
    5. Devuelve el score probabilístico y la justificación narrativa.
    """
    # Validar extensión
    if not pdf.filename or not pdf.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="El archivo debe ser un PDF")

    # Validar vacante
    if not vacante or not vacante.strip():
        raise HTTPException(status_code=400, detail="La descripción de la vacante es requerida")

    if len(vacante) > 500:
        raise HTTPException(
            status_code=400,
            detail=f"La descripción de la vacante excede el límite de 500 caracteres ({len(vacante)} actuales).",
        )

    # Validar LLM configurado
    if llm_client is None:
        raise HTTPException(
            status_code=500,
            detail="API key del LLM no configurada. Define OPENAI_API_KEY en el archivo .env",
        )

    # 1. Guardar PDF temporal y extraer texto
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        content = await pdf.read()
        tmp.write(content)
        tmp_path = tmp.name

    try:
        curriculum_text = extract_text_from_pdf(tmp_path)
    finally:
        os.unlink(tmp_path)

    # 2. Llamar al LLM para extraer competencias
    try:
        llm_response = llm_client.chat.completions.create(
            model=LLM_MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": build_user_prompt(vacante, curriculum_text)},
            ],
            temperature=0.1,  # Baja temperatura para respuestas determinísticas
        )
        raw_content = llm_response.choices[0].message.content
        if raw_content is None:
            raise HTTPException(status_code=500, detail="El LLM no devolvió contenido")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al comunicarse con el LLM: {str(e)}")

    # 3. Parsear respuesta del LLM
    competencias = extract_json_from_llm_response(raw_content)

    # Validar campos requeridos
    required_fields = [
        "es_curriculum_valido",
        "nivel_coincidencia_tecnologia_principal",
        "nivel_coincidencia_herramientas_secundarias",
        "anios_experiencia_relevante",
        "nivel_habilidades_blandas",
        "justificacion_narrativa",
    ]
    for field in required_fields:
        if field not in competencias:
            raise HTTPException(
                status_code=500,
                detail=f"Respuesta del LLM incompleta: falta el campo '{field}'",
            )

    # 3.5. Validar si el documento es realmente un CV
    es_cv = bool(competencias["es_curriculum_valido"])

    if not es_cv:
        # Documento no es un CV: devolver score 0 y la justificación del LLM
        return EvaluationResult(
            score_idoneidad=0.0,
            justificacion=competencias["justificacion_narrativa"],
            competencias={
                "tecnologia_principal": 0.0,
                "herramientas_secundarias": 0.0,
                "experiencia": 0,
                "habilidades_blandas": 0.0,
            },
            es_curriculum_valido=False,
            raw_llm_response=competencias,
        )

    # 4. Inferencia con el modelo de Regresión Logística
    if model is not None:
        # Construir vector de entrada en el orden que espera el modelo
        features = [
            [
                float(competencias["nivel_coincidencia_tecnologia_principal"]),
                float(competencias["nivel_coincidencia_herramientas_secundarias"]),
                int(competencias["anios_experiencia_relevante"]),
                float(competencias["nivel_habilidades_blandas"]),
            ]
        ]
        # predict_proba devuelve [prob_clase_0, prob_clase_1]
        proba = model.predict_proba(features)
        score = float(proba[0][1])  # Probabilidad de la clase positiva (apto)
    else:
        # Fallback: score heurístico simple si el modelo no está disponible
        score = (
            float(competencias["nivel_coincidencia_tecnologia_principal"]) * 0.4
            + float(competencias["nivel_coincidencia_herramientas_secundarias"]) * 0.2
            + min(int(competencias["anios_experiencia_relevante"]) / 10.0, 1.0) * 0.25
            + float(competencias["nivel_habilidades_blandas"]) * 0.15
        )

    return EvaluationResult(
        score_idoneidad=round(score, 4),
        justificacion=competencias["justificacion_narrativa"],
        competencias={
            "tecnologia_principal": competencias["nivel_coincidencia_tecnologia_principal"],
            "herramientas_secundarias": competencias["nivel_coincidencia_herramientas_secundarias"],
            "experiencia": competencias["anios_experiencia_relevante"],
            "habilidades_blandas": competencias["nivel_habilidades_blandas"],
        },
        es_curriculum_valido=True,
        raw_llm_response=competencias,
    )


# ---------------------------------------------------------------------------
# Health check
# ---------------------------------------------------------------------------
@app.get("/api/health")
async def health_check():
    return {
        "status": "ok",
        "model_loaded": model is not None,
        "llm_configured": llm_client is not None,
    }


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
