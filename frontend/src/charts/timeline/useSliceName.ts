/** Names a slice of time: "24/12/2026, 17:00 – 18:00", or "24/12/2026" for a whole day. */

import { useFormatting } from '../../language/useFormatting'
import { MINUTES_PER_DAY } from './timeMarks'
import type { TimelineSlice } from './timelineSlices'

/** Return the function that names a slice of this length. */
export function useSliceName(sliceMinutes: number): (slice: TimelineSlice) => string {
  const { formatDate, formatTime } = useFormatting()

  return ({ start, end }) => {
    if (sliceMinutes >= MINUTES_PER_DAY) return formatDate(start)
    return `${formatDate(start)}, ${formatTime(start)} – ${formatTime(end)}`
  }
}
