/** The shape of the page of publications while it is loading. */

import { Skeleton, SkeletonLines } from '../../ui/Skeleton'
import { FILTER_BAR_COLUMNS } from './FilterBar'

const FILTER_POSITIONS = [1, 2, 3, 4, 5]
const ROW_POSITIONS = [1, 2, 3, 4]

/** The filters and the results. */
export function PublicationsSkeleton() {
  return (
    <div className="space-y-8">
      <div className={FILTER_BAR_COLUMNS}>
        {FILTER_POSITIONS.map((position) => (
          <Skeleton
            key={position}
            // On a phone, only the search is there. On a tablet, it has its own line.
            className="mt-6 h-10 not-first:hidden first:md:col-span-4 md:not-first:block xl:col-span-1!"
          />
        ))}
      </div>
      <ResultsSkeleton />
    </div>
  )
}

/** The number of publications, then the first rows: the origin and the text. */
export function ResultsSkeleton() {
  return (
    <div>
      <div className="mb-3 flex h-10 items-center">
        <Skeleton className="h-6 w-64" />
      </div>
      <div className="divide-y divide-line border-y border-line">
        {ROW_POSITIONS.map((position) => (
          <div key={position} className="@container py-5">
            <div className="grid gap-x-8 gap-y-3 @2xl:grid-cols-[11rem_minmax(0,1fr)]">
              <Skeleton className="h-5 w-32" />
              <div className="max-w-[36rem]">
                <SkeletonLines />
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
