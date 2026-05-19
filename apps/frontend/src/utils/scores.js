/**
 * Utilidades para scores de idoneidad.
 */

/**
 * Devuelve las clases de TailwindCSS según el score.
 */
export const getScoreColor = (score) => {
  if (score >= 0.75) return "text-emerald-600 bg-emerald-50 border-emerald-200";
  if (score >= 0.5) return "text-amber-600 bg-amber-50 border-amber-200";
  return "text-red-600 bg-red-50 border-red-200";
};

/**
 * Devuelve una etiqueta descriptiva según el score.
 */
export const getScoreLabel = (score) => {
  if (score >= 0.75) return "Altamente recomendado";
  if (score >= 0.5) return "Potencialmente apto";
  return "Baja coincidencia";
};

/**
 * Formatea un valor de 0-1 a porcentaje, o años si es > 1.
 */
export const formatValue = (value) => {
  if (typeof value === "number" && value <= 1.0) {
    return `${(value * 100).toFixed(0)}%`;
  }
  return value;
};

/**
 * Calcula el ancho en porcentaje para la barra de competencia.
 */
export const getBarWidth = (value) => {
  if (typeof value === "number" && value <= 1.0) return value * 100;
  return Math.min((value / 15) * 100, 100);
};
