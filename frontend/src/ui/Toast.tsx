/** A short message that confirms an action, then disappears: "Décision enregistrée". */

import { createContext, type ReactNode, useContext, useEffect, useState } from 'react'

import { joinClasses } from './joinClasses'

// Long enough to read one sentence twice.
const VISIBLE_MILLISECONDS = 6_000

type ShowToast = (message: string) => void

const ToastContext = createContext<ShowToast | null>(null)

/**
 * Hold the message above the page. A new message replaces the previous one.
 *
 * It covers the name of the app for a moment, in the top bar of a phone or at the top of
 * the side bar. No other place is always on screen and holds neither a button nor a text
 * to read.
 */
export function ToastProvider({ children }: { children: ReactNode }) {
  // An object, and not only the text: the same sentence sent twice starts a new wait.
  const [toast, setToast] = useState<{ message: string } | null>(null)

  useEffect(() => {
    if (toast === null) return
    const timer = setTimeout(() => setToast(null), VISIBLE_MILLISECONDS)
    return () => clearTimeout(timer)
  }, [toast])

  return (
    <ToastContext value={(message) => setToast({ message })}>
      {children}
      {/* Always in the page: a screen reader only announces what changes inside. */}
      <div
        role="status"
        className={joinClasses(
          'pointer-events-none fixed top-1.5 right-28 left-2 z-20 flex print:hidden',
          'lg:top-4 lg:right-auto lg:left-4 lg:w-58',
        )}
      >
        {toast && (
          <p
            className={joinClasses(
              'flex min-h-11 items-center rounded-control bg-ink px-3 py-0.5 text-caption',
              'font-medium text-canvas shadow-floating lg:min-h-16 lg:w-full',
            )}
          >
            {toast.message}
          </p>
        )}
      </div>
    </ToastContext>
  )
}

/** Return the function that shows a message. */
export function useToast(): ShowToast {
  const showToast = useContext(ToastContext)
  if (showToast === null) throw new Error('useToast needs a <ToastProvider> around it')
  return showToast
}
