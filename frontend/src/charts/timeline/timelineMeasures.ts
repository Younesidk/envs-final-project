/** Turns slices and numbers of mentions into pixels, for `TimelineDrawing.tsx`. */

import { type ScaleLinear, scaleLinear } from 'd3-scale'

const DRAWING_HEIGHT = 340
const ROOM_ABOVE = 10
const ROOM_ON_THE_RIGHT = 12
// Two lines of text: the hour, then the day.
const ROOM_FOR_TIME_MARKS = 52
const PIXELS_PER_DIGIT = 9
const ROOM_BESIDE_NUMBERS = 10
const APPROXIMATE_GRID_LINES = 4

export interface TimelineMeasures {
  width: number
  height: number
  /** The four sides of the zone of the bars, without the axes. */
  left: number
  right: number
  top: number
  bottom: number
  sliceWidth: number
  /** Gives the height of a number of mentions, in pixels from the top. */
  heightOf: ScaleLinear<number, number>
  /** The numbers written on the vertical axis. */
  gridValues: number[]
  leftOfSlice: (position: number) => number
  centreOfSlice: (position: number) => number
  /** Returns the slice under a point: the opposite of `leftOfSlice`. */
  findSlicePosition: (x: number) => number
}

/** Return all the measures of a drawing of this width. */
export function measureTimeline(
  width: number,
  sliceCount: number,
  largestTotal: number,
): TimelineMeasures {
  const top = ROOM_ABOVE
  const bottom = DRAWING_HEIGHT - ROOM_FOR_TIME_MARKS

  // `nice` ends the axis on a round number. At least 1, for a period without data.
  const heightOf = scaleLinear()
    .domain([0, Math.max(1, largestTotal)])
    .nice(APPROXIMATE_GRID_LINES)
    .range([bottom, top])
  // Half a mention does not exist, so only whole numbers are written.
  const gridValues = heightOf.ticks(APPROXIMATE_GRID_LINES).filter(Number.isInteger)

  const digitCount = String(gridValues.at(-1) ?? 0).length
  const left = digitCount * PIXELS_PER_DIGIT + ROOM_BESIDE_NUMBERS
  const right = width - ROOM_ON_THE_RIGHT
  const sliceWidth = Math.max(0, right - left) / sliceCount
  const leftOfSlice = (position: number) => left + position * sliceWidth

  return {
    width,
    height: DRAWING_HEIGHT,
    left,
    right,
    top,
    bottom,
    sliceWidth,
    heightOf,
    gridValues,
    leftOfSlice,
    centreOfSlice: (position) => leftOfSlice(position) + sliceWidth / 2,
    findSlicePosition: (x) => {
      const position = Math.floor((x - left) / sliceWidth)
      return Math.min(Math.max(position, 0), sliceCount - 1)
    },
  }
}
