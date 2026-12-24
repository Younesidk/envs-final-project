/** Finds a free place beside the points of the most answered authors, to write their code. */

import { findArrowTip } from './arcShape'
import type { NetworkLayout, PlacedAuthor } from './networkLayout'

/** The size of six characters of `text-caption` in the monospace font, with its margin. */
export const NAME_WIDTH = 58
export const NAME_HEIGHT = 20
const SPACE_BESIDE_POINT = 4
// The text itself is a little narrower than its box.
const SMALLEST_RADIUS_AROUND_NAME = 27
// With this radius, the point stays visible above and below its name.
const SMALLEST_RADIUS_UNDER_NAME = 20
const HALF_SIZE_OF_ARROW = 6

/** A rectangle, by its centre. */
interface Box {
  x: number
  y: number
  halfWidth: number
  halfHeight: number
}

export interface PlacedName {
  code: string
  /** The centre of the text. */
  x: number
  y: number
  /** The point contains its whole name. */
  isInsidePoint: boolean
}

// Under the point first, like the caption of a picture, then all around it.
const DIRECTIONS = [
  [0, 1],
  [0, -1],
  [1, 0],
  [-1, 0],
  [1, 1],
  [-1, 1],
  [1, -1],
  [-1, -1],
  [0.5, 1],
  [-0.5, 1],
  [0.5, -1],
  [-0.5, -1],
] as const

/** Return the place of each name: the one that hides the least. */
export function placeNames(
  layout: NetworkLayout,
  namedAuthors: ReadonlySet<string>,
): PlacedName[] {
  // A line can go under a name, but the head of its arrow shows the direction.
  const arrowHeads = layout.arcs.map(({ source, target }) =>
    boxOfPoint({ ...findArrowTip(source, target), radius: HALF_SIZE_OF_ARROW }),
  )
  const obstacles = [...[...layout.authorOf.values()].map(boxOfPoint), ...arrowHeads]
  const names: PlacedName[] = []

  for (const code of namedAuthors) {
    const author = layout.authorOf.get(code)
    if (!author) continue
    // A name beside a large point would hide the authors all around it.
    if (author.radius >= SMALLEST_RADIUS_UNDER_NAME) {
      const isInsidePoint = author.radius >= SMALLEST_RADIUS_AROUND_NAME
      names.push({ code, x: author.x, y: author.y, isInsidePoint })
      continue
    }
    const box = findFreestBox(author, obstacles, layout)
    // The next names must not cover this one.
    obstacles.push(box)
    names.push({ code, x: box.x, y: box.y, isInsidePoint: false })
  }
  return names
}

function findFreestBox(
  author: PlacedAuthor,
  obstacles: readonly Box[],
  layout: NetworkLayout,
): Box {
  const boxes = DIRECTIONS.map(([right, down]) => boxOfName(author, right, down)).filter((box) =>
    isInFrame(box, layout),
  )
  const hiddenAreas = boxes.map((box) => measureHiddenArea(box, obstacles))
  return boxes[hiddenAreas.indexOf(Math.min(...hiddenAreas))] ?? boxOfName(author, 0, 1)
}

/** Return the box of a name beside the point: `right` and `down` go from -1 to 1. */
function boxOfName(author: PlacedAuthor, right: number, down: number): Box {
  const halfWidth = NAME_WIDTH / 2
  const halfHeight = NAME_HEIGHT / 2
  // In a corner, the round point leaves some room: the name can come closer.
  const edge = author.radius * (right !== 0 && down !== 0 ? Math.SQRT1_2 : 1) + SPACE_BESIDE_POINT
  return {
    x: author.x + right * (edge + halfWidth),
    y: author.y + down * (edge + halfHeight),
    halfWidth,
    halfHeight,
  }
}

function boxOfPoint({ x, y, radius }: Pick<PlacedAuthor, 'x' | 'y' | 'radius'>): Box {
  return { x, y, halfWidth: radius, halfHeight: radius }
}

function isInFrame(box: Box, { width, height }: NetworkLayout): boolean {
  return (
    box.x >= box.halfWidth &&
    box.x <= width - box.halfWidth &&
    box.y >= box.halfHeight &&
    box.y <= height - box.halfHeight
  )
}

function measureHiddenArea(box: Box, obstacles: readonly Box[]): number {
  return obstacles.reduce((total, obstacle) => {
    const sharedWidth = box.halfWidth + obstacle.halfWidth - Math.abs(box.x - obstacle.x)
    const sharedHeight = box.halfHeight + obstacle.halfHeight - Math.abs(box.y - obstacle.y)
    return total + Math.max(0, sharedWidth) * Math.max(0, sharedHeight)
  }, 0)
}
