/**
 * Cuts a period into slices of time, and counts the mentions of each one.
 *
 * The API does not send the slices without any mention. They are added here, empty: an
 * hour of silence is information, so it must stay visible.
 */

import type { TimelinePoint } from '../../api/types'
import { readApiTime } from '../../language/formatting'

const MILLISECONDS_PER_MINUTE = 60_000
const MINUTES_PER_HOUR = 60

export interface TimelineSlice {
  start: Date
  end: Date
  /** The mentions of each brand. A brand that is absent has none. */
  mentionsOf: ReadonlyMap<string, number>
}

export interface TimelinePeriod {
  /** The last moment of the period, usually now. */
  periodEnd: Date
  periodHours: number
  sliceMinutes: number
}

/** Return every slice of the period, oldest first, with the points in their slice. */
export function buildTimelineSlices(
  points: readonly TimelinePoint[],
  { periodEnd, periodHours, sliceMinutes }: TimelinePeriod,
): TimelineSlice[] {
  const sliceLength = sliceMinutes * MILLISECONDS_PER_MINUTE
  const periodStart = periodEnd.getTime() - periodHours * MINUTES_PER_HOUR * MILLISECONDS_PER_MINUTE
  const mentionsByStart = groupByStart(points)

  // The API counts the slices from 1970 in UTC, so the first one can start a little before
  // the period. We cut in the same way, to find exactly the same slices.
  const firstStart = Math.floor(periodStart / sliceLength) * sliceLength
  const slices: TimelineSlice[] = []
  for (let start = firstStart; start <= periodEnd.getTime(); start += sliceLength) {
    slices.push({
      start: new Date(start),
      end: new Date(start + sliceLength),
      mentionsOf: mentionsByStart.get(start) ?? new Map(),
    })
  }
  return slices
}

/** Return the mentions of a slice, for the given brands together. */
export function countMentions(slice: TimelineSlice, brands: readonly string[]): number {
  return brands.reduce((total, brand) => total + (slice.mentionsOf.get(brand) ?? 0), 0)
}

function groupByStart(points: readonly TimelinePoint[]): Map<number, Map<string, number>> {
  const mentionsByStart = new Map<number, Map<string, number>>()
  for (const point of points) {
    const start = readApiTime(point.slice_start).getTime()
    const mentionsOf = mentionsByStart.get(start) ?? new Map<string, number>()
    mentionsOf.set(point.brand, (mentionsOf.get(point.brand) ?? 0) + point.mention_count)
    mentionsByStart.set(start, mentionsOf)
  }
  return mentionsByStart
}
