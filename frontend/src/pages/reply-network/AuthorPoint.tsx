/** One author of the network: a point, and for the most answered ones, a name. */

import type { SVGProps } from 'react'

import { useFormatting } from '../../language/useFormatting'
import { useLanguage } from '../../language/LanguageProvider'
import { joinClasses } from '../../ui/joinClasses'
import { NAME_HEIGHT, NAME_WIDTH, type PlacedName } from './namePlacement'
import type { PlacedAuthor } from './networkLayout'
import { shortenCode } from './replyGraph'

// The smallest points are 8 pixels wide: the zone around them is easier to touch.
const SMALLEST_TOUCH_RADIUS = 14
const TOUCH_MARGIN = 6
const DISTANCE_OF_RING = 4

interface AuthorPointProps {
  author: PlacedAuthor
  /** One of the five most answered authors. */
  isNamed: boolean
  isObserved: boolean
  isFaded: boolean
  isTabStop: boolean
  /** The mouse and the keyboard: see `useObservedAuthor.ts`. */
  events: Omit<SVGProps<SVGGElement>, 'ref'>
}

/** Draw the point. For the keyboard and screen readers, it is one choice of a list. */
export function AuthorPoint(props: AuthorPointProps) {
  const { author, isNamed, isObserved, isFaded, isTabStop, events } = props
  const { x, y, radius } = author

  return (
    <g
      role="option"
      aria-selected={isObserved}
      aria-label={useAuthorInWords(author)}
      data-author={author.code}
      tabIndex={isTabStop ? 0 : -1}
      {...events}
      transform={`translate(${x.toFixed(1)} ${y.toFixed(1)})`}
      className={joinClasses(
        'cursor-pointer outline-none transition-opacity',
        isFaded && 'opacity-20',
      )}
    >
      <circle r={Math.max(SMALLEST_TOUCH_RADIUS, radius + TOUCH_MARGIN)} fillOpacity={0} />
      {/* This ring also replaces the outline of the keyboard focus, which is a rectangle. */}
      {isObserved && (
        <circle r={radius + DISTANCE_OF_RING} strokeWidth={2} className="fill-none stroke-ink" />
      )}
      <circle r={radius} strokeWidth={1.5} className={choosePointClasses(author, isNamed)} />
    </g>
  )
}

function choosePointClasses(author: PlacedAuthor, isNamed: boolean): string {
  if (isNamed) return 'fill-highlight stroke-ink'
  if (author.repliesReceived === 0) return 'fill-canvas stroke-ink-muted'
  return 'fill-ink stroke-ink'
}

/** Return "Auteur 3fa94c : 4 réponses reçues, 1 réponse envoyée". */
function useAuthorInWords(author: PlacedAuthor): string {
  const { say } = useLanguage()
  const { formatCount } = useFormatting()
  const code = shortenCode(author.code)
  const received = author.repliesReceived
  const sent = author.repliesSent

  return say(
    `Auteur ${code} : ${formatCount(received, 'réponse reçue', 'réponses reçues')}, ` +
      formatCount(sent, 'réponse envoyée', 'réponses envoyées'),
    `Author ${code}: ${formatCount(received, 'reply received', 'replies received')}, ` +
      formatCount(sent, 'reply sent', 'replies sent'),
  )
}

/** The beginning of a code, on a stroke of highlighter like `ui/Highlight.tsx`. */
export function AuthorName({ name, isFaded }: { name: PlacedName; isFaded: boolean }) {
  return (
    <g
      aria-hidden
      transform={`translate(${name.x.toFixed(1)} ${name.y.toFixed(1)})`}
      className={joinClasses(
        'pointer-events-none transition-opacity',
        isFaded && 'opacity-20',
      )}
    >
      {/* Inside a point, the point itself is already yellow. */}
      {!name.isInsidePoint && (
        <rect
          x={-NAME_WIDTH / 2}
          y={-NAME_HEIGHT / 2}
          width={NAME_WIDTH}
          height={NAME_HEIGHT}
          rx={4}
          className="fill-highlight"
        />
      )}
      <text
        textAnchor="middle"
        dominantBaseline="central"
        className="fill-on-highlight font-mono text-caption"
      >
        {shortenCode(name.code)}
      </text>
    </g>
  )
}
