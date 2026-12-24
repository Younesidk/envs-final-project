/**
 * The shape of an arc: a line from edge to edge, and the head of its arrow.
 *
 * Course: Chapter 3, §4.4. An *arc* from A to B means "A replied to B".
 */

import type { PlacedAuthor } from './networkLayout'

const ARROW_LENGTH = 8
const ARROW_HALF_WIDTH = 3.5
const SPACE_BEFORE_POINT = 2
// When A and B replied to each other, their two arcs bend, each on its own side.
const BEND = 0.16

export interface ArcShape {
  /** The `d` of the two SVG paths. */
  line: string
  arrowHead: string
}

interface Point {
  x: number
  y: number
}

/** Return the shape of the arc. `isMutual`: the target also replied to the source. */
export function drawArc(source: PlacedAuthor, target: PlacedAuthor, isMutual: boolean): ArcShape {
  const bend = isMutual ? BEND : 0
  const bendX = -(target.y - source.y) * bend
  const bendY = (target.x - source.x) * bend
  const middle = findMiddle(source, target)
  const bentMiddle = { x: middle.x + bendX, y: middle.y + bendY }

  // The arrow touches the edge of the target, so a large point never hides it.
  const tipDistance = target.radius + SPACE_BEFORE_POINT
  const start = moveTowards(source, bentMiddle, source.radius + SPACE_BEFORE_POINT)
  const tip = moveTowards(target, bentMiddle, tipDistance)
  const base = moveTowards(target, bentMiddle, tipDistance + ARROW_LENGTH)

  // The line bends between its own two ends: the middle of the authors can be inside a
  // large point.
  const lineMiddle = findMiddle(start, base)
  const control = { x: lineMiddle.x + bendX, y: lineMiddle.y + bendY }
  return {
    line: `M${write(start)}Q${write(control)} ${write(base)}`,
    arrowHead: drawArrowHead(tip, base),
  }
}

/** Return the point where a straight arrow touches its target. */
export function findArrowTip(source: PlacedAuthor, target: PlacedAuthor): Point {
  return moveTowards(target, source, target.radius + SPACE_BEFORE_POINT)
}

function drawArrowHead(tip: Point, base: Point): string {
  const sideX = ((tip.y - base.y) / ARROW_LENGTH) * ARROW_HALF_WIDTH
  const sideY = ((tip.x - base.x) / ARROW_LENGTH) * ARROW_HALF_WIDTH
  const left = { x: base.x + sideX, y: base.y - sideY }
  const right = { x: base.x - sideX, y: base.y + sideY }
  return `M${write(tip)}L${write(left)}L${write(right)}Z`
}

function findMiddle(first: Point, second: Point): Point {
  return { x: (first.x + second.x) / 2, y: (first.y + second.y) / 2 }
}

/** Return the point at this distance from `start`, in the direction of `goal`. */
function moveTowards(start: Point, goal: Point, distance: number): Point {
  const wholeDistance = Math.hypot(goal.x - start.x, goal.y - start.y)
  if (wholeDistance === 0) return start
  const share = distance / wholeDistance
  return { x: start.x + (goal.x - start.x) * share, y: start.y + (goal.y - start.y) * share }
}

function write({ x, y }: Point): string {
  return `${x.toFixed(1)} ${y.toFixed(1)}`
}
