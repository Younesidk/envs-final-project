/** A link towards another page of the app, inside a sentence or alone. */

import type { ReactNode } from 'react'
import { Link } from 'react-router'

import { joinClasses } from './joinClasses'

/** The look of every link in a text. The menu and the lists have their own. */
export const TEXT_LINK_CLASSES = joinClasses(
  'relative rounded-tag font-medium text-ink underline decoration-line-strong',
  'underline-offset-4 transition-colors hover:decoration-ink',
  // On a phone, the finger can touch 12 px above and below the text.
  'max-lg:after:absolute max-lg:after:-inset-y-3 max-lg:after:inset-x-0',
)

/** `to` is an address of `PATHS`. */
export function PageLink({ to, children }: { to: string; children: ReactNode }) {
  return (
    <Link to={to} className={TEXT_LINK_CLASSES}>
      {children}
    </Link>
  )
}
