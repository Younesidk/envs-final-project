/**
 * Says in English what the backend writes in French: alerts, suggestions and briefs.
 *
 * The backend saves these sentences in French in the database. They follow fixed patterns,
 * so the app recognises them and says the same thing in English. Nothing is guessed: a
 * sentence that follows no known pattern gives null, and is then shown in French.
 */

import type { WatchSheetView } from '../../api/types'
import { ALERT_SENTENCES, REFINEMENT_SENTENCES } from './alertSentences'
import { BRIEF_SENTENCES } from './briefSentences'
import { translateWith } from './sentenceTranslation'

const ALL_SENTENCES = [...ALERT_SENTENCES, ...REFINEMENT_SENTENCES, ...BRIEF_SENTENCES]

/**
 * Return the English text, or null when it is not known.
 *
 * A brief also quotes the watch sheet: its title, its question and its decision-maker.
 * Their English comes from the watch sheet itself.
 */
export function translateBackendText(
  frenchText: string,
  watchSheet: WatchSheetView | undefined,
): string | null {
  return (
    translateQuotedWatchSheet(frenchText, watchSheet) ?? translateWith(ALL_SENTENCES, frenchText)
  )
}

function translateQuotedWatchSheet(
  frenchText: string,
  watchSheet: WatchSheetView | undefined,
): string | null {
  if (!watchSheet?.english) return null
  const { english } = watchSheet

  if (frenchText === watchSheet.question) return english.question
  if (frenchText === `Destinataire : ${watchSheet.decision_maker}.`) {
    return `Prepared for: ${english.decision_maker}.`
  }

  const startOfTitle = `${watchSheet.title} : note de synthèse du `
  if (frenchText.startsWith(startOfTitle)) {
    return `${english.title}: summary brief, ${frenchText.slice(startOfTitle.length)}`
  }
  return null
}
