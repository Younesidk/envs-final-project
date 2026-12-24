/** Follows the author that the reader looks at, with the mouse, a finger or the keyboard. */

import { type KeyboardEvent, useState } from 'react'

/**
 * Return the code of the observed author (`null` for none), and the events of the points.
 *
 * The mouse only passes over a point. A click gives it the focus, so the author stays
 * chosen when the mouse leaves, until a click somewhere else.
 *
 * `authorCodes` is the order of the arrow keys.
 */
export function useObservedAuthor(authorCodes: readonly string[]) {
  const [authorUnderMouse, setAuthorUnderMouse] = useState<string | null>(null)
  const [focusedAuthor, setFocusedAuthor] = useState<string | null>(null)
  const observedAuthor = authorUnderMouse ?? focusedAuthor
  // After a change of period, the author may have left the drawing.
  const isDrawn = observedAuthor !== null && authorCodes.includes(observedAuthor)

  function followKeyboard(event: KeyboardEvent<SVGGElement>, code: string): void {
    if (event.key === 'Escape') {
      setFocusedAuthor(null)
      return
    }
    const position = findNextPosition(event.key, authorCodes.indexOf(code), authorCodes.length)
    if (position === undefined) return
    event.preventDefault()
    focusPoint(event.currentTarget, authorCodes[position])
  }

  return {
    observedAuthor: isDrawn ? observedAuthor : null,
    eventsOf: (code: string) => ({
      onPointerEnter: () => setAuthorUnderMouse(code),
      onPointerLeave: () => setAuthorUnderMouse(null),
      onFocus: () => setFocusedAuthor(code),
      onBlur: () => setFocusedAuthor(null),
      onKeyDown: (event: KeyboardEvent<SVGGElement>) => followKeyboard(event, code),
    }),
  }
}

/** The points carry their code in `data-author`: see `AuthorPoint.tsx`. */
function focusPoint(currentPoint: SVGGElement, code: string): void {
  const points = currentPoint.parentElement?.querySelectorAll<SVGGElement>('[data-author]') ?? []
  const point = [...points].find((candidate) => candidate.dataset.author === code)
  point?.focus()
}

/** Return the new position in the list, or `undefined` if the key does nothing. */
function findNextPosition(key: string, position: number, count: number): number | undefined {
  switch (key) {
    case 'ArrowRight':
    case 'ArrowDown':
      return Math.min(position + 1, count - 1)
    case 'ArrowLeft':
    case 'ArrowUp':
      return Math.max(position - 1, 0)
    case 'Home':
      return 0
    case 'End':
      return count - 1
    default:
      return undefined
  }
}
