/** Something that is on or off, and changes at once. */

import { type ReactNode, useId } from 'react'

import { joinClasses } from './joinClasses'

interface SwitchProps {
  label: string
  isOn: boolean
  onChange: (isOn: boolean) => void
  /** What the choice does now, beside the switch. */
  children?: ReactNode
}

/**
 * Draw the switch, with its label above like the other fields of a form.
 *
 * A click on the label also changes the value.
 */
export function Switch({ label, isOn, onChange, children }: SwitchProps) {
  const switchId = useId()
  const detailId = `${switchId}-detail`

  return (
    <div>
      <label htmlFor={switchId} className="mb-1 block text-caption text-ink-secondary">
        {label}
      </label>
      <div className="flex items-center gap-3">
        <button
          id={switchId}
          type="button"
          role="switch"
          aria-checked={isOn}
          aria-describedby={detailId}
          onClick={() => onChange(!isOn)}
          className="flex h-10 items-center rounded-control"
        >
          <SwitchTrack isOn={isOn} />
        </button>
        <div id={detailId} className="text-caption text-ink-muted">
          {children}
        </div>
      </div>
    </div>
  )
}

function SwitchTrack({ isOn }: { isOn: boolean }) {
  return (
    <span
      className={joinClasses(
        'flex h-6 w-10 shrink-0 items-center rounded-full border p-0.5 transition-colors',
        isOn ? 'border-ink bg-ink' : 'border-line-strong bg-surface',
      )}
    >
      <span
        className={joinClasses(
          'size-4.5 rounded-full transition-transform ease-out',
          isOn ? 'translate-x-4 bg-canvas' : 'bg-ink-muted',
        )}
      />
    </span>
  )
}
