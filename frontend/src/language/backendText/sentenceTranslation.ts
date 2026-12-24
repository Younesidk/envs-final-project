/**
 * What a translated sentence is: the French pattern of the backend, and its English.
 *
 * The parts in brackets of the pattern (a term, a number, a date) are given, in the same
 * order, to the function that writes the English sentence.
 *
 * Example:
 *
 *     sentence(`Tonalité encore inconnue : (${NUMBER})\\.`, (count) => `Not known: ${count}.`)
 */

/** Return the English sentence, or null when the French one does not follow the pattern. */
export type SentenceTranslation = (frenchSentence: string) => string | null

/** A number as the backend writes it: "12", "12 345" or "3,5". */
export const NUMBER = String.raw`\d[\d\u00a0\u202f]*(?:,\d+)?`

/** A date and time as the backend writes them: "24/12/2026 à 14 h 05". */
export const MOMENT = String.raw`\d{2}/\d{2}/\d{4} à \d{2} h \d{2}`

/** Pair a French pattern with the function that writes the same thing in English. */
export function sentence(
  frenchPattern: string,
  writeEnglish: (...parts: string[]) => string,
): SentenceTranslation {
  // The whole sentence must match, and a note of the analyst may have several lines.
  const wholeSentence = new RegExp(`^${frenchPattern}$`, 's')

  return (frenchSentence) => {
    const match = wholeSentence.exec(frenchSentence)
    if (match === null) return null
    return writeEnglish(...match.slice(1))
  }
}

/** Try the translations one after the other. Null means that none of them fits. */
export function translateWith(
  translations: readonly SentenceTranslation[],
  frenchSentence: string,
): string | null {
  for (const translate of translations) {
    const english = translate(frenchSentence)
    if (english !== null) return english
  }
  return null
}
