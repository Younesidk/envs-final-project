/** A sentence in which some words are course terms, kept in French. */

import { Fragment } from 'react'

const TERM_MARK = '*'

/**
 * Write the text, and set apart what stands between two asterisks.
 *
 * `Curation (*curation*)` shows the second word in a stronger weight. It is announced as
 * French, so that a screen reader reads it with the right voice in an English sentence.
 */
export function CourseText({ children }: { children: string }) {
  // Cut at each mark: the pieces at the odd positions were between two marks.
  return children.split(TERM_MARK).map((piece, position) => {
    const isCourseTerm = position % 2 === 1
    if (!isCourseTerm) return <Fragment key={position}>{piece}</Fragment>
    return (
      <span key={position} lang="fr" className="font-medium">
        {piece}
      </span>
    )
  })
}
