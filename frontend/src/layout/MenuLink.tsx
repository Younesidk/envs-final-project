/** One line of the menu. The line of the current page is on a grey background. */

import type { ReactNode } from 'react'
import { NavLink } from 'react-router'

import { useLanguage } from '../language/LanguageProvider'
import { joinClasses } from '../ui/joinClasses'
import type { MenuPage } from './menu'

interface MenuLinkProps {
  page: MenuPage
  onNavigate?: () => void
  /** Something to write after the name, such as a number. */
  children?: ReactNode
}

/** Draw the link. `NavLink` also tells screen readers which page is the current one. */
export function MenuLink({ page, onNavigate, children }: MenuLinkProps) {
  const { say } = useLanguage()
  return (
    <NavLink
      to={page.path}
      end
      onClick={onNavigate}
      className={({ isActive }) =>
        joinClasses(
          'flex min-h-10 items-center justify-between gap-2 rounded-control px-2 py-1.5',
          'lg:min-h-9 lg:short:min-h-8 lg:short:py-1',
          'transition-colors hover:bg-raised hover:text-ink',
          isActive ? 'bg-raised font-semibold text-ink' : 'font-medium text-ink-secondary',
        )
      }
    >
      {say(...page.name)}
      {children}
    </NavLink>
  )
}
