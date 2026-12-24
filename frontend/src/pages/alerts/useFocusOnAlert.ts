/** Moves the keyboard, and the screen if needed, to the alert that has just been opened. */

import { useEffect, useRef } from 'react'

/** The place of the open alert, or of the sentence that says that there is none. */
export const OPEN_ALERT_ELEMENT_ID = 'alerte-ouverte'

/** Return the `id` of the line of one alert in the queue. */
export function queueLineIdOf(alertId: number): string {
  return `alerte-${alertId}`
}

const PHONE_TOP_BAR_HEIGHT = 56

/**
 * Return a function that remembers where the focus must go next.
 *
 * The element is not on the page yet when the user clicks. So the focus moves later, when
 * `drawnAlert` changes. Give `null` to cancel, for example when the verdict is refused.
 */
export function useFocusOnAlert(drawnAlert: string): (elementId: string | null) => void {
  const nextElementId = useRef<string | null>(null)

  useEffect(() => {
    if (nextElementId.current === null) return
    const element = document.getElementById(nextElementId.current)
    nextElementId.current = null
    if (element) goToElement(element)
  }, [drawnAlert])

  return (elementId) => {
    nextElementId.current = elementId
  }
}

/** Give the focus. The page only scrolls if the start of the element is badly placed. */
function goToElement(element: HTMLElement): void {
  element.focus({ preventScroll: true })
  const { top } = element.getBoundingClientRect()
  const isWellPlaced = top >= PHONE_TOP_BAR_HEIGHT && top < window.innerHeight / 2
  if (!isWellPlaced) element.scrollIntoView()
}
