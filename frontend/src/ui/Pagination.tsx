/** The numbers of the pages under a long list. */

import { ChevronLeft, ChevronRight } from 'lucide-react'
import type { ReactNode } from 'react'

import { useFormatting } from '../language/useFormatting'
import { useLanguage } from '../language/LanguageProvider'
import { joinClasses } from './joinClasses'

const GAP = 'gap'
// First, gap, three pages, gap, last. The row then has the same length on every page, so
// the buttons do not move under the mouse.
const MAXIMUM_PLACES = 7
const PLACES_BEFORE_A_GAP = 5

interface PaginationProps {
  /** The current page. The first page is 1. */
  page: number
  pageCount: number
  onChange: (page: number) => void
}

/** Draw "previous", the numbers with gaps, and "next". Nothing if there is one page. */
export function Pagination({ page, pageCount, onChange }: PaginationProps) {
  const { say } = useLanguage()
  if (pageCount <= 1) return null

  return (
    <nav aria-label={say('Pages de résultats', 'Results pages')}>
      <ul className="flex flex-wrap items-center gap-0.5 sm:gap-1">
        <PageButton
          label={say('Page précédente', 'Previous page')}
          isDisabled={page <= 1}
          onClick={() => onChange(page - 1)}
        >
          <ChevronLeft size={18} strokeWidth={1.5} aria-hidden />
        </PageButton>

        {listPagePlaces(page, pageCount).map((place, position) =>
          place === GAP ? (
            <li key={`gap ${position}`} aria-hidden className="w-6 text-center text-ink-muted">
              …
            </li>
          ) : (
            <NumberedPage key={place} number={place} page={page} onChange={onChange} />
          ),
        )}

        <PageButton
          label={say('Page suivante', 'Next page')}
          isDisabled={page >= pageCount}
          onClick={() => onChange(page + 1)}
        >
          <ChevronRight size={18} strokeWidth={1.5} aria-hidden />
        </PageButton>
      </ul>
    </nav>
  )
}

/**
 * Return the pages to show, and the gaps between them.
 *
 * Page 6 of 12 gives [1, 'gap', 5, 6, 7, 'gap', 12].
 */
export function listPagePlaces(page: number, pageCount: number): (number | typeof GAP)[] {
  if (pageCount <= MAXIMUM_PLACES) return listNumbers(1, pageCount)

  const isNearStart = page < PLACES_BEFORE_A_GAP
  const isNearEnd = page > pageCount - PLACES_BEFORE_A_GAP + 1
  if (isNearStart) return [...listNumbers(1, PLACES_BEFORE_A_GAP), GAP, pageCount]
  if (isNearEnd) return [1, GAP, ...listNumbers(pageCount - PLACES_BEFORE_A_GAP + 1, pageCount)]
  return [1, GAP, page - 1, page, page + 1, GAP, pageCount]
}

function listNumbers(first: number, last: number): number[] {
  return Array.from({ length: last - first + 1 }, (_, position) => first + position)
}

interface NumberedPageProps {
  number: number
  page: number
  onChange: (page: number) => void
}

function NumberedPage({ number, page, onChange }: NumberedPageProps) {
  const { say } = useLanguage()
  const { formatNumber } = useFormatting()
  const shownNumber = formatNumber(number)

  return (
    <PageButton
      label={say(`Page ${shownNumber}`, `Page ${shownNumber}`)}
      isCurrent={number === page}
      onClick={() => onChange(number)}
    >
      {shownNumber}
    </PageButton>
  )
}

interface PageButtonProps {
  label: string
  isCurrent?: boolean
  isDisabled?: boolean
  onClick: () => void
  children: ReactNode
}

function PageButton({ label, isCurrent, isDisabled, onClick, children }: PageButtonProps) {
  return (
    <li>
      <button
        type="button"
        aria-label={label}
        aria-current={isCurrent ? 'page' : undefined}
        disabled={isDisabled}
        onClick={onClick}
        className={joinClasses(
          'flex h-10 min-w-9 items-center justify-center rounded-control px-2 font-medium',
          'tabular-nums transition-colors disabled:cursor-not-allowed disabled:opacity-40',
          'sm:min-w-10',
          isCurrent ? 'bg-ink text-canvas' : 'text-ink-secondary enabled:hover:bg-raised',
        )}
      >
        {children}
      </button>
    </li>
  )
}
