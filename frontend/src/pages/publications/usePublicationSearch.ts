/** The current search of the page: its filters, its page number, and how to change them. */

import { useEffect, useState } from 'react'
import { useSearchParams } from 'react-router'

import type { WatchSheetView } from '../../api/types'
import { usePeriod } from '../../settings/PeriodProvider'
import {
  NO_FILTERS,
  type PublicationFilters,
  readFilters,
  readPage,
  writeAddress,
} from './publicationAddress'

interface ChangeOptions {
  /** The "back" button of the browser skips the previous address. */
  replace?: boolean
}

export interface PublicationSearch {
  filters: PublicationFilters
  page: number
  /** Change some filters and keep the others. The results start again at page 1. */
  changeFilters: (changes: Partial<PublicationFilters>, options?: ChangeOptions) => void
  removeFilters: () => void
  goToPage: (page: number, options?: ChangeOptions) => void
}

/** Read the search in the address of the page. Every change is written there too. */
export function usePublicationSearch(watchSheet: WatchSheetView): PublicationSearch {
  const [address, setAddress] = useSearchParams()
  const filters = readFilters(address, watchSheet)

  function goToPage(page: number, options?: ChangeOptions): void {
    setAddress(writeAddress(filters, page), options)
  }

  return {
    filters,
    page: usePageOfPeriod(readPage(address), () => goToPage(1, { replace: true })),
    changeFilters: (changes, options) =>
      setAddress(writeAddress({ ...filters, ...changes }), options),
    removeFilters: () => setAddress(writeAddress(NO_FILTERS)),
    goToPage,
  }
}

/**
 * Return the page to show: the one of the address, or 1 just after a change of period.
 *
 * Page 12 of the last 30 days may not exist in the last hour. The period is not in the
 * address, so the page number must be corrected here.
 */
function usePageOfPeriod(addressPage: number, returnToFirstPage: () => void): number {
  const { period } = usePeriod()
  const [periodOfPage, setPeriodOfPage] = useState(period.id)
  const isNewPeriod = period.id !== periodOfPage
  const isAddressOutdated = isNewPeriod && addressPage !== 1

  useEffect(() => {
    if (isAddressOutdated) returnToFirstPage()
    else setPeriodOfPage(period.id)
  }, [isAddressOutdated, period.id])

  return isNewPeriod ? 1 : addressPage
}
