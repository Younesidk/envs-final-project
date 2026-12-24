/**
 * What stays on screen on every page: the menu, and the place of the page.
 *
 * `routes.tsx` puts the chosen page inside, where `<Outlet />` is.
 */

import { type MouseEvent, useEffect, useRef } from 'react'
import { Outlet, useLocation } from 'react-router'

import { useLanguage } from '../language/LanguageProvider'
import { joinClasses } from '../ui/joinClasses'
import { PhoneMenu } from './PhoneMenu'
import { SideMenu } from './SideMenu'

/** Draw the menu and the current page. On paper, only the page remains. */
export function AppShell() {
  useStartOfNewPage()

  return (
    <div className="lg:grid lg:grid-cols-[264px_minmax(0,1fr)] print:block">
      <SkipLink />
      <aside
        className={joinClasses(
          'sticky top-0 hidden h-dvh overflow-y-auto border-r border-line bg-surface',
          'lg:block print:hidden',
        )}
      >
        <SideMenu />
      </aside>
      <PhoneMenu />
      <main className="max-w-[80rem] px-4 pt-8 pb-16 md:px-6 lg:px-10 lg:pt-10 print:p-0">
        <Outlet />
      </main>
    </div>
  )
}

/** The first thing the Tab key reaches: it jumps over the menu. */
function SkipLink() {
  const { say } = useLanguage()

  // Not a link to `#main`: the router would see it as a change of address.
  function goToContent(event: MouseEvent): void {
    event.preventDefault()
    focusPageHeading()
  }

  return (
    <a
      href="#contenu"
      onClick={goToContent}
      className={joinClasses(
        'fixed top-2 left-2 z-30 -translate-y-16 rounded-control bg-ink px-4 py-2',
        'font-medium text-canvas focus:translate-y-0 print:hidden',
      )}
    >
      {say('Aller au contenu', 'Skip to content')}
    </a>
  )
}

/**
 * Behave like a real change of page: start at the top, with the focus on the title.
 *
 * The router only replaces a part of the screen. Without this, a screen reader would say
 * nothing, and the keyboard would still be in the menu.
 */
function useStartOfNewPage(): void {
  const { pathname } = useLocation()
  const previousPath = useRef(pathname)

  useEffect(() => {
    // The first page is a normal page load: the browser already does all this.
    if (previousPath.current === pathname) return
    previousPath.current = pathname
    window.scrollTo(0, 0)
    focusPageHeading()
  }, [pathname])
}

function focusPageHeading(): void {
  document.querySelector<HTMLElement>('main h1')?.focus()
}
