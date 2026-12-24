/** The buttons of the app. They say what they do: "Confirmer l'alerte", not "OK". */

import type { ComponentProps, MouseEvent, ReactNode } from 'react'

import { joinClasses } from './joinClasses'

const VARIANT_CLASSES = {
  /** The most useful action of the page. One per block at most. */
  main: 'border border-transparent bg-ink px-4 text-canvas hover:bg-ink-secondary',
  /** Another action, next to the main one. */
  secondary: 'border border-line-strong bg-surface px-4 text-ink hover:bg-raised',
  /** A small help that must not attract the eye. */
  quiet: 'border border-transparent px-3 text-ink-secondary hover:bg-raised hover:text-ink',
}

interface ButtonProps extends ComponentProps<'button'> {
  variant?: keyof typeof VARIANT_CLASSES
  /** An icon of `lucide-react`, with `size={18} strokeWidth={1.5}`. */
  icon?: ReactNode
  /** The action is running: the button does nothing more until it ends. */
  isBusy?: boolean
  /** What the button says meanwhile, such as "Enregistrement…". */
  busyLabel?: string
}

/** A button. It accepts everything that `<button>` accepts. */
export function Button({
  variant = 'secondary',
  icon,
  isBusy = false,
  busyLabel,
  className,
  children,
  onClick,
  ...buttonProps
}: ButtonProps) {
  function handleClick(event: MouseEvent<HTMLButtonElement>): void {
    if (isBusy) event.preventDefault()
    else onClick?.(event)
  }

  return (
    <button
      type="button"
      {...buttonProps}
      onClick={handleClick}
      // Not `disabled`: a disabled button loses the focus, and a keyboard user is lost.
      aria-disabled={isBusy || undefined}
      className={joinClasses(
        'inline-flex min-h-10 items-center justify-center gap-2 rounded-control py-1.5',
        'font-medium transition-colors aria-disabled:cursor-progress aria-disabled:opacity-60',
        'disabled:cursor-not-allowed disabled:opacity-40',
        VARIANT_CLASSES[variant],
        className,
      )}
    >
      {icon}
      {isBusy && busyLabel ? busyLabel : children}
    </button>
  )
}
