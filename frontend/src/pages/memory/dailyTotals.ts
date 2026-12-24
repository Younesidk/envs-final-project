/**
 * Adds up the archived totals for the two charts of the memory page.
 *
 * The archive has one row per day, brand and type of source. The charts show both types
 * together; the table keeps them apart.
 */

import type { BrandToneView, DailyIndicatorView, TimelinePoint } from '../../api/types'
import type { TimelinePeriod } from '../../charts/timeline/timelineSlices'
import { MINUTES_PER_DAY } from '../../charts/timeline/timeMarks'

const HOURS_PER_DAY = 24

/** Return the mentions of each brand per day, formal and informal sources together. */
export function addUpMentions(indicators: readonly DailyIndicatorView[]): TimelinePoint[] {
  const pointOfBrandAndDay = new Map<string, TimelinePoint>()
  for (const { day, brand, mention_count } of indicators) {
    const key = `${day} ${brand}`
    const point = pointOfBrandAndDay.get(key) ?? {
      // An archived day goes from midnight to midnight in UTC.
      slice_start: `${day}T00:00:00Z`,
      brand,
      mention_count: 0,
    }
    pointOfBrandAndDay.set(key, {
      ...point,
      mention_count: point.mention_count + mention_count,
    })
  }
  return [...pointOfBrandAndDay.values()]
}

/** Return the three tones of each brand over all the days, in the order of the archive. */
export function addUpTones(indicators: readonly DailyIndicatorView[]): BrandToneView[] {
  const totalOfBrand = new Map<string, BrandToneView>()
  for (const row of indicators) {
    const total = totalOfBrand.get(row.brand)
    totalOfBrand.set(row.brand, {
      brand: row.brand,
      positive_count: (total?.positive_count ?? 0) + row.positive_count,
      neutral_count: (total?.neutral_count ?? 0) + row.neutral_count,
      negative_count: (total?.negative_count ?? 0) + row.negative_count,
    })
  }
  return [...totalOfBrand.values()]
}

/**
 * Return the time axis of the last `days` days, today included.
 *
 * The timeline draws the whole slice that contains `now`. So today has its full bar, even
 * just after midnight, and the first slice is `days - 1` days before it.
 */
export function buildDailyPeriod(days: number, now: Date): TimelinePeriod {
  return {
    periodEnd: now,
    periodHours: (days - 1) * HOURS_PER_DAY,
    sliceMinutes: MINUTES_PER_DAY,
  }
}
