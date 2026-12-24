/** The mentions of each brand over the chosen period. Course: *chronologie*. */

import type { TimelinePoint } from '../../api/types'
import { ChartFrame } from '../../charts/ChartFrame'
import { MentionsTimeline } from '../../charts/timeline/MentionsTimeline'
import type { TimelinePeriod } from '../../charts/timeline/timelineSlices'
import { useLanguage } from '../../language/LanguageProvider'

interface TimelineChartProps {
  points: readonly TimelinePoint[]
  /** The period covered by `points`: see `useTimelinePeriod.ts`. */
  period: TimelinePeriod
}

/** Draw the timeline and its table. */
export function TimelineChart({ points, period }: TimelineChartProps) {
  const { say } = useLanguage()

  return (
    <ChartFrame
      title={say(
        'Nombre de mentions par marque au fil du temps',
        'Mentions by brand over time',
      )}
      explanation={say(
        'Une publication qui cite deux marques compte pour chacune des deux.',
        'A publication that mentions two brands counts once for each.',
      )}
      table={{
        fileName: say('mentions-par-marque', 'mentions-by-brand'),
        rows: points,
        columns: [
          {
            header: say('Début', 'Start'),
            type: 'date-time',
            readValue: (point) => point.slice_start,
          },
          { header: say('Marque', 'Brand'), type: 'text', readValue: (point) => point.brand },
          { header: 'Mentions', type: 'number', readValue: (point) => point.mention_count },
        ],
      }}
    >
      <MentionsTimeline points={points} {...period} />
    </ChartFrame>
  )
}
