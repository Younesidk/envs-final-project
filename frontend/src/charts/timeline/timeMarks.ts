/** Chooses which hours or days are written under the timeline. */

import {
  countLocalMinutes,
  formatDayAndMonth,
  formatTime,
} from '../../language/formatting'
import type { TimelineSlice } from './timelineSlices'

export const MINUTES_PER_DAY = 1440
const MINUTES_PER_HOUR = 60

// The distances between two marks that people read easily: 15 minutes, 3 hours, 1 week...
const MARK_DISTANCES_IN_MINUTES = [
  ...[5, 10, 15, 30, 60, 120, 180, 360, 720],
  ...[1, 2, 5, 7, 14, 30, 60, 90].map((days) => days * MINUTES_PER_DAY),
]
// "17:00" needs 40 pixels. The rest is the space between two marks.
const PIXELS_PER_MARK = 56

export interface TimeMark {
  /** The position of the slice that carries the mark. */
  slicePosition: number
  label: string
  /** The day, under an hour. Only written when it changes. */
  dayLabel?: string
}

/**
 * Tell whether the marks are days, without any hour.
 *
 * The slices follow UTC, so those of 6 hours start at 01:00, 07:00, 13:00 and 19:00 in
 * Algiers. Such hours would only confuse the reader.
 */
export function hasOnlyDayMarks(sliceMinutes: number): boolean {
  return sliceMinutes > MINUTES_PER_HOUR
}

/** Return the marks for a drawing of this width: fewer on a phone than on a projector. */
export function chooseTimeMarks(
  slices: readonly TimelineSlice[],
  sliceMinutes: number,
  width: number,
): TimeMark[] {
  const distance = chooseDistance(slices.length * sliceMinutes, sliceMinutes, width)
  const marks: TimeMark[] = []
  let previousDay = ''

  slices.forEach((slice, slicePosition) => {
    if (!startsNewInterval(slice, sliceMinutes, distance)) return
    const day = formatDayAndMonth(slice.start)
    if (distance >= MINUTES_PER_DAY) {
      marks.push({ slicePosition, label: day })
      return
    }
    marks.push({
      slicePosition,
      label: formatTime(slice.start),
      dayLabel: day === previousDay ? undefined : day,
    })
    previousDay = day
  })
  return marks
}

/** Return the smallest readable distance that gives each mark enough room. */
function chooseDistance(periodMinutes: number, sliceMinutes: number, width: number): number {
  const shortestDistance = hasOnlyDayMarks(sliceMinutes) ? MINUTES_PER_DAY : sliceMinutes
  const maximumMarks = Math.max(1, Math.floor(width / PIXELS_PER_MARK))
  const longestDistance = MARK_DISTANCES_IN_MINUTES[MARK_DISTANCES_IN_MINUTES.length - 1]
  return (
    MARK_DISTANCES_IN_MINUTES.find(
      (distance) => distance >= shortestDistance && periodMinutes / distance <= maximumMarks,
    ) ?? longestDistance
  )
}

/**
 * Tell whether a slice is the first one of a new hour, of a new day...
 *
 * We cannot ask for "midnight exactly": the slices follow UTC, so with slices of 6 hours,
 * the first one of a day in Algiers starts at 01:00.
 */
function startsNewInterval(slice: TimelineSlice, sliceMinutes: number, distance: number): boolean {
  const start = countLocalMinutes(slice.start)
  const previousStart = start - sliceMinutes
  return Math.floor(start / distance) !== Math.floor(previousStart / distance)
}
