import { getScoreColor, getScoreLabel } from "../utils/scores";
import CompetencyBar from "./CompetencyBar";

/**
 * Score circular grande con color según idoneidad.
 */
function ScoreCard({ score }) {
  return (
    <div className={`rounded-2xl shadow-lg border p-8 ${getScoreColor(score)}`}>
      <div className="text-center space-y-4">
        <p className="text-sm font-medium uppercase tracking-wider opacity-75">
          Score de Idoneidad
        </p>
        <div className="text-7xl font-extrabold tracking-tight">
          {(score * 100).toFixed(1)}%
        </div>
        <p className="text-lg font-semibold">{getScoreLabel(score)}</p>
      </div>
    </div>
  );
}

/**
 * Barras de competencia + años de experiencia.
 */
function CompetencyBreakdown({ competencias }) {
  return (
    <div className="bg-white rounded-2xl shadow-lg border border-gray-100 p-8">
      <h3 className="text-lg font-semibold text-gray-800 mb-6 flex items-center gap-2">
        <svg className="w-5 h-5 text-blue-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
            d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
        </svg>
        Desglose de Competencias
      </h3>
      <div className="space-y-4">
        <CompetencyBar label="Tecnología Principal" value={competencias.tecnologia_principal} />
        <CompetencyBar label="Herramientas Secundarias" value={competencias.herramientas_secundarias} />
        <CompetencyBar label="Habilidades Blandas" value={competencias.habilidades_blandas} />
        <div className="flex justify-between items-center py-2">
          <span className="text-sm text-gray-600">Años de Experiencia Relevante</span>
          <span className="font-bold text-lg text-gray-800">
            {competencias.experiencia} años
          </span>
        </div>
      </div>
    </div>
  );
}

/**
 * Tarjeta con la justificación narrativa generada por el LLM.
 */
function JustificationCard({ justificacion, esCurriculumValido = true }) {
  return (
    <div className="bg-white rounded-2xl shadow-lg border border-gray-100 p-8">
      <h3 className="text-lg font-semibold text-gray-800 mb-4 flex items-center gap-2">
        <svg className="w-5 h-5 text-blue-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
            d="M7 8h10M7 12h4m1 8l-4-4H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-3l-4 4z" />
        </svg>
        {esCurriculumValido ? "Justificación del LLM" : "Resultado de la validación"}
      </h3>
      <div className="p-4 bg-gray-50 rounded-xl border border-gray-200">
        <p className="text-sm text-gray-700 leading-relaxed italic">
          "{justificacion}"
        </p>
      </div>
    </div>
  );
}

/**
 * Panel de resultados: score + competencias + justificación.
 * @param {{ result: { score_idoneidad: number, competencias: object, justificacion: string, es_curriculum_valido: boolean } }} props
 */
export default function ResultsPanel({ result }) {
  if (!result) return null;

  const esCV = result.es_curriculum_valido !== false;

  return (
    <div className="space-y-6 animate-fadeIn">
      {esCV && <ScoreCard score={result.score_idoneidad} />}
      {esCV && <CompetencyBreakdown competencias={result.competencias} />}
      <JustificationCard
        justificacion={result.justificacion}
        esCurriculumValido={esCV}
      />
    </div>
  );
}
