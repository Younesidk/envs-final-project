/**
 * The memory of the answers of the API, and the rules for asking again.
 *
 * TanStack Query keeps each answer under a key. Two components that need the same data
 * share one request. The hooks are in `queries.ts`.
 */

import { keepPreviousData, QueryClient } from '@tanstack/react-query'

import { ApiRefusedRequestError } from './errors'

// Several blocks of a page ask for the same data at nearly the same time. An answer
// younger than this is used again without a new request.
const FRESH_MILLISECONDS = 5_000
const MAXIMUM_RETRIES = 1

/** Create the memory. The app has one, and each test has its own. */
export function createQueryClient(): QueryClient {
  return new QueryClient({
    defaultOptions: {
      queries: {
        staleTime: FRESH_MILLISECONDS,
        // The old numbers stay on screen while those of a new period are loading.
        placeholderData: keepPreviousData,
        retry: shouldRetry,
        // Coming back to the window must not change a chart that somebody is commenting
        // with the automatic refresh turned off.
        refetchOnWindowFocus: false,
        // By default, nothing is asked while the computer is offline. But the API runs on
        // this computer, and the demonstration works without internet.
        networkMode: 'always',
      },
      mutations: { networkMode: 'always' },
    },
  })
}

/** Try once more after a failure, unless the request itself is wrong (code 4xx). */
function shouldRetry(failureCount: number, error: Error): boolean {
  const isWrongRequest = error instanceof ApiRefusedRequestError && error.statusCode < 500
  return !isWrongRequest && failureCount < MAXIMUM_RETRIES
}
