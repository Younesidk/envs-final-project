/**
 * What is open on the desk of the analyst: one tab, and one alert of this tab.
 *
 * Both are written in the address, "/alertes?status=confirmed&alert=12". So an alert can
 * be shared, and the "back" button of a phone closes it.
 */

import { useEffect, useState } from 'react'
import { useSearchParams } from 'react-router'

import type { AlertStatus, AlertView } from '../../api/types'

/** The order of the tabs. "À vérifier" is first: it is the work to do. */
export const TAB_ORDER: readonly AlertStatus[] = ['pending', 'confirmed', 'rejected']

/** The alert that takes the place of another one when the verdict is saved. */
interface Succession {
  judgedAlertId: number
  nextAlertId: number | null
}

export interface AlertDeskState {
  tab: AlertStatus
  /** The alerts of the tab, newest first. */
  queue: AlertView[]
  /** The alert to show: the chosen one, or the first of the queue. */
  shownAlert: AlertView | null
  /** The address names an alert. A phone then shows this alert, and otherwise the queue. */
  isAlertChosen: boolean
  openTab: (tab: AlertStatus) => void
  /** Call it before a verdict is sent: the next alert will take the place of this one. */
  prepareNextAlert: (judgedAlertId: number) => void
}

/** Read the address, and find the tab and the alert in the list of the API. */
export function useAlertDesk(alerts: AlertView[]): AlertDeskState {
  const [address, setAddress] = useSearchParams()
  const [succession, setSuccession] = useState<Succession | null>(null)

  const addressAlertId = readAlertId(address)
  const chosenAlert = findChosenAlert(alerts, addressAlertId, succession)
  // The status of the alert itself wins: a shared alert may have been judged since then.
  const tab = chosenAlert?.status ?? readTab(address)
  const queue = alerts.filter((alert) => alert.status === tab)

  // The address must name what is on screen: the alert that followed a verdict, or
  // nothing when its number is unknown.
  const chosenAlertId = chosenAlert?.id ?? null
  const isAddressOutdated = addressAlertId !== chosenAlertId || readTab(address) !== tab
  useEffect(() => {
    if (isAddressOutdated) setAddress(writeAlertAddress(tab, chosenAlertId), { replace: true })
  }, [isAddressOutdated, tab, chosenAlertId])

  // Forgotten as soon as the address has followed. Otherwise the judged alert could not
  // be opened again under its new tab.
  useEffect(() => {
    setSuccession((current) => (current?.judgedAlertId === addressAlertId ? current : null))
  }, [addressAlertId])

  function prepareNextAlert(judgedAlertId: number): void {
    const position = queue.findIndex((alert) => alert.id === judgedAlertId)
    // After the last one, go back to the one just before.
    const nextAlert = queue[position + 1] ?? queue[position - 1]
    setSuccession({ judgedAlertId, nextAlertId: nextAlert?.id ?? null })
  }

  return {
    tab,
    queue,
    shownAlert: chosenAlert ?? queue[0] ?? null,
    isAlertChosen: chosenAlert !== null,
    // The arrow keys go through the tabs: these are not steps to go back to.
    openTab: (newTab) => setAddress(writeAlertAddress(newTab), { replace: true }),
    prepareNextAlert,
  }
}

/** Write the address of a tab, or of one alert in this tab. */
export function writeAlertAddress(
  tab: AlertStatus,
  alertId: number | null = null,
): URLSearchParams {
  const address = new URLSearchParams()
  if (tab !== 'pending') address.set('status', tab)
  if (alertId !== null) address.set('alert', String(alertId))
  return address
}

/**
 * Return the alert named by the address, or `null`.
 *
 * Just after a verdict, the address still names the judged alert for a moment. The next
 * one is already returned here, so the desk never shows the wrong tab in between.
 */
function findChosenAlert(
  alerts: AlertView[],
  addressAlertId: number | null,
  succession: Succession | null,
): AlertView | null {
  const findAlert = (id: number | null) => alerts.find((alert) => alert.id === id) ?? null

  const namedAlert = findAlert(addressAlertId)
  const wasJustJudged =
    namedAlert !== null &&
    namedAlert.id === succession?.judgedAlertId &&
    namedAlert.status !== 'pending'
  return wasJustJudged ? findAlert(succession.nextAlertId) : namedAlert
}

function readAlertId(address: URLSearchParams): number | null {
  const text = address.get('alert')
  return text === null ? null : Number(text)
}

function readTab(address: URLSearchParams): AlertStatus {
  return TAB_ORDER.find((status) => status === address.get('status')) ?? 'pending'
}
