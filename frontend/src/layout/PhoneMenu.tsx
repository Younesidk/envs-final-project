/** Below 1024 px: a bar at the top of the page, with a button that opens the menu. */

import { Menu, X } from 'lucide-react'
import { useEffect, useRef, useState } from 'react'

import { useLanguage } from '../language/LanguageProvider'
import { joinClasses } from '../ui/joinClasses'
import { APP_NAME, SideMenu } from './SideMenu'

// The same width as `lg:` in the classes: from there, the menu is at the side.
const WIDE_SCREEN = '(min-width: 1024px)'

/**
 * Draw the bar, and the panel when it is open.
 *
 * The panel is a `<dialog>`. The browser then keeps the focus inside, closes it with
 * Escape, and gives the focus back to the button.
 */
export function PhoneMenu() {
  const { say } = useLanguage()
  const dialogRef = useRef<HTMLDialogElement>(null)
  const [isOpen, setIsOpen] = useState(false)

  const openMenu = () => {
    setIsOpen(true)
    dialogRef.current?.showModal()
  }
  const closeMenu = () => dialogRef.current?.close()

  // A tablet that is turned becomes wide. The panel would be hidden, but still open, and
  // it would block the page.
  useEffect(() => {
    const wideScreen = window.matchMedia(WIDE_SCREEN)
    wideScreen.addEventListener('change', closeMenu)
    return () => wideScreen.removeEventListener('change', closeMenu)
  }, [])

  return (
    <div
      className={joinClasses(
        'sticky top-0 z-10 flex h-14 items-center justify-between border-b border-line',
        'bg-surface pr-2 pl-4 md:pl-6 lg:hidden print:hidden',
      )}
    >
      <p className="font-semibold">{say(...APP_NAME)}</p>
      <MenuButton isOpen={isOpen} onClick={openMenu} />
      <dialog
        ref={dialogRef}
        aria-label={say('Menu', 'Menu')}
        onClose={() => setIsOpen(false)}
        // The veil belongs to the dialog: a click outside the panel lands on it.
        onClick={(event) => event.target === event.currentTarget && closeMenu()}
        className={joinClasses(
          'm-0 h-dvh max-h-none w-76 max-w-[calc(100vw-3rem)] overflow-y-auto',
          'overscroll-contain bg-surface text-ink shadow-floating backdrop:bg-veil',
        )}
      >
        {isOpen && (
          <>
            <CloseButton onClick={closeMenu} />
            <SideMenu onNavigate={closeMenu} />
          </>
        )}
      </dialog>
    </div>
  )
}

function MenuButton({ isOpen, onClick }: { isOpen: boolean; onClick: () => void }) {
  const { say } = useLanguage()
  return (
    <button
      type="button"
      aria-haspopup="dialog"
      aria-expanded={isOpen}
      onClick={onClick}
      className={joinClasses(
        'flex h-11 items-center gap-2 rounded-control px-3 font-medium transition-colors',
        'hover:bg-raised',
      )}
    >
      <Menu size={18} strokeWidth={1.5} aria-hidden />
      {say('Menu', 'Menu')}
    </button>
  )
}

function CloseButton({ onClick }: { onClick: () => void }) {
  const { say } = useLanguage()
  return (
    <button
      type="button"
      onClick={onClick}
      aria-label={say('Fermer le menu', 'Close menu')}
      className={joinClasses(
        'absolute top-4 right-3 flex size-11 items-center justify-center rounded-control',
        'transition-colors hover:bg-raised',
      )}
    >
      <X size={18} strokeWidth={1.5} aria-hidden />
    </button>
  )
}
