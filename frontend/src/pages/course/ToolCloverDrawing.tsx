/**
 * The drawing of the functional clover: three circles, and the tools in their zones.
 *
 * The circles are SVG. The texts are normal texts placed above them, so their size never
 * shrinks with the drawing, and the highlighter is the same as on the other pages.
 */

import type { CSSProperties, ReactNode } from 'react'

import { useLanguage } from '../../language/LanguageProvider'
import { Highlight } from '../../ui/Highlight'
import {
  ALL_FUNCTIONS,
  CIRCLE_RADIUS,
  CLOVER_ZONES,
  type Position,
  TOOL_FUNCTIONS,
} from './toolClover'

// The part of the plane that is drawn: the three circles, and a little room for the line.
const LEFT = -2.4
const TOP = -2.03
const WIDTH = 4.8
const HEIGHT = 4.56

/** Draw the clover. On a phone, without the names of the tools: `ToolList` gives them. */
export function ToolCloverDrawing() {
  const { say } = useLanguage()

  return (
    <div
      role="img"
      aria-label={say(
        'Trois cercles qui se recoupent : collecte, analyse et diffusion. Cette application ' +
          'est au centre.',
        'Three overlapping circles: collection, analysis and sharing. This app is at the ' +
          'centre.',
      )}
      className="relative"
    >
      <Circles />
      {TOOL_FUNCTIONS.map((toolFunction) => (
        <PlacedText key={toolFunction.name[0]} position={toolFunction.namePosition}>
          <p className="font-semibold md:text-section">{say(...toolFunction.name)}</p>
        </PlacedText>
      ))}
      {CLOVER_ZONES.map((zone) => (
        <PlacedText key={zone.functions[0]} position={zone.position} isWideScreenOnly>
          {zone.tools.map((tool) => (
            <p key={tool[0]}>{say(...tool)}</p>
          ))}
        </PlacedText>
      ))}
      <PlacedText position={ALL_FUNCTIONS.position}>
        <p className="hidden md:block">{say(...ALL_FUNCTIONS.softwareName)}</p>
        {/* On a phone, the middle is only as wide as one word. */}
        <p className="text-caption font-semibold max-md:max-w-20 md:text-body md:font-semibold">
          <Highlight>{say(...ALL_FUNCTIONS.appName)}</Highlight>
        </p>
      </PlacedText>
    </div>
  )
}

/** Transparent discs add up, so the overlaps become darker by themselves. */
function Circles() {
  return (
    <svg viewBox={`${LEFT} ${TOP} ${WIDTH} ${HEIGHT}`} className="block w-full">
      {TOOL_FUNCTIONS.map(({ name, centre }) => (
        <circle
          key={name[0]}
          cx={centre.x}
          cy={centre.y}
          r={CIRCLE_RADIUS}
          // The line keeps its thickness when the drawing is smaller.
          vectorEffect="non-scaling-stroke"
          className="fill-ink/5 stroke-ink-secondary stroke-[1.5px]"
        />
      ))}
    </svg>
  )
}

interface PlacedTextProps {
  /** The centre of the text, in the unit of the drawing. */
  position: Position
  isWideScreenOnly?: boolean
  children: ReactNode
}

/** Put a small block of text on the drawing. */
function PlacedText({ position, isWideScreenOnly = false, children }: PlacedTextProps) {
  const place: CSSProperties = {
    left: `${(100 * (position.x - LEFT)) / WIDTH}%`,
    top: `${(100 * (position.y - TOP)) / HEIGHT}%`,
  }
  return (
    <div
      style={place}
      className={
        'absolute w-max max-w-42 -translate-x-1/2 -translate-y-1/2 space-y-2 text-center ' +
        (isWideScreenOnly ? 'hidden md:block' : '')
      }
    >
      {children}
    </div>
  )
}
