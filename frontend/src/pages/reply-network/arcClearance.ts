/**
 * Keeps each arrow readable: long enough, and without the point of another author on it.
 *
 * Without room between two points, the head of the arrow disappears, and with it the
 * direction of the reply. And an arrow from A to B that crosses the point C looks like two
 * arrows, from A to C and from C to B: the drawing would say something false.
 */

import type { PlacedAuthor } from './networkLayout'

const SMALLEST_DISTANCE = 13
// The head of the arrow, and a piece of line to see where it comes from.
const SMALLEST_ARC_LENGTH = 24
// A small move at each step: a point pushed too far would land on another arrow.
const SHARE_OF_MOVE = 0.5

/** One arrow, by the authors at its two ends. */
export interface PlacedArc {
  source: PlacedAuthor
  target: PlacedAuthor
}

/** Move the two ends of a short arrow away from each other. */
export function lengthenShortArcs(arcs: readonly PlacedArc[]): void {
  for (const { source, target } of arcs) {
    const arcX = target.x - source.x
    const arcY = target.y - source.y
    const distance = Math.hypot(arcX, arcY)
    const missingLength = source.radius + target.radius + SMALLEST_ARC_LENGTH - distance
    if (distance === 0 || missingLength <= 0) continue

    // Each end does half of the way.
    const moveX = ((arcX / distance) * missingLength) / 2
    const moveY = ((arcY / distance) * missingLength) / 2
    source.x -= moveX
    source.y -= moveY
    target.x += moveX
    target.y += moveY
  }
}

/** Move each point a little away from the arrows that are not its own. */
export function moveOffArcs(authors: readonly PlacedAuthor[], arcs: readonly PlacedArc[]): void {
  for (const arc of arcs) {
    for (const author of authors) {
      if (author !== arc.source && author !== arc.target) moveOffArc(author, arc)
    }
  }
}

function moveOffArc(author: PlacedAuthor, { source, target }: PlacedArc): void {
  const arcX = target.x - source.x
  const arcY = target.y - source.y
  const arcLength = Math.hypot(arcX, arcY)
  if (arcLength === 0) return

  // How far along the arrow the author stands: 0 at the source, 1 at the target.
  const progress =
    ((author.x - source.x) * arcX + (author.y - source.y) * arcY) / (arcLength * arcLength)
  if (progress <= 0 || progress >= 1) return

  // The distance to the arrow. Its sign says on which side of it the author stands.
  const distance = ((author.y - source.y) * arcX - (author.x - source.x) * arcY) / arcLength
  const missingDistance = author.radius + SMALLEST_DISTANCE - Math.abs(distance)
  if (missingDistance <= 0) return

  const move = missingDistance * SHARE_OF_MOVE * (distance < 0 ? -1 : 1)
  author.x -= (arcY / arcLength) * move
  author.y += (arcX / arcLength) * move
}
