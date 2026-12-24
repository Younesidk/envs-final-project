/** One arrow of the network, from the author who replies to the author who is answered. */

import { joinClasses } from '../../ui/joinClasses'
import { drawArc } from './arcShape'
import type { PlacedAuthor } from './networkLayout'

interface ReplyArcProps {
  source: PlacedAuthor
  target: PlacedAuthor
  /** The target also replied to the source: there is a second arrow, the other way. */
  isMutual: boolean
  /** One of its two ends is the author that the reader looks at. */
  isObserved: boolean
  isFaded: boolean
}

/** Draw the line and its arrowhead. The points say the same thing in words. */
export function ReplyArc({ source, target, isMutual, isObserved, isFaded }: ReplyArcProps) {
  const { line, arrowHead } = drawArc(source, target, isMutual)

  return (
    <g
      aria-hidden
      className={joinClasses('transition-opacity', isFaded && 'opacity-20')}
    >
      <path
        d={line}
        className={joinClasses('fill-none', isObserved ? 'stroke-ink' : 'stroke-line-strong')}
        strokeWidth={isObserved ? 2 : 1.25}
      />
      <path d={arrowHead} className={isObserved ? 'fill-ink' : 'fill-ink-muted'} />
    </g>
  )
}
