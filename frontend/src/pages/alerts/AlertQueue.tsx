/** The alerts of one tab, in the order of their arrival. Each line opens its alert. */

import { ChevronRight } from 'lucide-react'
import { Link } from 'react-router'

import type { AlertStatus, AlertView } from '../../api/types'
import { ALERT_KIND_LABELS } from '../../language/labels'
import { useFormatting } from '../../language/useFormatting'
import { useLanguage } from '../../language/LanguageProvider'
import { joinClasses } from '../../ui/joinClasses'
import { writeAlertAddress } from './useAlertDesk'
import { queueLineIdOf } from './useFocusOnAlert'

interface AlertQueueProps {
  alerts: AlertView[]
  tab: AlertStatus
  shownAlertId: number
  onOpen: () => void
  className?: string
}

/** Draw the list. It stays on screen while the evidence beside it scrolls. */
export function AlertQueue({ alerts, tab, shownAlertId, onOpen, className }: AlertQueueProps) {
  const { say } = useLanguage()

  return (
    <ul
      aria-label={say('Alertes de cet onglet', 'Alerts in this tab')}
      className={joinClasses(
        '-mt-3 divide-y divide-line self-start lg:divide-y-0 lg:space-y-1',
        // It scrolls alone when it is longer than the screen. The padding leaves room for
        // the outline of the keyboard, which would be cut.
        'lg:sticky lg:top-6 lg:-mt-1 lg:-ml-4 lg:max-h-[calc(100dvh-3rem)]',
        'lg:overflow-y-auto lg:p-1',
        className,
      )}
    >
      {alerts.map((alert) => (
        <li key={alert.id}>
          <QueueLine
            alert={alert}
            address={`?${writeAlertAddress(tab, alert.id)}`}
            isShown={alert.id === shownAlertId}
            onOpen={onOpen}
          />
        </li>
      ))}
    </ul>
  )
}

interface QueueLineProps {
  alert: AlertView
  address: string
  isShown: boolean
  onOpen: () => void
}

function QueueLine({ alert, address, isShown, onOpen }: QueueLineProps) {
  const { say } = useLanguage()
  const { formatElapsedTime } = useFormatting()

  return (
    <Link
      id={queueLineIdOf(alert.id)}
      to={address}
      onClick={onOpen}
      aria-current={isShown}
      className={joinClasses(
        'flex scroll-mt-18 items-center gap-3 rounded-control py-3 transition-colors',
        'hover:bg-raised lg:px-3 lg:py-2.5',
        // On a phone the alert is not beside the list, so no line is the open one.
        isShown && 'lg:bg-raised',
      )}
    >
      <span className="min-w-0 flex-1">
        <span className="line-clamp-2 font-semibold wrap-anywhere">{alert.subject}</span>
        <span className="block text-caption text-ink-muted">
          {say(...ALERT_KIND_LABELS[alert.kind])} · {formatElapsedTime(alert.created_at)}
        </span>
      </span>
      <ChevronRight
        size={18}
        strokeWidth={1.5}
        aria-hidden
        className="shrink-0 text-ink-muted lg:hidden"
      />
    </Link>
  )
}
