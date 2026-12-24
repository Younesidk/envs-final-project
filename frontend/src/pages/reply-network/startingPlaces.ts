/**
 * Gives each author a first place, before the forces move them.
 *
 * The authors of one conversation start side by side. Started anywhere, two separate pairs
 * could stay crossed, and look like one conversation.
 */

import type { PlacedArc } from './arcClearance'
import type { PlacedAuthor } from './networkLayout'

// Points placed with this angle fill a disc without any pattern, like sunflower seeds.
const GOLDEN_ANGLE = Math.PI * (3 - Math.sqrt(5))
const DISTANCE_INSIDE_CONVERSATION = 8

/** Put the conversations on a large spiral, and the authors of each one on a small one. */
export function chooseStartingPlaces(
  authors: readonly PlacedAuthor[],
  arcs: readonly PlacedArc[],
  distanceBetweenAuthors: number,
): void {
  let placedAuthorCount = 0
  let conversationNumber = 0

  for (const conversation of findConversations(authors, arcs)) {
    // The first and largest one takes the centre. The next ones go around it.
    const distance = distanceBetweenAuthors * Math.sqrt(placedAuthorCount)
    const centreX = distance * Math.cos(conversationNumber * GOLDEN_ANGLE)
    const centreY = distance * Math.sin(conversationNumber * GOLDEN_ANGLE)

    conversation.forEach((author, position) => {
      const radius = DISTANCE_INSIDE_CONVERSATION * Math.sqrt(position)
      author.x = centreX + radius * Math.cos(position * GOLDEN_ANGLE)
      author.y = centreY + radius * Math.sin(position * GOLDEN_ANGLE)
    })
    placedAuthorCount += conversation.length
    conversationNumber += 1
  }
}

/**
 * Return the groups of authors linked by replies, the largest first.
 *
 * Course: Chapter 3, §4.4. Each one is a *composante connexe* of the graph.
 */
function findConversations(
  authors: readonly PlacedAuthor[],
  arcs: readonly PlacedArc[],
): PlacedAuthor[][] {
  const groupOf = new Map(authors.map((author) => [author, [author]]))

  for (const { source, target } of arcs) {
    const sourceGroup = groupOf.get(source) ?? []
    const targetGroup = groupOf.get(target) ?? []
    if (sourceGroup === targetGroup) continue
    // An arc between two groups makes them one.
    for (const author of targetGroup) {
      sourceGroup.push(author)
      groupOf.set(author, sourceGroup)
    }
  }
  return [...new Set(groupOf.values())].toSorted((first, second) => second.length - first.length)
}
