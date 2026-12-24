/** The sizes of the drawing: its height, and the point of each author. */

const HEIGHT_FOR_ONE_PIXEL_OF_WIDTH = 0.56
// On a phone the drawing is narrow, so it grows downwards with the number of authors.
const SMALLEST_HEIGHT = 420
const EXTRA_HEIGHT_PER_AUTHOR = 2.4
const FEW_AUTHORS = 12
const HEIGHT_FOR_FEW_AUTHORS = 320

const LARGEST_RADIUS = 32
const LARGEST_RADIUS_ON_PHONE = 28
const PHONE_WIDTH = 560
// Without this limit, authors with one reply would all be huge on a quiet day.
const LARGEST_RADIUS_FOR_ONE_REPLY = 7
const SMALLEST_RADIUS = 3
/** An author without any reply is a small empty circle: an area of 0 would be invisible. */
export const RADIUS_WITHOUT_REPLY = 4

/** Return the height of the drawing, in pixels. */
export function chooseHeight(width: number, authorCount: number): number {
  if (authorCount < FEW_AUTHORS) return HEIGHT_FOR_FEW_AUTHORS
  return Math.max(
    width * HEIGHT_FOR_ONE_PIXEL_OF_WIDTH,
    SMALLEST_HEIGHT + authorCount * EXTRA_HEIGHT_PER_AUTHOR,
  )
}

/** Return the function that gives the radius of an author from the replies received. */
export function createRadiusScale(mostReplies: number, width: number) {
  const largestRadius = width < PHONE_WIDTH ? LARGEST_RADIUS_ON_PHONE : LARGEST_RADIUS
  const radiusForOneReply = Math.min(
    LARGEST_RADIUS_FOR_ONE_REPLY,
    largestRadius / Math.sqrt(Math.max(mostReplies, 1)),
  )

  return (repliesReceived: number): number => {
    if (repliesReceived === 0) return RADIUS_WITHOUT_REPLY
    // The square root makes the *area* of the point follow the number of replies.
    return Math.max(SMALLEST_RADIUS, radiusForOneReply * Math.sqrt(repliesReceived))
  }
}
