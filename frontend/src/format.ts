import type { EstimateLine } from './types'

export function isPriced(line: EstimateLine) {
  return line.decision !== 'expert_review' && line.cost_low !== null && line.cost_high !== null
}

// Use the same local calendar date in both languages; date-only API values stay unchanged.
export function formatDate(value: string) {
  if (/^\d{4}-\d{2}-\d{2}$/.test(value)) return value
  const date = new Date(value)
  return `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}-${String(date.getDate()).padStart(2, '0')}`
}
