/** A number chosen by sliding, when the exact value matters less than "more" or "less". */

import { useId } from 'react'

import { useFormatting } from '../language/useFormatting'

interface SliderProps {
  label: string
  value: number
  onChange: (value: number) => void
  minimum: number
  maximum: number
  step?: number
  className?: string
}

/** Draw the slider, with its value next to the label. */
export function Slider({
  label,
  value,
  onChange,
  minimum,
  maximum,
  step = 1,
  className,
}: SliderProps) {
  const inputId = useId()
  const { formatNumber } = useFormatting()

  return (
    <div className={className}>
      <div className="flex items-baseline justify-between gap-4">
        <label htmlFor={inputId} className="text-caption text-ink-secondary">
          {label}
        </label>
        <output htmlFor={inputId} className="font-medium tabular-nums">
          {formatNumber(value)}
        </output>
      </div>
      <input
        id={inputId}
        type="range"
        value={value}
        min={minimum}
        max={maximum}
        step={step}
        onChange={(event) => onChange(Number(event.target.value))}
        className="block h-10 w-full cursor-pointer accent-ink"
      />
    </div>
  )
}
