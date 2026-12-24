/** The publications that match the search, page by page. */

import { useEffect, useRef } from 'react'

import { useItems } from '../../api/queries'
import type { ItemPageView } from '../../api/types'
import { useFormatting } from '../../language/useFormatting'
import { useLanguage } from '../../language/LanguageProvider'
import { usePeriod } from '../../settings/PeriodProvider'
import { Button } from '../../ui/Button'
import { EmptyMessage, EmptyPeriodMessage } from '../../ui/EmptyMessage'
import { Pagination } from '../../ui/Pagination'
import { PublicationRow } from '../../ui/PublicationRow'
import { QueryBoundary } from '../../ui/QueryBoundary'
import { hasFilters } from './publicationAddress'
import { ResultsSkeleton } from './PublicationsSkeleton'
import type { PublicationSearch } from './usePublicationSearch'

const PUBLICATIONS_PER_PAGE = 20

/** Read one page of publications and draw it. */
export function PublicationResults({ search }: { search: PublicationSearch }) {
  const { say } = useLanguage()
  const { period } = usePeriod()
  const resultsRef = useRef<HTMLElement>(null)
  const items = useItems({
    hours: period.hours,
    ...search.filters,
    limit: PUBLICATIONS_PER_PAGE,
    offset: (search.page - 1) * PUBLICATIONS_PER_PAGE,
  })
  useExistingPage(search, items.isPlaceholderData ? undefined : items.data)

  // The button that was clicked is far below, or disappears. So the eyes and the keyboard
  // go back to the start of the list.
  function returnToStart(): void {
    resultsRef.current?.focus({ preventScroll: true })
    resultsRef.current?.scrollIntoView()
  }

  return (
    <section
      ref={resultsRef}
      tabIndex={-1}
      aria-label={say('Résultats', 'Results')}
      // The top bar of the phone must not cover the first line.
      className="scroll-mt-18 outline-none lg:scroll-mt-6"
    >
      <QueryBoundary queries={[items]} loading={<ResultsSkeleton />}>
        {([itemPage]) => (
          <ResultPage
            itemPage={itemPage}
            search={search}
            onChangePage={(page) => {
              search.goToPage(page)
              returnToStart()
            }}
            onRemoveFilters={() => {
              search.removeFilters()
              returnToStart()
            }}
          />
        )}
      </QueryBoundary>
    </section>
  )
}

/** An old address may ask for page 30 of a list that now has 12: go to the last one. */
function useExistingPage(search: PublicationSearch, itemPage: ItemPageView | undefined): void {
  const lastPage = itemPage && countPages(itemPage)
  const isBeyondLastPage = lastPage !== undefined && search.page > lastPage

  useEffect(() => {
    if (isBeyondLastPage) search.goToPage(lastPage, { replace: true })
  }, [isBeyondLastPage, lastPage])
}

function countPages({ total }: ItemPageView): number {
  return Math.max(1, Math.ceil(total / PUBLICATIONS_PER_PAGE))
}

interface ResultPageProps {
  itemPage: ItemPageView
  search: PublicationSearch
  onChangePage: (page: number) => void
  onRemoveFilters: () => void
}

function ResultPage({ itemPage, search, onChangePage, onRemoveFilters }: ResultPageProps) {
  if (itemPage.total === 0) {
    return hasFilters(search.filters) ? (
      <NothingMatches onRemoveFilters={onRemoveFilters} />
    ) : (
      <EmptyPeriodMessage />
    )
  }

  const pageCount = countPages(itemPage)
  return (
    <>
      <ResultsHeading
        total={itemPage.total}
        page={search.page}
        pageCount={pageCount}
        onRemoveFilters={hasFilters(search.filters) ? onRemoveFilters : null}
      />
      <ul className="mb-6 divide-y divide-line border-y border-line">
        {itemPage.items.map((item) => (
          <li key={item.id}>
            <PublicationRow item={item} search={search.filters.search} />
          </li>
        ))}
      </ul>
      <Pagination page={search.page} pageCount={pageCount} onChange={onChangePage} />
    </>
  )
}

interface ResultsHeadingProps {
  total: number
  page: number
  pageCount: number
  /** `null` when there is no filter to remove. */
  onRemoveFilters: (() => void) | null
}

/** "6 307 publications trouvées, page 2 sur 316". */
function ResultsHeading({ total, page, pageCount, onRemoveFilters }: ResultsHeadingProps) {
  const { say } = useLanguage()
  const { formatCount, formatNumber } = useFormatting()
  const [pageText, pageCountText] = [formatNumber(page), formatNumber(pageCount)]

  return (
    <div className="mb-3 flex min-h-10 flex-wrap items-center gap-x-4 gap-y-1">
      {/* `aria-live`: a screen reader says the new number after each filter. */}
      <h2 aria-live="polite" className="text-section tabular-nums">
        {formatCount(
          total,
          say('publication trouvée', 'publication found'),
          say('publications trouvées', 'publications found'),
        )}
      </h2>
      {pageCount > 1 && (
        <p className="text-caption text-ink-muted tabular-nums">
          {say(`page ${pageText} sur ${pageCountText}`, `page ${pageText} of ${pageCountText}`)}
        </p>
      )}
      {onRemoveFilters && (
        <Button variant="quiet" onClick={onRemoveFilters} className="-ml-3 sm:-mr-3 sm:ml-auto">
          {say('Retirer les filtres', 'Clear filters')}
        </Button>
      )}
    </div>
  )
}

function NothingMatches({ onRemoveFilters }: { onRemoveFilters: () => void }) {
  const { say } = useLanguage()
  return (
    <EmptyMessage
      title={say(
        'Aucune donnée pour cette période et ces filtres.',
        'No publications match these filters in this period',
      )}
    >
      <p>
        {say(
          'Retirez un filtre ou choisissez une période plus longue en haut de la page.',
          'Remove a filter or choose a longer time period at the top of the page.',
        )}
      </p>
      <Button onClick={onRemoveFilters} className="mt-4">
        {say('Retirer les filtres', 'Clear filters')}
      </Button>
    </EmptyMessage>
  )
}
