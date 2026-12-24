/** A choice in a list that opens. The browser draws the list, so it works on a phone. */

import { ChevronDown } from 'lucide-react'
import { useId } from 'react'

import { Field, FIELD_BOX_CLASSES, helpIdOf } from './Field'

interface SelectProps<Value extends string | number> {
  label: string
  /** For "no filter", add a first option with the value `''`: "Toutes". */
  options: readonly { value: Value; label: string }[]
  value: Value
  onChange: (value: Value) => void
  help?: string
  className?: string
}

/** Draw the list with its label. */
export function Select<Value extends string | number>({
  label,
  options,
  value,
  onChange,
  help,
  className,
}: SelectProps<Value>) {
  const inputId = useId()

  // The browser only gives a text. We look for the option to return the real value.
  function handleChange(chosenText: string): void {
    const chosen = options.find((option) => String(option.value) === chosenText)
    if (chosen !== undefined) onChange(chosen.value)
  }

  return (
    <Field inputId={inputId} label={label} help={help} className={className}>
      <div className="relative">
        <select
          id={inputId}
          value={value}
          onChange={(event) => handleChange(event.target.value)}
          aria-describedby={help && helpIdOf(inputId)}
          className={`${FIELD_BOX_CLASSES} h-10 appearance-none truncate pr-9 pl-3`}
        >
          {options.map((option) => (
            // Windows draws the list with these colours, not with those of the page.
            <option key={option.value} value={option.value} className="bg-surface text-ink">
              {option.label}
            </option>
          ))}
        </select>
        <ChevronDown
          size={18}
          strokeWidth={1.5}
          aria-hidden
          className="pointer-events-none absolute top-1/2 right-2.5 -translate-y-1/2"
        />
      </div>
    </Field>
  )
}
