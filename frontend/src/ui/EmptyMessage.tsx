/** Shown instead of the data when there is none: why, and what to do about it. */

import type { ReactNode } from 'react'

import { useLanguage } from '../language/LanguageProvider'

interface EmptyMessageProps {
  /** Why it is empty: "Aucune alerte confirmée pour le moment." */
  title: string
  /** What to do about it. */
  children?: ReactNode
}

/** Say that there is nothing to show. Never put an example that looks like real data. */
export function EmptyMessage({ title, children }: EmptyMessageProps) {
  return (
    <div className="max-w-prose space-y-1 py-2">
      <p className="font-medium">{title}</p>
      {children && <div className="text-ink-secondary">{children}</div>}
    </div>
  )
}

/** Say that the chosen period has no data. */
export function EmptyPeriodMessage() {
  const { say } = useLanguage()
  return (
    <EmptyMessage title={say('Aucune donnée pour cette période.', 'No data in this period')}>
      {say(
        'Choisissez une période plus longue en haut de la page, ou vérifiez que la ' +
          'collecte est démarrée.',
        'Choose a longer period at the top of the page, or check that collection is running.',
      )}
    </EmptyMessage>
  )
}
