import { useState } from "react";
import axios from "axios";
import Header from "./components/Header";
import Footer from "./components/Footer";
import EvaluationForm from "./components/EvaluationForm";
import ResultsPanel from "./components/ResultsPanel";

function App() {
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  const handleSubmit = async (vacante, pdfFile) => {
    setError(null);
    setResult(null);
    setLoading(true);

    const formData = new FormData();
    formData.append("pdf", pdfFile);
    formData.append("vacante", vacante);

    try {
      const response = await axios.post("/api/evaluar", formData, {
        headers: { "Content-Type": "multipart/form-data" },
      });
      setResult(response.data);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "Error al evaluar el candidato. Verifica la conexión con el servidor.",
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-blue-50">
      <Header />

      <main className="max-w-4xl mx-auto px-6 py-8 space-y-8">
        <EvaluationForm onSubmit={handleSubmit} loading={loading} />

        {error && (
          <div className="p-4 bg-red-50 border border-red-200 rounded-xl flex items-start gap-3">
            <svg className="w-5 h-5 text-red-500 shrink-0 mt-0.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
            <p className="text-sm text-red-700">{error}</p>
          </div>
        )}

        {result && !result.es_curriculum_valido && (
          <div className="p-5 bg-amber-50 border border-amber-300 rounded-xl flex items-start gap-3">
            <svg className="w-6 h-6 text-amber-500 shrink-0 mt-0.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-2.5L13.732 4.5c-.77-.833-2.694-.833-3.464 0L3.34 16.5c-.77.833.192 2.5 1.732 2.5z" />
            </svg>
            <div>
              <p className="text-sm font-semibold text-amber-800">
                El documento subido no parece ser una hoja de vida.
              </p>
              <p className="text-sm text-amber-700 mt-1">
                Por favor verifica el archivo y sube un currículum válido en formato PDF.
              </p>
            </div>
          </div>
        )}

        <ResultsPanel result={result} />
      </main>

      <Footer />
    </div>
  );
}

export default App;
