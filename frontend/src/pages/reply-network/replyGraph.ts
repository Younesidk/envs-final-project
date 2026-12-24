/**
 * Questions about the reply graph: who receives the most replies, who is linked to whom.
 *
 * Course: Chapter 3, §4.4, *graphe orienté*. The API sends a *graphe simple*: no author
 * replies to themselves, and there is at most one arc from A to B.
 */

import type { GraphNodeView, ReplyGraphView } from '../../api/types'

// Author codes are long and mean nothing to a reader, so only the most answered authors
// are named, with the first characters of their code.
const NAMED_AUTHOR_COUNT = 5
const SHORT_CODE_LENGTH = 6

/** Return the first characters of an author code, enough to recognise it. */
export function shortenCode(authorCode: string): string {
  return authorCode.slice(0, SHORT_CODE_LENGTH)
}

/** Return the authors, the most answered first. The code decides between two equals. */
export function sortMostAnsweredFirst(nodes: readonly GraphNodeView[]): GraphNodeView[] {
  return nodes.toSorted(
    (first, second) =>
      second.replies_received - first.replies_received ||
      compareCodes(first.author_code, second.author_code),
  )
}

/** Return the codes of the five most answered authors. Nobody without a reply is in it. */
export function findNamedAuthors(nodes: readonly GraphNodeView[]): ReadonlySet<string> {
  const answeredAuthors = nodes.filter((node) => node.replies_received > 0)
  const mostAnswered = sortMostAnsweredFirst(answeredAuthors).slice(0, NAMED_AUTHOR_COUNT)
  return new Set(mostAnswered.map((node) => node.author_code))
}

/** Return the author and everybody linked to them, whatever the direction of the arc. */
export function findNeighbourhood(
  graph: ReplyGraphView,
  authorCode: string,
): ReadonlySet<string> {
  const authors = new Set([authorCode])
  for (const { source, target } of graph.arcs) {
    if (source === authorCode) authors.add(target)
    if (target === authorCode) authors.add(source)
  }
  return authors
}

/**
 * Count the replies of an author, received or sent, that have no arrow in the drawing.
 *
 * The API counts the replies in the whole graph, but it sends only a part of the authors.
 */
export function countHiddenReplies(graph: ReplyGraphView, author: GraphNodeView): number {
  const code = author.author_code
  const drawnReplies = graph.arcs
    .filter((arc) => arc.source === code || arc.target === code)
    .reduce((total, arc) => total + arc.reply_count, 0)
  return author.replies_received + author.replies_sent - drawnReplies
}

/** Give the same order on every computer, whatever its language. */
export function compareCodes(first: string, second: string): number {
  if (first === second) return 0
  return first < second ? -1 : 1
}
