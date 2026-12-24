/** The shape of the page of alerts while it is loading: the tabs, the queue, the sheet. */

import { Skeleton, SkeletonLines } from '../../ui/Skeleton'
import { DESK_COLUMNS } from './AlertDesk'

const LINE_POSITIONS = [1, 2, 3]

/** Draw the shape. */
export function AlertsSkeleton() {
  return (
    <div>
      <div className="flex h-11 items-center gap-6 border-b border-line">
        {LINE_POSITIONS.map((position) => (
          <Skeleton key={position} className="h-5 w-24" />
        ))}
      </div>
      <div className={`${DESK_COLUMNS} pt-6`}>
        <div className="space-y-6 py-3">
          {LINE_POSITIONS.map((position) => (
            <div key={position} className="space-y-2">
              <Skeleton className="h-5 w-32" />
              <Skeleton className="h-4 w-48" />
            </div>
          ))}
        </div>
        <div className="space-y-8 rounded-surface border border-line p-8 max-lg:hidden">
          <Skeleton className="h-10 w-64" />
          <SkeletonLines />
          <SkeletonLines count={5} />
        </div>
      </div>
    </div>
  )
}
