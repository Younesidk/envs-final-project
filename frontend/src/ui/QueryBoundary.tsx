/**
 * Shows the data of the API, or what happens instead: the waiting, the error.
 *
 * Every block that reads the API is inside a `QueryBoundary`, so the four states of
 * DESIGN.md look the same everywhere. The block itself only handles the empty case.
 */

import type { UseQueryResult } from '@tanstack/react-query'
import { type ReactNode, useEffect, useState } from 'react'

import { useLanguage } from '../language/LanguageProvider'
import { ErrorMessage } from './ErrorMessage'
import { joinClasses } from './joinClasses'
import { SkeletonLines } from './Skeleton'

// A faster answer shows no skeleton at all: it would only be a flash.
const SKELETON_DELAY_MILLISECONDS = 150

/** Turns the types of the answers, `[A, B]`, into those of the queries that bring them. */
type QueriesOf<Answers extends readonly unknown[]> = {
  [Position in keyof Answers]: UseQueryResult<Answers[Position]>
}

interface QueryBoundaryProps<Answers extends readonly unknown[]> {
  /** One or several results of the hooks of `api/queries.ts`. */
  queries: readonly [...QueriesOf<Answers>]
  /** The shape of the result, made of `Skeleton`. By default, a few lines. */
  loading?: ReactNode
  /** Receives the answers, in the order of `queries`, when all of them have arrived. */
  children: (answers: Answers) => ReactNode
}

/**
 * Wait for the queries, then draw the block.
 *
 * Example:
 *
 *     <QueryBoundary queries={[alerts, refinements]}>
 *       {([alertList, suggestions]) => <AlertList alerts={alertList} />}
 *     </QueryBoundary>
 *
 * When a refresh fails, the old answers stay on screen: `PageHeader` says they are old.
 */
export function QueryBoundary<Answers extends readonly unknown[]>({
  queries,
  loading = <SkeletonLines />,
  children,
}: QueryBoundaryProps<Answers>) {
  // TypeScript loses the link between the two lists of types here.
  const allQueries = queries as readonly UseQueryResult[]
  const queriesWithoutAnswer = allQueries.filter((query) => query.data === undefined)
  const failedQuery = queriesWithoutAnswer.find((query) => query.isError)

  if (failedQuery?.error) {
    const retry = () => {
      for (const query of queriesWithoutAnswer) void query.refetch()
    }
    return <ErrorMessage error={failedQuery.error} onRetry={retry} />
  }
  if (queriesWithoutAnswer.length > 0) return <Loading>{loading}</Loading>

  // After a change of period, the numbers of the previous one stay until the new ones
  // arrive. They are paler, because they do not match the chosen period any more.
  const isShowingPreviousPeriod = allQueries.some((query) => query.isPlaceholderData)
  const answers = allQueries.map((query) => query.data) as unknown as Answers
  return (
    <div
      aria-busy={isShowingPreviousPeriod}
      className={joinClasses('transition-opacity', isShowingPreviousPeriod && 'opacity-50')}
    >
      {children(answers)}
    </div>
  )
}

/** Keep the place of the result at once, and show its shape a little later. */
function Loading({ children }: { children: ReactNode }) {
  const { say } = useLanguage()
  const [isVisible, setIsVisible] = useState(false)

  useEffect(() => {
    const timer = setTimeout(() => setIsVisible(true), SKELETON_DELAY_MILLISECONDS)
    return () => clearTimeout(timer)
  }, [])

  return (
    <div className={joinClasses('transition-opacity', !isVisible && 'opacity-0')}>
      <p role="status" className="sr-only">
        {say('Chargement…', 'Loading…')}
      </p>
      {children}
    </div>
  )
}
