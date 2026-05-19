import { useState } from "react";

/**
 * Formulario de evaluación: descripción de vacante + subida de PDF + submit.
 * @param {{ onSubmit: (vacante: string, pdfFile: File) => Promise<void>, loading: boolean }} props
 */
export default function EvaluationForm({ onSubmit, loading }) {
  const MAX_CHARS = 500;
  const [vacante, setVacante] = useState("");
  const [pdfFile, setPdfFile] = useState(null);
  const [localError, setLocalError] = useState(null);

  const handleSubmit = (e) => {
    e.preventDefault();
    setLocalError(null);

    if (!pdfFile) {
      setLocalError("Por favor selecciona un archivo PDF del currículum.");
      return;
    }
    if (!vacante.trim()) {
      setLocalError("Por favor describe la vacante.");
      return;
    }
    if (vacante.length > MAX_CHARS) {
      setLocalError(`La descripción de la vacante excede el límite de ${MAX_CHARS} caracteres.`);
      return;
    }

    onSubmit(vacante, pdfFile);
  };

  return (
    <div className="bg-white rounded-2xl shadow-lg border border-gray-100 p-8">
      <h2 className="text-lg font-semibold text-gray-800 mb-6 flex items-center gap-2">
        <svg
          className="w-5 h-5 text-blue-600"
          fill="none"
          viewBox="0 0 24 24"
          stroke="currentColor"
        >
          <path
            strokeLinecap="round"
            strokeLinejoin="round"
            strokeWidth={2}
            d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2"
          />
        </svg>
        Evaluar Candidato
      </h2>

      <form onSubmit={handleSubmit} className="space-y-6">
        {/* Vacante */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Descripción de la Vacante
          </label>
          <textarea
            value={vacante}
            onChange={(e) => setVacante(e.target.value)}
            placeholder="Describe los requisitos del puesto: tecnologías requeridas, años de experiencia, habilidades blandas deseadas, responsabilidades, etc."
            rows={5}
            maxLength={MAX_CHARS}
            className="w-full px-4 py-3 border border-gray-300 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none transition resize-y text-sm"
          />
          <p className={`mt-1 text-xs text-right ${vacante.length > MAX_CHARS * 0.9 ? "text-red-500 font-medium" : "text-gray-400"}`}>
            {vacante.length}/{MAX_CHARS}
          </p>
        </div>

        {/* PDF */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Currículum del Candidato (PDF)
          </label>
          <input
            type="file"
            accept=".pdf"
            onChange={(e) => setPdfFile(e.target.files?.[0] || null)}
            className="w-full text-sm text-gray-500 file:mr-4 file:py-2.5 file:px-6 file:rounded-xl file:border-0 file:text-sm file:font-semibold file:bg-blue-50 file:text-blue-700 hover:file:bg-blue-100 file:cursor-pointer file:transition"
          />
          {pdfFile && (
            <p className="mt-2 text-xs text-green-600 flex items-center gap-1">
              <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
              </svg>
              {pdfFile.name} ({(pdfFile.size / 1024).toFixed(1)} KB)
            </p>
          )}
        </div>

        {/* Submit */}
        <button
          type="submit"
          disabled={loading}
          className="w-full py-3 px-6 bg-gradient-to-r from-blue-600 to-indigo-700 text-white font-semibold rounded-xl shadow-md hover:shadow-lg hover:from-blue-700 hover:to-indigo-800 focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 outline-none transition disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
        >
          {loading ? (
            <>
              <svg className="animate-spin w-5 h-5" fill="none" viewBox="0 0 24 24">
                <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
              </svg>
              Analizando candidato...
            </>
          ) : (
            <>
              <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
              </svg>
              Evaluar Idoneidad
            </>
          )}
        </button>
      </form>

      {/* Error local */}
      {localError && (
        <div className="mt-6 p-4 bg-red-50 border border-red-200 rounded-xl flex items-start gap-3">
          <svg className="w-5 h-5 text-red-500 shrink-0 mt-0.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
          </svg>
          <p className="text-sm text-red-700">{localError}</p>
        </div>
      )}
    </div>
  );
}
