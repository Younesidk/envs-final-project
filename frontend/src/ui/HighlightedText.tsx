/** A text written by a stranger, in which the searched word is highlighted. */

import { Fragment } from 'react'

import { Highlight } from './Highlight'

interface HighlightedTextProps {
  text: string
  /** The searched word or phrase. Capitals do not matter. Empty: nothing is marked. */
  search?: string | null
}

/**
 * Show the text exactly as it was written, with each match marked.
 *
 * A post can contain HTML: a fake link, a script, an image that tracks the reader. React
 * shows a text as plain characters, so nothing in it can act on the page. That is why the
 * text is cut into pieces here, and never put together as HTML.
 */
export function HighlightedText({ text, search }: HighlightedTextProps) {
  const searchedWord = search?.trim()
  if (!searchedWord) return text

  // The brackets of the pattern make `split` keep the matches: the pieces at the odd
  // positions (1, 3, 5...) are the matches, the others are the text between them.
  const pattern = new RegExp(`(${escapeForPattern(searchedWord)})`, 'giu')
  return text
    .split(pattern)
    .map((piece, position) =>
      position % 2 === 1 ? (
        <Highlight key={position}>{piece}</Highlight>
      ) : (
        <Fragment key={position}>{piece}</Fragment>
      ),
    )
}

/** Searching "3.5" must find "3.5" and not "345": a dot means "any character" in a pattern. */
function escapeForPattern(text: string): string {
  return text.replace(/[\\^$.*+?()[\]{}|/]/g, '\\$&')
}
