/**
 * Formats a numeric nutrition value with its unit, returning "Not available"
 * when the value is null, undefined, or NaN (never substitutes 0).
 */
export function formatNutrientValue(
  value: number | null | undefined,
  unit: string,
): string {
  if (value === null || value === undefined || Number.isNaN(value)) {
    return 'Not available'
  }
  return `${value} ${unit}`
}
