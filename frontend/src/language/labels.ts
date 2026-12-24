/**
 * Words shown on screen for the codes sent by the API, in French and in English.
 *
 * The API sends "formal"; the user reads "Formelle (presse)" or "Formal (press)".
 * French course terms are the ones of Pr Nacer: *sources formelles / informelles*,
 * *types de veille*. In each pair, French comes first.
 *
 * Example: `say(...TONE_LABELS[item.tone])`.
 */

import type { AlertKind, AlertStatus, SourceType, SourceCredibilityView, Tone } from '../api/types'
import type { BilingualText, Say } from './LanguageProvider'

export const SOURCE_TYPE_LABELS: Record<SourceType, BilingualText> = {
  formal: ['Formelle (presse)', 'Formal (press)'],
  informal: ['Informelle (réseau social)', 'Informal (social network)'],
}

export const TONE_LABELS: Record<Tone, BilingualText> = {
  positive: ['Positive', 'Positive'],
  neutral: ['Neutre', 'Neutral'],
  negative: ['Négative', 'Negative'],
}

export const ALERT_KIND_LABELS: Record<AlertKind, BilingualText> = {
  rising_term: ['Terme en hausse', 'Rising term'],
  negative_tone: ['Tonalité négative', 'Negative sentiment'],
}

export const ALERT_STATUS_LABELS: Record<AlertStatus, BilingualText> = {
  pending: ['À vérifier', 'To review'],
  confirmed: ['Confirmée', 'Confirmed'],
  rejected: ['Rejetée', 'Rejected'],
}

/** The five criteria of "vérifier les sources". */
export type CredibilityCriterion = keyof Pick<
  SourceCredibilityView,
  'reliability' | 'reputation' | 'objectivity' | 'accuracy' | 'freshness'
>

/** In the order of the course. */
export const CREDIBILITY_CRITERIA: readonly CredibilityCriterion[] = [
  'reliability',
  'reputation',
  'objectivity',
  'accuracy',
  'freshness',
]

export const CREDIBILITY_CRITERIA_LABELS: Record<CredibilityCriterion, BilingualText> = {
  reliability: ['Fiabilité', 'Reliability'],
  reputation: ['Réputation', 'Reputation'],
  objectivity: ['Objectivité', 'Objectivity'],
  accuracy: ['Exactitude', 'Accuracy'],
  freshness: ['Actualité', 'Timeliness'],
}

// The four types of the course. The keys are the names used in the watch sheet.
const WATCH_TYPE_ENGLISH_LABELS: Record<string, string | undefined> = {
  technologique: 'Technology',
  concurrentielle: 'Competitive',
  commerciale: 'Commercial',
  sociétale: 'Societal',
}

/**
 * Return a *type de veille* with a capital: "sociétale" gives "Sociétale".
 *
 * The types are written in the watch sheet, so a team may add one that has no English
 * name here. It is then shown as it was written.
 */
export function labelOfWatchType(watchType: string, say: Say): string {
  const frenchLabel = watchType.charAt(0).toUpperCase() + watchType.slice(1)
  return say(frenchLabel, WATCH_TYPE_ENGLISH_LABELS[watchType] ?? frenchLabel)
}
