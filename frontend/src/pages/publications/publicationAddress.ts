/**
 * The filters and the page number, as they are written in the address of the page:
 * "/publications?brand=Claude&tone=negative&page=2".
 *
 * Kept there, a search can be shared, and it survives a reload or a change of language.
 * The names are those of the API. Anybody can type an address, so each value is checked
 * here: an unknown one is ignored, and never sent to the API.
 */

import type { SourceType, Tone, WatchSheetView } from '../../api/types'
import { SOURCE_TYPE_LABELS, TONE_LABELS } from '../../language/labels'

/** What the reader looks for. `null` means "no filter". */
export interface PublicationFilters {
  brand: string | null
  sourceType: SourceType | null
  tone: Tone | null
  watchType: string | null
  search: string | null
}

export const NO_FILTERS: PublicationFilters = {
  brand: null,
  sourceType: null,
  tone: null,
  watchType: null,
  search: null,
}

export const SOURCE_TYPES = Object.keys(SOURCE_TYPE_LABELS) as SourceType[]
export const TONES = Object.keys(TONE_LABELS) as Tone[]

/** The API refuses a longer search. */
export const LONGEST_SEARCH = 200

const FIRST_PAGE = 1
// From 1 to 999999. A longer number would be too large for the database.
const PAGE_NUMBER_PATTERN = /^[1-9]\d{0,5}$/

/** Read the filters. The brands and the *types de veille* come from the watch sheet. */
export function readFilters(
  address: URLSearchParams,
  watchSheet: WatchSheetView,
): PublicationFilters {
  return {
    brand: findKnownValue(watchSheet.brands, address.get('brand')),
    sourceType: findKnownValue(SOURCE_TYPES, address.get('source_type')),
    tone: findKnownValue(TONES, address.get('tone')),
    watchType: findKnownValue(watchSheet.watch_types, address.get('watch_type')),
    search: readSearch(address.get('search')),
  }
}

/** Read the page number. The first page is 1. */
export function readPage(address: URLSearchParams): number {
  const text = address.get('page') ?? ''
  return PAGE_NUMBER_PATTERN.test(text) ? Number(text) : FIRST_PAGE
}

/** Write the address of one page of results, without what has its usual value. */
export function writeAddress(filters: PublicationFilters, page = FIRST_PAGE): URLSearchParams {
  const values = {
    brand: filters.brand,
    source_type: filters.sourceType,
    tone: filters.tone,
    watch_type: filters.watchType,
    search: filters.search,
    page: page === FIRST_PAGE ? null : String(page),
  }

  const address = new URLSearchParams()
  for (const [name, value] of Object.entries(values)) {
    if (value !== null) address.set(name, value)
  }
  return address
}

/** Say if at least one filter is chosen. */
export function hasFilters(filters: PublicationFilters): boolean {
  return Object.values(filters).some((value) => value !== null)
}

function findKnownValue<Value extends string>(
  knownValues: readonly Value[],
  text: string | null,
): Value | null {
  return knownValues.find((value) => value === text) ?? null
}

function readSearch(text: string | null): string | null {
  const search = text?.trim() ?? ''
  return search === '' || search.length > LONGEST_SEARCH ? null : search
}
