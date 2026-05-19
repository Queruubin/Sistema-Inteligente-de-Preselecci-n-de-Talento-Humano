import { formatValue, getBarWidth } from "../utils/scores";

/**
 * Barra de progreso para una competencia individual.
 * @param {{ label: string, value: number }} props
 */
export default function CompetencyBar({ label, value }) {
  return (
    <div className="space-y-1">
      <div className="flex justify-between text-sm">
        <span className="text-gray-600">{label}</span>
        <span className="font-medium text-gray-800">
          {formatValue(value)}
        </span>
      </div>
      <div className="h-2 bg-gray-200 rounded-full overflow-hidden">
        <div
          className="h-full bg-gradient-to-r from-blue-500 to-indigo-600 rounded-full transition-all duration-500"
          style={{ width: `${getBarWidth(value)}%` }}
        />
      </div>
    </div>
  );
}
