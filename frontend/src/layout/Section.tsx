/** A part of a page: a title close to its content, and far from the part above. */

import { type ReactNode, useId } from 'react'

interface SectionProps {
  title: string
  /** One or two sentences under the title. */
  explanation?: ReactNode
  /** 3 for a section inside another one. */
  headingLevel?: 2 | 3
  children: ReactNode
}

/**
 * Draw the section. The page puts the space between two of them:
 * `<div className="space-y-16">`.
 */
export function Section({ title, explanation, headingLevel = 2, children }: SectionProps) {
  const headingId = useId()
  const Heading = `h${headingLevel}` as const

  return (
    <section aria-labelledby={headingId}>
      <div className="mb-4 space-y-1">
        <Heading id={headingId} className="text-section">
          {title}
        </Heading>
        {explanation && (
          <div className="max-w-prose text-pretty text-ink-secondary">{explanation}</div>
        )}
      </div>
      {children}
    </section>
  )
}
