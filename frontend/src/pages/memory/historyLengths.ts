/** How far back the memory page can look. */

import type { BilingualText } from '../../language/LanguageProvider'

export type HistoryId = '30d' | '90d' | '365d'

interface HistoryLength {
  id: HistoryId
  days: number
  label: BilingualText
}

/** The choices, from the shortest to the longest. The API accepts one year at most. */
export const HISTORY_LENGTHS: readonly HistoryLength[] = [
  { id: '30d', days: 30, label: ['30 jours', '30 days'] },
  { id: '90d', days: 90, label: ['3 mois', '3 months'] },
  { id: '365d', days: 365, label: ['1 an', '1 year'] },
]

export const DEFAULT_HISTORY_ID: HistoryId = '30d'

/** Return the number of days of a choice. */
export function readHistoryDays(id: HistoryId): number {
  const length = HISTORY_LENGTHS.find((candidate) => candidate.id === id) ?? HISTORY_LENGTHS[0]
  return length.days
}
