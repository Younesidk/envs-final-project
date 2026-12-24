/** A link that leaves the app, for example towards the original post. */

import { ArrowUpRight } from 'lucide-react'
import type { ReactNode } from 'react'

import { useLanguage } from '../language/LanguageProvider'
import { joinClasses } from './joinClasses'
import { TEXT_LINK_CLASSES } from './PageLink'

/** Accept web addresses only. A `javascript:` link could run code when clicked. */
export function isSafeLink(address: string): boolean {
  return /^https?:\/\//i.test(address)
}

/** Open the address in a new tab. An unsafe address gives a plain text, without a link. */
export function ExternalLink({ href, children }: { href: string; children: ReactNode }) {
  const { say } = useLanguage()
  if (!isSafeLink(href)) return children

  return (
    <a
      href={href}
      target="_blank"
      // The other site must not know which page the reader comes from.
      rel="noopener noreferrer"
      className={joinClasses(TEXT_LINK_CLASSES, 'inline-flex items-center gap-1')}
    >
      {children}
      <ArrowUpRight size={18} strokeWidth={1.5} aria-hidden />
      <span className="sr-only">{say('(nouvel onglet)', '(new tab)')}</span>
    </a>
  )
}
