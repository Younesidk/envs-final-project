/**
 * Which brief is shown: the one of the address, `/note-de-synthese?note=3`.
 *
 * In the address, the choice survives a reload, the "back" button undoes it, and a link to
 * one precise brief can be sent to a colleague.
 */

import { useSearchParams } from 'react-router'

import type { BriefView } from '../../api/types'

const BRIEF_PARAMETER = 'note'

/** Return the end of the address that shows this brief: "?note=3". */
export function addressOfBrief(briefId: number): string {
  return `?${BRIEF_PARAMETER}=${briefId}`
}

/**
 * Find the brief to show. Without a choice in the address, it is the newest.
 *
 * The API sends the newest first, and `briefs` must not be empty. `isUnknownBrief` is true
 * when the address asks for a brief that is not in the list.
 */
export function useChosenBrief(briefs: readonly BriefView[]) {
  const [parameters] = useSearchParams()
  const requestedId = parameters.get(BRIEF_PARAMETER)
  const requestedBrief = briefs.find((brief) => String(brief.id) === requestedId)

  return {
    chosenBrief: requestedBrief ?? briefs[0],
    isUnknownBrief: requestedId !== null && requestedBrief === undefined,
  }
}
