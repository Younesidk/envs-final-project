/** The shapes of the timeline: the grid, the bars and the time. It holds no data. */

import { useFormatting } from '../../language/useFormatting'
import { useBrandColours } from '../useBrandColours'
import { chooseTimeMarks, MINUTES_PER_DAY, type TimeMark } from './timeMarks'
import type { TimelineMeasures } from './timelineMeasures'
import type { TimelineSlice } from './timelineSlices'

// A bar covers 85 % of its slice of time: the rest is the space between bars.
const BAR_SHARE_OF_SLICE = 0.85
// Over a year, a bar is 2 pixels wide. A line between its segments would hide it.
const SMALLEST_BAR_WITH_GAPS = 6
const FIRST_LINE_OF_TEXT = 22
const SECOND_LINE_OF_TEXT = 42
// "24/12" is 42 pixels wide.
const HALF_LABEL_WIDTH = 21

interface TimelineDrawingProps {
  slices: readonly TimelineSlice[]
  sliceMinutes: number
  /** The visible brands. The first one is at the bottom of the stack. */
  brands: readonly string[]
  measures: TimelineMeasures
  /** The slice that the reader is looking at: it has a grey band behind it. */
  observedPosition: number | null
}

/** Draw everything. The parent says the same numbers in words. */
export function TimelineDrawing({
  slices,
  sliceMinutes,
  brands,
  measures,
  observedPosition,
}: TimelineDrawingProps) {
  const { width, height, left, right, bottom } = measures

  return (
    <svg aria-hidden width={width} height={height} className="block text-caption tabular-nums">
      {observedPosition !== null && (
        <ObservedBand position={observedPosition} measures={measures} />
      )}
      <Grid measures={measures} />
      {slices.map((slice, position) => (
        <StackedBar
          key={slice.start.getTime()}
          slice={slice}
          position={position}
          brands={brands}
          measures={measures}
        />
      ))}
      <line x1={left} x2={right} y1={bottom} y2={bottom} className="stroke-line-strong" />
      <TimeMarks
        marks={chooseTimeMarks(slices, sliceMinutes, right - left)}
        isDaily={sliceMinutes >= MINUTES_PER_DAY}
        measures={measures}
      />
    </svg>
  )
}

function ObservedBand({ position, measures }: { position: number; measures: TimelineMeasures }) {
  return (
    <rect
      x={measures.leftOfSlice(position)}
      y={measures.top}
      width={measures.sliceWidth}
      height={measures.bottom - measures.top}
      className="fill-raised"
    />
  )
}

/** The horizontal lines and their numbers. */
function Grid({ measures }: { measures: TimelineMeasures }) {
  const { formatNumber } = useFormatting()
  const { left, right, heightOf, gridValues } = measures

  return gridValues.map((value) => (
    <g key={value}>
      <line
        x1={left}
        x2={right}
        y1={heightOf(value)}
        y2={heightOf(value)}
        className="stroke-line"
      />
      <text
        x={left - 8}
        y={heightOf(value)}
        dominantBaseline="central"
        textAnchor="end"
        className="fill-ink-muted"
      >
        {formatNumber(value)}
      </text>
    </g>
  ))
}

interface StackedBarProps {
  slice: TimelineSlice
  position: number
  brands: readonly string[]
  measures: TimelineMeasures
}

/** One bar: a segment per brand, each one standing on the previous one. */
function StackedBar({ slice, position, brands, measures }: StackedBarProps) {
  const { colourOf } = useBrandColours()
  const { heightOf, sliceWidth } = measures
  const barWidth = sliceWidth * BAR_SHARE_OF_SLICE
  const barLeft = measures.leftOfSlice(position) + (sliceWidth - barWidth) / 2

  let mentionsBelow = 0
  const segments = brands.map((brand) => {
    const start = mentionsBelow
    mentionsBelow += slice.mentionsOf.get(brand) ?? 0
    return { brand, start, end: mentionsBelow }
  })

  return segments
    .filter(({ start, end }) => end > start)
    .map(({ brand, start, end }) => (
      <rect
        key={brand}
        x={barLeft}
        y={heightOf(end)}
        width={barWidth}
        height={heightOf(start) - heightOf(end)}
        fill={colourOf(brand)}
        // A thin line in the colour of the page separates two touching segments.
        className={barWidth >= SMALLEST_BAR_WITH_GAPS ? 'stroke-canvas' : undefined}
      />
    ))
}

interface TimeMarksProps {
  marks: readonly TimeMark[]
  isDaily: boolean
  measures: TimelineMeasures
}

/** The time under the bars. An hour is where the slice starts, a day is under its bar. */
function TimeMarks({ marks, isDaily, measures }: TimeMarksProps) {
  const { width, bottom, centreOfSlice, leftOfSlice } = measures

  return marks.map(({ slicePosition, label, dayLabel }) => {
    const x = isDaily ? centreOfSlice(slicePosition) : leftOfSlice(slicePosition)
    // On a phone, the text of the last bar would go out of the drawing and be cut.
    const textX = Math.min(x, width - HALF_LABEL_WIDTH)
    return (
      <g key={slicePosition} textAnchor="middle" className="fill-ink-muted">
        <line x1={x} x2={x} y1={bottom} y2={bottom + 5} className="stroke-line-strong" />
        <text x={textX} y={bottom + FIRST_LINE_OF_TEXT}>
          {label}
        </text>
        {dayLabel && (
          <text x={textX} y={bottom + SECOND_LINE_OF_TEXT} className="fill-ink">
            {dayLabel}
          </text>
        )}
      </g>
    )
  })
}
