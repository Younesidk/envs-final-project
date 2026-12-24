/** The observed period, chosen in the header of a page and remembered by the others. */

import { createContext, type ReactNode, useContext } from 'react'

import type { BilingualText } from '../language/LanguageProvider'
import { useStoredChoice } from './useStoredChoice'

/** A period that ends now, and how finely its timeline is cut. */
export interface Period {
  id: PeriodId
  label: BilingualText
  hours: number
  sliceMinutes: number
}

export type PeriodId = '1h' | '6h' | '24h' | '7d' | '30d'

interface PeriodChoice {
  period: Period
  choosePeriod: (id: PeriodId) => void
}

// Each timeline gets between 12 and 30 slices: enough to see a movement, and few enough
// for the bars to stay readable on a projector.
export const PERIODS: readonly Period[] = [
  { id: '1h', label: ['Dernière heure', '1 hour'], hours: 1, sliceMinutes: 5 },
  { id: '6h', label: ['6 heures', '6 hours'], hours: 6, sliceMinutes: 15 },
  { id: '24h', label: ['24 heures', '24 hours'], hours: 24, sliceMinutes: 60 },
  { id: '7d', label: ['7 jours', '7 days'], hours: 168, sliceMinutes: 360 },
  { id: '30d', label: ['30 jours', '30 days'], hours: 720, sliceMinutes: 1440 },
]
const DEFAULT_PERIOD_ID: PeriodId = '24h'
const PERIOD_KEY = 'veille.period'

const PeriodContext = createContext<PeriodChoice | null>(null)

/** Give the chosen period to every component inside. */
export function PeriodProvider({ children }: { children: ReactNode }) {
  const [periodId, choosePeriod] = useStoredChoice({
    storage: 'session',
    key: PERIOD_KEY,
    choices: PERIODS.map((period) => period.id),
    defaultChoice: DEFAULT_PERIOD_ID,
  })
  const period = PERIODS.find((candidate) => candidate.id === periodId) ?? PERIODS[0]

  return <PeriodContext value={{ period, choosePeriod }}>{children}</PeriodContext>
}

/** Return the chosen period, and the function that changes it. */
export function usePeriod(): PeriodChoice {
  const choice = useContext(PeriodContext)
  if (choice === null) throw new Error('usePeriod needs a <PeriodProvider> around it')
  return choice
}
