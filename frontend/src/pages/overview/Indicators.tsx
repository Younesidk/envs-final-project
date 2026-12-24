/**
 * All the figures of the overview, for the chosen period. They follow the live refresh.
 *
 * This file asks for the data and places the blocks. Each block has its own file.
 */

import {
  useOverview,
  useShareOfVoice,
  useTimeline,
  useToneByBrand,
  useWatchTypes,
} from '../../api/queries'
import { usePeriod } from '../../settings/PeriodProvider'
import { EmptyPeriodMessage } from '../../ui/EmptyMessage'
import { QueryBoundary } from '../../ui/QueryBoundary'
import { Skeleton } from '../../ui/Skeleton'
import { KeyFigures } from './KeyFigures'
import { ShareOfVoiceChart } from './ShareOfVoiceChart'
import { SourceTypeShares } from './SourceTypeShares'
import { TimelineChart } from './TimelineChart'
import { ToneChart } from './ToneChart'
import { useTimelinePeriod } from './useTimelinePeriod'
import { WatchTypesChart } from './WatchTypesChart'

const LIVE = { isLive: true }

// The right column is wider: it holds the drawings that need the most width. A column that
// can shrink to 0 never grows with a wide table: the table scrolls inside itself.
const TWO_COLUMNS =
  'grid grid-cols-1 gap-16 xl:grid-cols-[minmax(0,5fr)_minmax(0,7fr)]'

/** Draw the figures, or say that the period is empty. */
export function Indicators() {
  const { period } = usePeriod()
  const overview = useOverview(period.hours, LIVE)
  const timeline = useTimeline(period.hours, period.sliceMinutes, LIVE)
  const shareOfVoice = useShareOfVoice(period.hours, LIVE)
  const tone = useToneByBrand(period.hours, LIVE)
  const watchTypes = useWatchTypes(period.hours, LIVE)
  const timelinePeriod = useTimelinePeriod(timeline, period)

  return (
    <QueryBoundary
      queries={[overview, timeline, shareOfVoice, tone, watchTypes]}
      loading={<IndicatorsSkeleton />}
    >
      {([figures, points, shares, brandTones, watchTypeCounts]) => {
        if (figures.item_count === 0) return <EmptyPeriodMessage />
        return (
          <div className="space-y-16">
            <KeyFigures overview={figures} />
            <TimelineChart points={points} period={timelinePeriod} />
            <div className={TWO_COLUMNS}>
              <ShareOfVoiceChart shares={shares} />
              <ToneChart brandTones={brandTones} />
            </div>
            <div className={TWO_COLUMNS}>
              <WatchTypesChart watchTypes={watchTypeCounts} />
              <SourceTypeShares overview={figures} />
            </div>
          </div>
        )
      }}
    </QueryBoundary>
  )
}

function IndicatorsSkeleton() {
  return (
    <div className="space-y-16">
      <Skeleton className="h-68 w-full md:h-32" />
      <Skeleton className="h-120 w-full" />
      <div className={TWO_COLUMNS}>
        <Skeleton className="h-80" />
        <Skeleton className="h-80" />
      </div>
    </div>
  )
}
