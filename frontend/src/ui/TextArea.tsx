/** Several lines of text, for example the note of the analyst. */

import { useId } from 'react'

import { Field, FIELD_BOX_CLASSES, helpIdOf } from './Field'

interface TextAreaProps {
  label: string
  value: string
  onChange: (value: string) => void
  placeholder?: string
  rows?: number
  maximumLength?: number
  help?: string
  className?: string
}

/** Draw the field with its label. */
export function TextArea({
  label,
  value,
  onChange,
  placeholder,
  rows = 3,
  maximumLength,
  help,
  className,
}: TextAreaProps) {
  const inputId = useId()

  return (
    <Field inputId={inputId} label={label} help={help} className={className}>
      <textarea
        id={inputId}
        value={value}
        onChange={(event) => onChange(event.target.value)}
        placeholder={placeholder}
        rows={rows}
        maxLength={maximumLength}
        aria-describedby={help && helpIdOf(inputId)}
        className={`${FIELD_BOX_CLASSES} block resize-y px-3 py-2`}
      />
    </Field>
  )
}
