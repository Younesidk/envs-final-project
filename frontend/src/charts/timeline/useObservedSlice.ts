/** Follows the slice of the timeline that the reader looks at, with the mouse or the keys. */

import { type KeyboardEvent, type PointerEvent, useState } from 'react'

import type { TimelineMeasures } from './timelineMeasures'

/** Return the position of the slice (`null` for none), and the events for the drawing. */
export function useObservedSlice(lastPosition: number, measures: TimelineMeasures) {
  const [observedPosition, setObservedPosition] = useState<number | null>(null)
  // After a change of period there may be fewer slices than before.
  const position = observedPosition === null ? null : Math.min(observedPosition, lastPosition)

  function followPointer(event: PointerEvent<HTMLElement>): void {
    const area = event.currentTarget.getBoundingClientRect()
    setObservedPosition(measures.findSlicePosition(event.clientX - area.left))
  }

  function followKeyboard(event: KeyboardEvent): void {
    const newPosition = findNextPosition(event.key, position ?? lastPosition, lastPosition)
    if (newPosition === undefined) return
    event.preventDefault()
    setObservedPosition(newPosition)
  }

  return {
    position,
    onPointerDown: followPointer,
    onPointerMove: followPointer,
    onPointerLeave: () => setObservedPosition(null),
    onKeyDown: followKeyboard,
    // With the keyboard, start with the most recent slice.
    onFocus: () => setObservedPosition((current) => current ?? lastPosition),
    onBlur: () => setObservedPosition(null),
  }
}

/** Return the new slice, `null` to close the details, `undefined` if the key does nothing. */
function findNextPosition(
  key: string,
  position: number,
  lastPosition: number,
): number | null | undefined {
  switch (key) {
    case 'ArrowRight':
    case 'ArrowUp':
      return Math.min(position + 1, lastPosition)
    case 'ArrowLeft':
    case 'ArrowDown':
      return Math.max(position - 1, 0)
    case 'Home':
      return 0
    case 'End':
      return lastPosition
    case 'Escape':
      return null
    default:
      return undefined
  }
}
