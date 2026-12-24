/**
 * The yellow highlighter, the signature of the app: "the watch noticed this".
 *
 * DESIGN.md lists the few places where it may be used. Each new use makes the others
 * weaker, so do not add one to decorate.
 */

import type { ReactNode } from 'react'

import { joinClasses } from './joinClasses'

/** Put one stroke of highlighter behind a word or a number. */
export function Highlight({ children }: { children: ReactNode }) {
  return (
    <mark
      // The corners are uneven, like the two ends of a real stroke. `clone` gives each
      // line its own stroke when the text is cut in two.
      className={joinClasses(
        'box-decoration-clone bg-highlight px-[0.2em] text-on-highlight',
        '[border-radius:0.15em_0.4em_0.2em_0.45em]',
      )}
    >
      {children}
    </mark>
  )
}
