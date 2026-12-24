/** One line of text, for example a search. */

import { type ReactNode, useId } from 'react'

import { Field, FIELD_BOX_CLASSES, helpIdOf } from './Field'
import { joinClasses } from './joinClasses'

interface TextFieldProps {
  label: string
  value: string
  onChange: (value: string) => void
  /** `search` adds the small cross that empties the field. */
  type?: 'text' | 'search'
  /** An example of what to type. Never the only explanation: it disappears. */
  placeholder?: string
  maximumLength?: number
  icon?: ReactNode
  help?: string
  className?: string
}

/** Draw the field with its label. */
export function TextField({
  label,
  value,
  onChange,
  type = 'text',
  placeholder,
  maximumLength,
  icon,
  help,
  className,
}: TextFieldProps) {
  const inputId = useId()

  return (
    <Field inputId={inputId} label={label} help={help} className={className}>
      <div className="relative">
        {icon && (
          <span
            className={joinClasses(
              'pointer-events-none absolute top-1/2 left-3 -translate-y-1/2',
              'text-ink-muted',
            )}
          >
            {icon}
          </span>
        )}
        <input
          id={inputId}
          type={type}
          value={value}
          onChange={(event) => onChange(event.target.value)}
          placeholder={placeholder}
          maxLength={maximumLength}
          aria-describedby={help && helpIdOf(inputId)}
          className={joinClasses(FIELD_BOX_CLASSES, 'h-10 pr-3', icon ? 'pl-10' : 'pl-3')}
        />
      </div>
    </Field>
  )
}
