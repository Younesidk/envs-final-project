/**
 * How old the numbers on screen are, for the header of the page.
 *
 * It looks at every answer of the API that the page uses at this moment, so no page has
 * to pass anything.
 */

import { type Query, type QueryClient, useQueryClient } from '@tanstack/react-query'
import { useSyncExternalStore } from 'react'

interface DataFreshness {
  /** When the last answer arrived, or `null` before the first one. */
  updatedAt: Date | null
  /** The last refresh failed: the numbers on screen are older than they should be. */
  isOutdated: boolean
  /** Ask again for the answers that failed. */
  retry: () => void
}

/** Follow the age of the data used by the page. */
export function useDataFreshness(): DataFreshness {
  const queryClient = useQueryClient()
  const subscribe = (onChange: () => void) => queryClient.getQueryCache().subscribe(onChange)

  const updateTime = useSyncExternalStore(subscribe, () => findLastUpdateTime(queryClient))
  const isOutdated = useSyncExternalStore(subscribe, () =>
    listUsedQueries(queryClient).some(hasFailedRefresh),
  )

  return {
    updatedAt: updateTime === 0 ? null : new Date(updateTime),
    isOutdated,
    retry: () => {
      void queryClient.refetchQueries({ type: 'active', predicate: hasFailedRefresh })
    },
  }
}

function findLastUpdateTime(queryClient: QueryClient): number {
  const updateTimes = listUsedQueries(queryClient).map((query) => query.state.dataUpdatedAt)
  return Math.max(0, ...updateTimes)
}

function listUsedQueries(queryClient: QueryClient): Query[] {
  return queryClient.getQueryCache().findAll({ type: 'active' })
}

/** The old answer is still there, but the last request failed. */
function hasFailedRefresh(query: Query): boolean {
  return query.state.status === 'error' && query.state.data !== undefined
}
