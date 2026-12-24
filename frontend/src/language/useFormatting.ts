/**
 * The functions of `formatting.ts`, already set to the language of the user.
 *
 * Example:
 *
 *     const { formatPercent } = useFormatting()
 *     <p>{formatPercent(12.5)}</p>   // "12,5 %" or "12.5%"
 */

import type { UtcMoment } from '../api/types'
import * as formatting from './formatting'
import { useLanguage } from './LanguageProvider'

/** Return the functions that write numbers and dates. */
export function useFormatting() {
  const { language } = useLanguage()

  return {
    formatNumber: (number: number, decimals = 0) =>
      formatting.formatNumber(number, language, decimals),
    formatPercent: (percent: number) => formatting.formatPercent(percent, language),
    formatCount: (count: number, singular: string, plural: string) =>
      formatting.formatCount(count, singular, plural, language),
    formatDateTime: (moment: UtcMoment | Date) => formatting.formatDateTime(moment, language),
    formatElapsedTime: (moment: UtcMoment | Date) =>
      formatting.formatElapsedTime(moment, language),
    // These are written in the same way in both languages.
    formatShortDateTime: formatting.formatShortDateTime,
    formatDate: formatting.formatDate,
    formatDayAndMonth: formatting.formatDayAndMonth,
    formatTime: formatting.formatTime,
    formatDay: formatting.formatDay,
  }
}
