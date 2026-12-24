/** The background of a mark in the table of the sources: more ink for a higher mark. */

const LOWEST_MARK = 1
const HIGHEST_MARK = 5
// The share of ink in a cell. With more than 38 %, the number in the cell would be hard to
// read: its contrast would fall under 4.5 in the dark theme.
const INK_OF_LOWEST_MARK = 4
const INK_OF_HIGHEST_MARK = 38

/**
 * Return the colour of a mark, a mix of ink and paper that works in both themes.
 *
 * The scale always covers 1 to 5. If it followed the marks on screen, a source with 3.9
 * would look terrible next to one with 4.1.
 */
export function tintOfMark(mark: number): string {
  const position = (mark - LOWEST_MARK) / (HIGHEST_MARK - LOWEST_MARK)
  const inkPercent = INK_OF_LOWEST_MARK + position * (INK_OF_HIGHEST_MARK - INK_OF_LOWEST_MARK)
  return `color-mix(in srgb, var(--color-ink) ${inkPercent}%, var(--color-canvas))`
}
