/** Keeps the time axis of the timeline in agreement with the numbers drawn on it. */

import type { UseQueryResult } from '@tanstack/react-query'
import { useState } from 'react'

import type { TimelinePoint } from '../../api/types'
import type { TimelinePeriod } from '../../charts/timeline/timelineSlices'
import type { Period } from '../../settings/PeriodProvider'

/**
 * Return the period that the answer on screen covers.
 *
 * It is not always the chosen one. Just after a change of period, the numbers of the
 * previous one are still there: on the new axis, they would be drawn at wrong places. And
 * when a refresh fails, the axis must not go on to "now", as if nobody had talked since.
 */
export function useTimelinePeriod(
  timeline: UseQueryResult<TimelinePoint[]>,
  chosenPeriod: Period,
): TimelinePeriod {
  const [period, setPeriod] = useState(chosenPeriod)
  const [answeredAt, setAnsweredAt] = useState(timeline.dataUpdatedAt)

  const isAnswerOfChosenPeriod = timeline.data !== undefined && !timeline.isPlaceholderData
  const isNewAnswer = period !== chosenPeriod || answeredAt !== timeline.dataUpdatedAt
  // React allows this during the drawing: it starts again at once with the new values.
  if (isAnswerOfChosenPeriod && isNewAnswer) {
    setPeriod(chosenPeriod)
    setAnsweredAt(timeline.dataUpdatedAt)
  }

  return {
    periodEnd: new Date(answeredAt),
    periodHours: period.hours,
    sliceMinutes: period.sliceMinutes,
  }
}
