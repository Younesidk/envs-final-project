/** Grey shapes shown while the data is loading, with the size of what will replace them. */

import { joinClasses } from './joinClasses'

/** One shape. Give its size: `<Skeleton className="h-95 w-full" />` for a chart. */
export function Skeleton({ className }: { className?: string }) {
  return <div aria-hidden className={joinClasses('rounded-tag bg-raised', className)} />
}

/** Several lines, for a text or a list. */
export function SkeletonLines({ count = 3 }: { count?: number }) {
  return (
    <div className="space-y-3">
      {Array.from({ length: count }, (_, position) => (
        // The last line is shorter, like the end of a paragraph.
        <Skeleton
          key={position}
          className={joinClasses('h-5', position === count - 1 ? 'w-3/5' : 'w-full')}
        />
      ))}
    </div>
  )
}
