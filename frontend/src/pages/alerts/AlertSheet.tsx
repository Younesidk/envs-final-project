/** The open alert: what was noticed, the publications that prove it, and the decision. */

import { ChevronLeft } from 'lucide-react'
import { type ReactNode, useId } from 'react'
import { Link } from 'react-router'

import type { AlertView, ItemView } from '../../api/types'
import { useBackendText } from '../../language/backendText/useBackendText'
import { ALERT_KIND_LABELS } from '../../language/labels'
import { useFormatting } from '../../language/useFormatting'
import { useLanguage } from '../../language/LanguageProvider'
import { Disclosure } from '../../ui/Disclosure'
import { Highlight } from '../../ui/Highlight'
import { joinClasses } from '../../ui/joinClasses'
import { PublicationRow } from '../../ui/PublicationRow'
import { writeAlertAddress } from './useAlertDesk'
import { OPEN_ALERT_ELEMENT_ID } from './useFocusOnAlert'

interface AlertSheetProps {
  alert: AlertView
  /** Phone only: the user goes back to the list. */
  onReturnToQueue: () => void
  className?: string
  /** The form of the verdict, while the alert waits for one. */
  children: ReactNode
}

/**
 * Draw the alert like a sheet lying on the desk.
 *
 * A phone has no room for the border: the page itself is the sheet.
 */
export function AlertSheet({ alert, onReturnToQueue, className, children }: AlertSheetProps) {
  const headingId = useId()

  return (
    <article
      id={OPEN_ALERT_ELEMENT_ID}
      tabIndex={-1}
      aria-labelledby={headingId}
      className={joinClasses(
        'min-w-0 scroll-mt-18 outline-none lg:scroll-mt-6 lg:rounded-surface lg:border',
        'lg:bg-surface lg:px-6 lg:pt-6 xl:px-8 xl:pt-7',
        className,
      )}
    >
      <ReturnLink alert={alert} onClick={onReturnToQueue} />
      <AlertStatement alert={alert} headingId={headingId} />
      {alert.status !== 'pending' && <SavedVerdict alert={alert} />}
      <Evidence items={alert.evidence} />
      {children}
    </article>
  )
}

function ReturnLink({ alert, onClick }: { alert: AlertView; onClick: () => void }) {
  const { say } = useLanguage()
  return (
    <Link
      to={{ search: writeAlertAddress(alert.status).toString() }}
      onClick={onClick}
      className="mb-4 -ml-1.5 inline-flex min-h-10 items-center gap-1 font-medium lg:hidden"
    >
      <ChevronLeft size={18} strokeWidth={1.5} aria-hidden />
      {say('Retour à la liste', 'Back to list')}
    </Link>
  )
}

/** What the app has noticed, in a sentence written by the backend. */
function AlertStatement({ alert, headingId }: { alert: AlertView; headingId: string }) {
  const { say } = useLanguage()
  const { formatDateTime } = useFormatting()
  const readBackendText = useBackendText()
  const createdAt = formatDateTime(alert.created_at)
  const message = readBackendText(alert.message)

  return (
    <header className="space-y-3">
      <h2 id={headingId} className="text-title wrap-anywhere">
        <Highlight>{alert.subject}</Highlight>
      </h2>
      <p className="text-caption text-ink-muted">
        {say(...ALERT_KIND_LABELS[alert.kind])} ·{' '}
        {say(`créée le ${createdAt}`, `created on ${createdAt}`)}
      </p>
      <p lang={message.language} className="max-w-[38rem] text-lead text-pretty wrap-anywhere">
        {message.text}
      </p>
    </header>
  )
}

/** The decision of the analyst, and the reason they gave. */
function SavedVerdict({ alert }: { alert: AlertView }) {
  const { say } = useLanguage()
  const { formatDateTime } = useFormatting()
  const reviewedAt = alert.reviewed_at && formatDateTime(alert.reviewed_at)

  return (
    <div className="mt-6 space-y-1 border-t border-line pt-5">
      {reviewedAt && (
        <p className="font-semibold">
          {say(`Décision prise le ${reviewedAt}.`, `Decision made on ${reviewedAt}.`)}
        </p>
      )}
      {alert.analyst_note && (
        <p className="max-w-prose whitespace-pre-line wrap-anywhere">
          <span className="text-ink-secondary">{say('Note :', 'Note:')}</span>{' '}
          {alert.analyst_note}
        </p>
      )}
    </div>
  )
}

/** The publications that justify the alert, open from the start: they must be read first. */
function Evidence({ items }: { items: ItemView[] }) {
  const { say } = useLanguage()
  const { formatCount } = useFormatting()
  const count = formatCount(items.length, 'publication', 'publications')
  const title = say(`Preuves : ${count}`, `Evidence: ${count}`)

  if (items.length === 0) {
    return (
      <div className="mt-6 border-t border-line pt-5 pb-6">
        <p className="font-medium">{title}</p>
        <p className="max-w-prose text-ink-secondary">
          {say(
            'Les publications ont expiré ou ont été supprimées par leurs auteurs.',
            'These publications have expired or been deleted by their authors.',
          )}
        </p>
      </div>
    )
  }
  return (
    <div className="mt-6 border-t border-line pt-3 pb-3">
      <Disclosure summary={title} isOpenAtStart>
        <ul className="divide-y divide-line">
          {items.map((item) => (
            <li key={item.id}>
              <PublicationRow item={item} />
            </li>
          ))}
        </ul>
      </Disclosure>
    </div>
  )
}
