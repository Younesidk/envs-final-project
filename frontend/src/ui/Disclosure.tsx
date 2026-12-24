/** A part of the page that stays closed until the reader wants it: "Preuves : 12 publications". */

import { ChevronRight } from 'lucide-react'
import { type ReactNode, useId, useState } from 'react'

import { joinClasses } from './joinClasses'

interface DisclosureProps {
  /** What is inside, on the button that opens it. */
  summary: ReactNode
  isOpenAtStart?: boolean
  children: ReactNode
}

/** Draw the button. The content is only created when it opens, so a long list costs nothing. */
export function Disclosure({ summary, isOpenAtStart = false, children }: DisclosureProps) {
  const [isOpen, setIsOpen] = useState(isOpenAtStart)
  const contentId = useId()

  return (
    <div>
      <button
        type="button"
        aria-expanded={isOpen}
        aria-controls={contentId}
        onClick={() => setIsOpen(!isOpen)}
        className={joinClasses(
          '-ml-1 flex min-h-10 items-center gap-1.5 rounded-control pr-2 text-left',
          'font-medium transition-colors hover:bg-raised',
        )}
      >
        <ChevronRight
          size={18}
          strokeWidth={1.5}
          aria-hidden
          className={joinClasses(
            'shrink-0 transition-transform duration-200',
            isOpen && 'rotate-90',
          )}
        />
        {summary}
      </button>
      <div id={contentId}>{isOpen && children}</div>
    </div>
  )
}
