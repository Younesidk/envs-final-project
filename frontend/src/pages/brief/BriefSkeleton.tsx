/** The shape of the page while the saved briefs are loading: the actions and the sheet. */

import { joinClasses } from '../../ui/joinClasses'
import { Skeleton, SkeletonLines } from '../../ui/Skeleton'

/** The sheet, and its actions beside it. Below 1280 px, the sheet needs the whole width. */
export const BRIEF_COLUMNS =
  'grid items-start gap-x-12 gap-y-8 xl:grid-cols-[minmax(0,1fr)_17rem]'

/** Draw the grey shapes, in the same two columns as the page. */
export function BriefSkeleton() {
  return (
    <div className={BRIEF_COLUMNS}>
      <div className="space-y-8 xl:col-start-2">
        <Skeleton className="h-10 w-36" />
        <SkeletonLines count={3} />
      </div>
      <div
        className={joinClasses(
          'space-y-10 rounded-surface border border-line bg-surface p-5 md:p-10 lg:p-12',
          'xl:col-start-1 xl:row-start-1',
        )}
      >
        <Skeleton className="h-20 max-w-[36rem]" />
        <SkeletonLines count={3} />
        <SkeletonLines count={5} />
        <SkeletonLines count={4} />
      </div>
    </div>
  )
}
