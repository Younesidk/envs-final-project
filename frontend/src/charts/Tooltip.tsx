/** The small sheet that shows the details of one point of a chart. */

import type { CSSProperties, ReactNode } from 'react'

import { joinClasses } from '../ui/joinClasses'

const DISTANCE_FROM_POINT = 12

interface TooltipProps {
  /** The point, in pixels, counted from the corner of the parent. */
  x: number
  y: number
  /** The width of the parent: the sheet opens on the side where there is more room. */
  areaWidth: number
  children: ReactNode
}

/**
 * Draw the sheet beside the point. The parent must have the class `relative`.
 *
 * It is hidden from screen readers: the chart itself must say the same thing in words.
 */
export function Tooltip({ x, y, areaWidth, children }: TooltipProps) {
  const isOnLeftHalf = x < areaWidth / 2
  const side: CSSProperties = isOnLeftHalf
    ? { left: x + DISTANCE_FROM_POINT }
    : { right: areaWidth - x + DISTANCE_FROM_POINT }

  return (
    <div
      aria-hidden
      style={{ top: y, ...side }}
      className={joinClasses(
        'pointer-events-none absolute z-10 w-max max-w-80 rounded-surface border',
        'border-line bg-surface px-3 py-2 text-caption shadow-floating',
      )}
    >
      {children}
    </div>
  )
}
