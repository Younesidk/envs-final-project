/** A choice between two to four short options, all visible: the language, the theme. */

import { useId } from 'react'

import { joinClasses } from './joinClasses'

interface SegmentedControlProps<Value extends string | number> {
  label: string
  options: readonly { value: Value; label: string }[]
  value: Value
  onChange: (value: Value) => void
  /** Hide the label when the options explain themselves. Screen readers still say it. */
  isLabelHidden?: boolean
  className?: string
}

/**
 * Draw the options side by side.
 *
 * Each one is a real radio button, hidden under its text. So the browser itself handles
 * the arrow keys, and screen readers announce "2 of 3".
 */
export function SegmentedControl<Value extends string | number>({
  label,
  options,
  value,
  onChange,
  isLabelHidden = false,
  className,
}: SegmentedControlProps<Value>) {
  const groupName = useId()

  return (
    <fieldset className={className}>
      <legend className={isLabelHidden ? 'sr-only' : 'mb-1 text-caption text-ink-secondary'}>
        {label}
      </legend>
      <div className="flex gap-1">
        {options.map((option) => (
          <Segment
            key={option.value}
            label={option.label}
            groupName={groupName}
            isSelected={option.value === value}
            onSelect={() => onChange(option.value)}
          />
        ))}
      </div>
    </fieldset>
  )
}

interface SegmentProps {
  label: string
  groupName: string
  isSelected: boolean
  onSelect: () => void
}

function Segment({ label, groupName, isSelected, onSelect }: SegmentProps) {
  return (
    <label
      className={joinClasses(
        'relative flex min-h-10 flex-1 cursor-pointer items-center justify-center lg:min-h-8',
        'rounded-control border px-3 text-caption font-medium whitespace-nowrap',
        'transition-colors has-focus-visible:outline-2 has-focus-visible:outline-offset-2',
        'has-focus-visible:outline-ink',
        isSelected
          ? 'border-line-strong bg-raised text-ink'
          : 'border-transparent text-ink-secondary hover:bg-raised hover:text-ink',
      )}
    >
      <input
        type="radio"
        name={groupName}
        checked={isSelected}
        onChange={onSelect}
        className="absolute inset-0 cursor-pointer opacity-0"
      />
      {label}
    </label>
  )
}
