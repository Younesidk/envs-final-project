/**
 * The French sentences about alerts, and how each one is said in English.
 *
 * They are written by the backend in `step4_analyse/rising_term_alerts.py`,
 * `step4_analyse/negative_tone_alerts.py` and `step6_store/refinements.py`. When a sentence
 * changes there, change it here too.
 */

import { toEnglishNumber } from './frenchValues'
import { NUMBER, sentence, type SentenceTranslation } from './sentenceTranslation'

const RECENT_WINDOW =
  'au cours (?:de la dernière heure|des \\d+ dernières (?:heures|minutes))'

export const ALERT_SENTENCES: readonly SentenceTranslation[] = [
  sentence(
    `« (.+) » est employé par (${NUMBER}) auteurs ou articles différents (${RECENT_WINDOW}), ` +
      `contre moins de 1 d'habitude\\.`,
    (term, count, window) =>
      `"${term}" was used by ${toEnglishNumber(count)} different authors or articles ` +
      `${sayRecentWindow(window)}, up from fewer than 1 normally.`,
  ),
  sentence(
    `« (.+) » est employé par (${NUMBER}) auteurs ou articles différents (${RECENT_WINDOW}), ` +
      `contre (${NUMBER}) d'habitude \\(× (${NUMBER})\\)\\.`,
    (term, count, window, usualCount, ratio) =>
      `"${term}" was used by ${toEnglishNumber(count)} different authors or articles ` +
      `${sayRecentWindow(window)}, up from the usual ${toEnglishNumber(usualCount)} ` +
      `(× ${toEnglishNumber(ratio)}).`,
  ),
  sentence(
    `(.+) : (${NUMBER}) publications négatives sur (${NUMBER}) analysées (${RECENT_WINDOW}), ` +
      `soit (${NUMBER}) %\\.`,
    (brand, negativeCount, analysedCount, window, percent) =>
      `${brand}: ${toEnglishNumber(negativeCount)} of the ${toEnglishNumber(analysedCount)} ` +
      `publications analysed ${sayRecentWindow(window)} were negative ` +
      `(${toEnglishNumber(percent)}%).`,
  ),
]

export const REFINEMENT_SENTENCES: readonly SentenceTranslation[] = [
  sentence(
    `Signal confirmé par un analyste : ce terme mérite d'être suivi dans la fiche de veille\\.`,
    () => 'Confirmed by an analyst: this term is worth adding to the monitoring plan.',
  ),
  sentence(
    `Alerte rejetée par un analyste : ce terme ne déclenche plus d'alerte\\.`,
    () => 'Rejected by an analyst: this term no longer raises alerts.',
  ),
  // The reason is a note typed by the analyst: it stays in the language they chose.
  sentence(
    `Alerte rejetée par un analyste : ce terme ne déclenche plus d'alerte\\. Motif : (.+)`,
    (reason) =>
      `Rejected by an analyst: this term no longer raises alerts. Reason: ${reason}`,
  ),
]

/** "au cours des 3 dernières heures" gives "in the last 3 hours". */
function sayRecentWindow(frenchWindow: string): string {
  const length = frenchWindow.match(/\d+/)?.[0]
  if (length === undefined) return 'in the last hour'
  const unit = frenchWindow.endsWith('minutes') ? 'minutes' : 'hours'
  return `in the last ${length} ${unit}`
}
