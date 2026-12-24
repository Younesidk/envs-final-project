/** The number of authors to draw, chosen with the slider and remembered for the session. */

import { useEffect, useState } from 'react'

import { useStoredChoice } from '../../settings/useStoredChoice'

export const FEWEST_AUTHORS = 20
export const MOST_AUTHORS = 100
export const AUTHORS_PER_STEP = 10
const DEFAULT_AUTHORS = 40
const MAXIMUM_AUTHORS_KEY = 'veille.maximum-authors'

// While the slider moves, the page waits for this pause before it asks the API.
const PAUSE_MILLISECONDS = 300

/**
 * Return the number under the finger (`shownCount`), and the one to ask the API for
 * (`requestedCount`), which follows after a pause.
 */
export function useMaximumAuthors() {
  const [storedCount, storeCount] = useStoredChoice({
    storage: 'session',
    key: MAXIMUM_AUTHORS_KEY,
    choices: listPossibleCounts().map(String),
    defaultChoice: String(DEFAULT_AUTHORS),
  })
  const requestedCount = Number(storedCount)
  const [shownCount, setShownCount] = useState(requestedCount)

  useEffect(() => {
    if (shownCount === requestedCount) return
    const timer = setTimeout(() => storeCount(String(shownCount)), PAUSE_MILLISECONDS)
    // A new move of the slider cancels the previous one.
    return () => clearTimeout(timer)
  })

  return { shownCount, requestedCount, changeCount: setShownCount }
}

function listPossibleCounts(): number[] {
  const stepCount = (MOST_AUTHORS - FEWEST_AUTHORS) / AUTHORS_PER_STEP
  return Array.from(
    { length: stepCount + 1 },
    (_, step) => FEWEST_AUTHORS + step * AUTHORS_PER_STEP,
  )
}
