/** What all the form fields share: a visible label above, and a line of help below. */

import type { ReactNode } from 'react'

/** The look of the box in which the user types or chooses. */
export const FIELD_BOX_CLASSES =
  'w-full rounded-control border border-line-strong bg-surface text-ink ' +
  'transition-colors placeholder:text-ink-muted hover:border-ink-secondary'

interface FieldProps {
  /** The `id` of the input: a click on the label then gives it the focus. */
  inputId: string
  label: string
  help?: string
  className?: string
  children: ReactNode
}

/** Return the `id` of the line of help, for the `aria-describedby` of the input. */
export function helpIdOf(inputId: string): string {
  return `${inputId}-help`
}

/** Put the label and the help around an input. */
export function Field({ inputId, label, help, className, children }: FieldProps) {
  return (
    <div className={className}>
      <label htmlFor={inputId} className="mb-1 block text-caption text-ink-secondary">
        {label}
      </label>
      {children}
      {help && (
        <p id={helpIdOf(inputId)} className="mt-1 text-caption text-ink-muted">
          {help}
        </p>
      )}
    </div>
  )
}
