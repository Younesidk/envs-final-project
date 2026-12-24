/**
 * Writes numbers and dates in the language of the user.
 *
 * French: 1 234,5 then 12,5 % then 24/12/2026 à 17:05.
 * English: 1,234.5 then 12.5% then 24/12/2026 at 17:05.
 *
 * These are plain functions, easy to test. A component uses them through
 * `useFormatting`, which already knows the language.
 */

import type { Day, UtcMoment } from '../api/types'
import type { Language } from './LanguageProvider'

// The API gives times in UTC. The app shows them in the time of the user, whatever the
// settings of the computer: everybody in the room reads the same hour.
const LOCAL_TIME_ZONE = 'Africa/Algiers'

/** The space between thousands, and before "%", "?" or ":". A line is never cut there. */
export const NON_BREAKING_SPACE = '\u00a0'
// The browser and the API put this one between thousands. Our font does not have it, and
// "1 784" would look like "1784": it is always replaced by the space above.
const THIN_SPACE = '\u202f'

const MILLISECONDS_PER_MINUTE = 60_000
const MINUTES_PER_HOUR = 60
const HOURS_PER_DAY = 24

/** Return a number with its separators: "1 234,5" in French, "1,234.5" in English. */
export function formatNumber(number: number, language: Language, decimals = 0): string {
  const locale = language === 'fr' ? 'fr-FR' : 'en-GB'
  const text = number.toLocaleString(locale, {
    minimumFractionDigits: decimals,
    maximumFractionDigits: decimals,
  })
  return text.replaceAll(THIN_SPACE, NON_BREAKING_SPACE)
}

/** Return a percentage with one decimal: "12,5 %" in French, "12.5%" in English. */
export function formatPercent(percent: number, language: Language): string {
  const number = formatNumber(percent, language, 1)
  return language === 'fr' ? `${number}${NON_BREAKING_SPACE}%` : `${number}%`
}

/**
 * Return a number and its word: `formatCount(3, 'source', 'sources', 'fr')` gives
 * "3 sources".
 *
 * Zero is singular in French ("0 source") and plural in English ("0 sources").
 */
export function formatCount(
  count: number,
  singular: string,
  plural: string,
  language: Language,
): string {
  const isSingular = count === 1 || (count === 0 && language === 'fr')
  return `${formatNumber(count, language)} ${isSingular ? singular : plural}`
}

/**
 * Keep together what a line break must not separate in a French text: "Pourquoi ?",
 * « panne », "48,9 %", "18 h 19", "× 5,5" and "1 784".
 *
 * `say` already does it: you only need this for a text that comes from the API.
 */
export function preventBadLineBreaks(text: string): string {
  return text
    .replaceAll(THIN_SPACE, NON_BREAKING_SPACE)
    .replace(/ (?=[?!:;»%€])/g, NON_BREAKING_SPACE)
    .replace(/(?<=[«×]) /g, NON_BREAKING_SPACE)
    .replace(/(?<=\d) h (?=\d)/g, `${NON_BREAKING_SPACE}h${NON_BREAKING_SPACE}`)
}

/** Return `part` as a percentage of `total`, and 0 when the total is 0. */
export function shareInPercent(part: number, total: number): number {
  if (total === 0) return 0
  return (100 * part) / total
}

/**
 * Turn a time sent by the API into a `Date`.
 *
 * A time without a time zone is read as UTC, because the backend only stores UTC. Left
 * alone, the browser would read it in the time zone of the computer.
 */
export function readApiTime(moment: UtcMoment): Date {
  const hasTimeZone = /(Z|[+-]\d{2}:\d{2})$/.test(moment)
  return new Date(hasTimeZone ? moment : `${moment}Z`)
}

/** Return a moment as "24/12/2026 à 17:05" (or "at 17:05"). */
export function formatDateTime(moment: UtcMoment | Date, language: Language): string {
  const word = language === 'fr' ? 'à' : 'at'
  return `${formatDate(moment)} ${word} ${formatTime(moment)}`
}

/** Return a moment as "24/12/2026 17:05", for a table or a chart. */
export function formatShortDateTime(moment: UtcMoment | Date): string {
  return `${formatDate(moment)} ${formatTime(moment)}`
}

/** Return the date of a moment as "24/12/2026". */
export function formatDate(moment: UtcMoment | Date): string {
  const { day, month, year } = readLocalClock(moment)
  return `${day}/${month}/${year}`
}

/** Return the date of a moment as "24/12", for the axis of a chart. */
export function formatDayAndMonth(moment: UtcMoment | Date): string {
  const { day, month } = readLocalClock(moment)
  return `${day}/${month}`
}

/** Return the time of a moment as "17:05". */
export function formatTime(moment: UtcMoment | Date): string {
  const { hour, minute } = readLocalClock(moment)
  return `${hour}:${minute}`
}

/** Return a day sent by the API, such as "2026-12-24", as "24/12/2026". */
export function formatDay(day: Day): string {
  const [year, month, dayOfMonth] = day.split('-')
  return `${dayOfMonth}/${month}/${year}`
}

/** Return "il y a 5 min", or "5 min ago" in English. `now` is only given by the tests. */
export function formatElapsedTime(
  moment: UtcMoment | Date,
  language: Language,
  now: Date = new Date(),
): string {
  const elapsed = now.getTime() - toDate(moment).getTime()
  const minutes = Math.floor(elapsed / MILLISECONDS_PER_MINUTE)
  const hours = Math.floor(minutes / MINUTES_PER_HOUR)
  const days = Math.floor(hours / HOURS_PER_DAY)
  const isFrench = language === 'fr'

  if (minutes < 1) return isFrench ? "à l'instant" : 'just now'
  if (hours < 1) return isFrench ? `il y a ${minutes} min` : `${minutes} min ago`
  if (days < 1) return isFrench ? `il y a ${hours} h` : `${hours} h ago`
  return isFrench
    ? `il y a ${formatCount(days, 'jour', 'jours', language)}`
    : `${formatCount(days, 'day', 'days', language)} ago`
}

/**
 * Return the number of minutes on the clock of Algiers, counted from 1970.
 *
 * The axis of a chart uses it to put its marks on round hours: a multiple of 60 is a full
 * hour in Algiers, and a multiple of 1440 is midnight.
 */
export function countLocalMinutes(moment: Date): number {
  const { day, month, year, hour, minute } = readLocalClock(moment)
  const localTime = Date.UTC(
    Number(year),
    Number(month) - 1, // JavaScript counts months from 0.
    Number(day),
    Number(hour),
    Number(minute),
  )
  return localTime / MILLISECONDS_PER_MINUTE
}

// Creating a formatter is slow, and a table can show thousands of dates: keep one.
// It only gives digits, the same in both languages. The words around them are added above.
const localClockFormat = new Intl.DateTimeFormat('en-GB', {
  timeZone: LOCAL_TIME_ZONE,
  day: '2-digit',
  month: '2-digit',
  year: 'numeric',
  hour: '2-digit',
  minute: '2-digit',
  hourCycle: 'h23',
})

/** Return what a clock and a calendar show in Algiers, each part with its zeros. */
function readLocalClock(moment: UtcMoment | Date) {
  const parts = localClockFormat.formatToParts(toDate(moment))
  const read = (type: Intl.DateTimeFormatPartTypes) =>
    parts.find((part) => part.type === type)?.value ?? ''

  return {
    day: read('day'),
    month: read('month'),
    year: read('year'),
    hour: read('hour'),
    minute: read('minute'),
  }
}

function toDate(moment: UtcMoment | Date): Date {
  return typeof moment === 'string' ? readApiTime(moment) : moment
}
