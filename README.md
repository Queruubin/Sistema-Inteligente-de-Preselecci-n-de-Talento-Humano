# Samuel Felipe Castelblanco Tellez

### Para ejecutar el proyecto

1. Frontend: bun install, bun run dev

2. Backend: .\.venv\Scripts\Activate.ps1 -> uvicorn main:app --reload

Si un usuario está en Linux:

- Frontend: bun install, bun run dev
- Backend: source .venv/bin/activate && uvicorn main:app --reload


Para que el proyecto funcione debe agregarse una API KEY de Google AI Studio en el .env con la siguiente estructura.

# Configuración del LLM — Gemini vía OpenAI-compatible endpoint
OPENAI_API_KEY=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx

OPENAI_BASE_URL=https://generativelanguage.googleapis.com/v1beta/openai/

LLM_MODEL=gemini-2.5-flash
