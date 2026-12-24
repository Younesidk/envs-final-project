/**
 * The colour of each brand, the same on every page and in every chart.
 *
 * A brand takes the colour of its position in the watch sheet, not of its rank in a chart.
 * So its colour does not change when its number of mentions changes.
 */

import { useWatchSheet } from '../api/queries'

const PALETTE_SIZE = 8
// Beyond the palette, brands are grey: using a colour twice would lie.
const GREY = 'var(--color-ink-muted)'

export interface BrandColours {
  /** The brands in the order of the watch sheet. Empty until the sheet has arrived. */
  brands: readonly string[]
  /** Return the colour of a brand, for the `style` of an element or the `fill` of a shape. */
  colourOf: (brand: string) => string
}

/**
 * Return the brands and their colours.
 *
 * The colours are CSS variables, so a chart follows a change of theme by itself. Add
 * `useWatchSheet()` to the queries of the `QueryBoundary` around the chart: without the
 * sheet, no brand has a colour yet.
 */
export function useBrandColours(): BrandColours {
  const brands = useWatchSheet().data?.brands ?? []

  function colourOf(brand: string): string {
    const position = brands.indexOf(brand)
    const hasColour = position >= 0 && position < PALETTE_SIZE
    return hasColour ? `var(--color-brand-${position + 1})` : GREY
  }

  return { brands, colourOf }
}
