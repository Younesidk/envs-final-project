/**
 * Chooses the place of each author: linked authors attract each other, the others move
 * away from each other.
 *
 * The position itself has no meaning. The first places are fixed and d3-force uses no
 * real chance, so the same graph always gives the same drawing.
 */

import {
  forceCollide,
  forceLink,
  forceManyBody,
  forceSimulation,
  forceX,
  forceY,
  type SimulationNodeDatum,
} from 'd3-force'

import type { ReplyGraphView } from '../../api/types'
import { lengthenShortArcs, moveOffArcs, type PlacedArc } from './arcClearance'
import { chooseHeight, createRadiusScale } from './networkMeasures'
import { compareCodes } from './replyGraph'
import { chooseStartingPlaces } from './startingPlaces'

/** One author, with a place in pixels. */
export interface PlacedAuthor {
  code: string
  repliesReceived: number
  repliesSent: number
  x: number
  y: number
  radius: number
}

export interface NetworkLayout {
  width: number
  height: number
  authorOf: ReadonlyMap<string, PlacedAuthor>
  arcs: readonly PlacedArc[]
}

// All these values were chosen by looking at drawings of 20, 40 and 100 authors.
const SIMULATION_STEPS = 300
const REPULSION = 7
const PULL_TO_THE_CENTRE = 0.05
const LARGEST_ARC_LENGTH = 90
const ARC_SHARE_OF_SPACE = 0.55
// Around a point, so that the authors who reply to the same person spread evenly.
const EMPTY_SHARE_OF_ARC = 0.2
// Enough for an arrowhead between two points.
const ROOM_AROUND_POINT = 7
// The names of the authors stand outside the points.
const FRAME_MARGIN = 26
const LARGEST_STRETCH = 1.5
const SETTLING_STEPS = 150

type MovingAuthor = PlacedAuthor & SimulationNodeDatum

/** Return a place for each author, inside a drawing of this width. */
export function placeAuthors(graph: ReplyGraphView, width: number): NetworkLayout {
  const height = chooseHeight(width, graph.nodes.length)
  const authors = createAuthors(graph, width)
  const authorOf = new Map(authors.map((author) => [author.code, author]))
  const arcs = createArcs(graph, authorOf)

  attractLinkedAuthors(authors, arcs, width, height)
  stretchToFrame(authors, width, height)
  makeRoom(authors, arcs, width, height)
  return { width, height, authorOf, arcs }
}

function createAuthors(graph: ReplyGraphView, width: number): MovingAuthor[] {
  const mostReplies = Math.max(0, ...graph.nodes.map((node) => node.replies_received))
  const radiusOf = createRadiusScale(mostReplies, width)

  // The API may send the same authors in another order. The place depends on the order, so
  // it must always be the same.
  const nodes = graph.nodes.toSorted((first, second) =>
    compareCodes(first.author_code, second.author_code),
  )
  return nodes.map((node) => ({
    code: node.author_code,
    repliesReceived: node.replies_received,
    repliesSent: node.replies_sent,
    radius: radiusOf(node.replies_received),
    x: 0,
    y: 0,
  }))
}

function createArcs(
  graph: ReplyGraphView,
  authorOf: ReadonlyMap<string, PlacedAuthor>,
): PlacedArc[] {
  const sortedArcs = graph.arcs.toSorted(
    (first, second) =>
      compareCodes(first.source, second.source) || compareCodes(first.target, second.target),
  )
  return sortedArcs.flatMap((arc) => {
    const source = authorOf.get(arc.source)
    const target = authorOf.get(arc.target)
    return source && target ? [{ source, target }] : []
  })
}

/** Let the forces work. Nothing is drawn meanwhile: the reader only sees the result. */
function attractLinkedAuthors(
  authors: MovingAuthor[],
  arcs: readonly PlacedArc[],
  width: number,
  height: number,
): void {
  const spaceForOneAuthor = Math.sqrt((width * height) / authors.length)
  const arcLength = Math.min(LARGEST_ARC_LENGTH, spaceForOneAuthor * ARC_SHARE_OF_SPACE)
  chooseStartingPlaces(authors, arcs, spaceForOneAuthor)

  forceSimulation(authors)
    .force(
      'arcs',
      // d3-force writes in the list of links, so it receives a copy.
      forceLink<MovingAuthor, PlacedArc>([...arcs]).distance(
        ({ source, target }) => arcLength + source.radius + target.radius,
      ),
    )
    .force('repulsion', forceManyBody().strength(-REPULSION * arcLength))
    .force(
      'collision',
      forceCollide<MovingAuthor>((author) => author.radius + arcLength * EMPTY_SHARE_OF_ARC),
    )
    // These two keep the separate conversations together. The pull is weaker along the
    // longer side of the frame, so the drawing takes the shape of the frame.
    .force('horizontal', forceX(0).strength((PULL_TO_THE_CENTRE * height) / width))
    .force('vertical', forceY(0).strength((PULL_TO_THE_CENTRE * width) / height))
    .stop()
    .tick(SIMULATION_STEPS)
}

/** Move and stretch the drawing so that it fills the frame. */
function stretchToFrame(authors: MovingAuthor[], width: number, height: number): void {
  const horizontal = measureStretch(authors, 'x', width)
  const vertical = measureStretch(authors, 'y', height)

  for (const author of authors) {
    author.x = horizontal(author.x)
    author.y = vertical(author.y)
  }
}

/** Return the function that turns the places along one side into pixels of the frame. */
function measureStretch(authors: readonly MovingAuthor[], axis: 'x' | 'y', length: number) {
  const start = Math.min(...authors.map((author) => author[axis] - author.radius))
  const end = Math.max(...authors.map((author) => author[axis] + author.radius))
  const roomForDrawing = length - 2 * FRAME_MARGIN
  // Two authors alone must not be thrown to the two ends of the frame.
  const stretch = Math.min(LARGEST_STRETCH, roomForDrawing / (end - start))

  return (place: number): number => length / 2 + (place - (start + end) / 2) * stretch
}

/** Shrinking can hide an arrow or a point behind another: move them, inside the frame. */
function makeRoom(
  authors: MovingAuthor[],
  arcs: readonly PlacedArc[],
  width: number,
  height: number,
): void {
  const simulation = forceSimulation(authors)
    .force('collision', forceCollide<MovingAuthor>((author) => author.radius + ROOM_AROUND_POINT))
    .stop()

  for (let step = 0; step < SETTLING_STEPS; step += 1) {
    simulation.tick()
    moveOffArcs(authors, arcs)
    lengthenShortArcs(arcs)
    for (const author of authors) {
      author.x = keepInside(author.x, author.radius, width)
      author.y = keepInside(author.y, author.radius, height)
    }
  }
}

function keepInside(place: number, radius: number, length: number): number {
  const margin = radius + ROOM_AROUND_POINT
  return Math.min(Math.max(place, margin), length - margin)
}
