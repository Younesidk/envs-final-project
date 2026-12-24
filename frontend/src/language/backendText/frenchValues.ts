/**
 * Reads the numbers, dates and lists of a French sentence, and writes them in English.
 *
 * The backend writes them with `french_text.py`: "12 345", "3,5" and
 * "24/12/2026 à 14 h 05".
 */

// Every kind of space that the backend may put between thousands.
const SPACES_IN_NUMBERS = /[ \u00a0\u202f]/g

/** Write a French number in English: "12 345" gives "12,345", and "3,5" gives "3.5". */
export function toEnglishNumber(frenchNumber: string): string {
  // The decimal comma goes first. Otherwise it would look like a separator of thousands.
  return frenchNumber.replace(',', '.').replace(SPACES_IN_NUMBERS, ',')
}

/** Write a French date and time in English: "24/12/2026 à 14 h 05" gives "24/12/2026 at 14:05". */
export function toEnglishMoment(frenchMoment: string): string {
  return frenchMoment.replace(' à ', ' at ').replace(' h ', ':')
}

/** Write a French list in English: "ChatGPT, Claude et Grok" gives "ChatGPT, Claude and Grok". */
export function toEnglishList(frenchList: string): string {
  const lastAnd = frenchList.lastIndexOf(' et ')
  if (lastAnd === -1) return frenchList
  return `${frenchList.slice(0, lastAnd)} and ${frenchList.slice(lastAnd + ' et '.length)}`
}

/** Write a French number and its English noun: `countOf('2', 'post', 'posts')` gives "2 posts". */
export function countOf(frenchNumber: string, singular: string, plural: string): string {
  return `${toEnglishNumber(frenchNumber)} ${frenchNumber === '1' ? singular : plural}`
}
