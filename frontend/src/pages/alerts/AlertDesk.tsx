/**
 * The desk of the analyst: the alerts of one tab on the left, the open one on the right.
 *
 * On a phone there is room for one of the two: the list, then the alert with a way back.
 */

import { useRef, useState } from 'react'

import type { AlertStatus, AlertView } from '../../api/types'
import { type BilingualText, useLanguage } from '../../language/LanguageProvider'
import { EmptyMessage } from '../../ui/EmptyMessage'
import { joinClasses } from '../../ui/joinClasses'
import { Tabs } from '../../ui/Tabs'
import { AlertQueue } from './AlertQueue'
import { AlertSheet } from './AlertSheet'
import { type AlertDeskState, TAB_ORDER, useAlertDesk } from './useAlertDesk'
import { OPEN_ALERT_ELEMENT_ID, queueLineIdOf, useFocusOnAlert } from './useFocusOnAlert'
import { VerdictForm } from './VerdictForm'

const TAB_TITLES: Record<AlertStatus, BilingualText> = {
  pending: ['À vérifier', 'To review'],
  confirmed: ['Confirmées', 'Confirmed'],
  rejected: ['Rejetées', 'Rejected'],
}

const EMPTY_TAB_MESSAGES: Record<AlertStatus, BilingualText> = {
  pending: ['Aucune alerte à vérifier pour le moment.', 'No alerts to review'],
  confirmed: ['Aucune alerte confirmée pour le moment.', 'No confirmed alerts yet'],
  rejected: ['Aucune alerte rejetée pour le moment.', 'No rejected alerts yet'],
}

/** The notes that are not sent yet, by number of alert. */
type Notes = Record<number, string>

/** The two columns, also used by the skeleton. */
export const DESK_COLUMNS =
  'grid gap-x-8 lg:grid-cols-[14rem_minmax(0,1fr)] xl:grid-cols-[15rem_minmax(0,1fr)]'

/** Draw the tabs, and what the chosen one contains. */
export function AlertDesk({ alerts }: { alerts: AlertView[] }) {
  const { say } = useLanguage()
  const desk = useAlertDesk(alerts)
  // One note per alert. The analyst can read another alert and come back to an unfinished
  // note, and a note never follows them to the wrong alert.
  const [notes, setNotes] = useState<Notes>({})
  const focusNext = useFocusOnAlert(`${desk.shownAlert?.id} ${desk.isAlertChosen}`)

  function openTab(tab: AlertStatus): void {
    focusNext(null) // The focus stays on the tabs, for the arrow keys.
    desk.openTab(tab)
  }

  return (
    <Tabs
      label={say('Alertes par décision', 'Alerts by decision')}
      tabs={TAB_ORDER.map((status) => ({
        id: status,
        label: say(...TAB_TITLES[status]),
        count: alerts.filter((alert) => alert.status === status).length,
      }))}
      selectedId={desk.tab}
      onSelect={openTab}
    >
      {desk.shownAlert ? (
        <QueueAndSheet
          desk={desk}
          shownAlert={desk.shownAlert}
          notes={notes}
          onNotesChange={setNotes}
          focusNext={focusNext}
        />
      ) : (
        <div id={OPEN_ALERT_ELEMENT_ID} tabIndex={-1} className="scroll-mt-18 outline-none">
          <EmptyMessage title={say(...EMPTY_TAB_MESSAGES[desk.tab])} />
        </div>
      )}
    </Tabs>
  )
}

interface QueueAndSheetProps {
  desk: AlertDeskState
  shownAlert: AlertView
  notes: Notes
  onNotesChange: (notes: Notes) => void
  focusNext: (elementId: string | null) => void
}

function QueueAndSheet({
  desk,
  shownAlert,
  notes,
  onNotesChange,
  focusNext,
}: QueueAndSheetProps) {
  const lastVerdictTime = useRef(0)

  function prepareNextAlert(): void {
    desk.prepareNextAlert(shownAlert.id)
    focusNext(OPEN_ALERT_ELEMENT_ID)
  }

  return (
    <div className={DESK_COLUMNS}>
      <AlertQueue
        alerts={desk.queue}
        tab={desk.tab}
        shownAlertId={shownAlert.id}
        onOpen={() => focusNext(OPEN_ALERT_ELEMENT_ID)}
        className={joinClasses(desk.isAlertChosen && 'max-lg:hidden')}
      />
      <AlertSheet
        // A new sheet for each alert: its evidence is unfolded again.
        key={shownAlert.id}
        alert={shownAlert}
        onReturnToQueue={() => focusNext(queueLineIdOf(shownAlert.id))}
        className={joinClasses(!desk.isAlertChosen && 'max-lg:hidden')}
      >
        {shownAlert.status === 'pending' && (
          <VerdictForm
            alertId={shownAlert.id}
            note={notes[shownAlert.id] ?? ''}
            onNoteChange={(note) => onNotesChange({ ...notes, [shownAlert.id]: note })}
            lastVerdictTime={lastVerdictTime}
            onSend={prepareNextAlert}
            onFailure={() => focusNext(null)}
          />
        )}
      </AlertSheet>
    </div>
  )
}
