/** Tests of the page of alerts: the queue, the evidence and the verdict of the analyst. */

import { describe, expect, test } from 'bun:test'
import { screen, waitFor, within } from '@testing-library/react'

import type { AlertVerdict, AlertView } from '../src/api/types'
import {
  EMPTY_ANSWERS,
  FULL_ANSWERS,
  HOSTILE_EXCERPT,
  PENDING_ALERT,
  REJECTED_ALERT,
} from './fakeAnswers'
import { answerFrom, type AnswerRequest, answerUnreachable } from './fakeApi'
import { renderPage } from './renderPage'

const FIRST_ALERT: AlertView = { ...PENDING_ALERT, id: 10, subject: 'panne' }
const SECOND_ALERT: AlertView = { ...PENDING_ALERT, id: 11, subject: 'prix', evidence: [] }
const THIRD_ALERT: AlertView = { ...PENDING_ALERT, id: 12, subject: 'grève' }
// Longer than the time during which a second click is taken for a double click.
const AFTER_A_DOUBLE_CLICK_MILLISECONDS = 550

/** An API that remembers the verdicts, like the real one. */
function createAlertApi(startAlerts: AlertView[]): AnswerRequest {
  let alerts = startAlerts
  return (request) => {
    if (request.method !== 'PATCH') {
      return answerFrom({ ...FULL_ANSWERS, '/alerts': alerts })(request)
    }
    const alertId = Number(request.route.split('/').pop())
    const verdict = { ...(request.body as AlertVerdict), reviewed_at: new Date().toISOString() }
    alerts = alerts.map((alert) => (alert.id === alertId ? { ...alert, ...verdict } : alert))
    return Response.json(alerts.find((alert) => alert.id === alertId))
  }
}

function openQueueOfThree(route = '/alertes') {
  return renderPage(route, createAlertApi([FIRST_ALERT, SECOND_ALERT, THIRD_ALERT]))
}

/** Wait until the alert is open, and return its sheet. */
function findOpenAlert(subject: string): Promise<HTMLElement> {
  return screen.findByRole('article', { name: subject })
}

function getNote(): HTMLTextAreaElement {
  return screen.getByLabelText<HTMLTextAreaElement>("Note de l'analyste (facultative)")
}

describe('the queue', () => {
  test('alerts to check are in the first tab', async () => {
    renderPage('/alertes')
    const tabs = await screen.findAllByRole('tab')
    const titles = tabs.map((tab) => tab.textContent)
    expect(titles).toEqual(['À vérifier (1)', 'Confirmées (0)', 'Rejetées (1)'])
    expect(tabs[0].getAttribute('aria-selected')).toBe('true')
  })

  test('the first alert is open, with its message and its evidence', async () => {
    renderPage('/alertes')
    const sheet = await findOpenAlert('panne')
    expect(within(sheet).getByText(/^Terme en hausse · créée le/)).toBeTruthy()
    expect(within(sheet).getByText(/apparaît 4 fois plus que d'habitude/)).toBeTruthy()
    expect(within(sheet).getByText(HOSTILE_EXCERPT)).toBeTruthy()
    expect(within(sheet).getByRole('heading', { name: 'panne' }).querySelector('mark')).toBeTruthy()
  })

  test('the evidence can be folded, and its number stays', async () => {
    const { user } = renderPage('/alertes')
    const button = await screen.findByRole('button', { name: 'Preuves\u00a0: 1 publication' })
    await user.click(button)
    expect(screen.queryByText(HOSTILE_EXCERPT)).toBeNull()
    expect(button.textContent).toBe('Preuves\u00a0: 1 publication')
  })

  test('missing evidence is explained', async () => {
    openQueueOfThree('/alertes?alert=11')
    const sheet = await findOpenAlert('prix')
    expect(within(sheet).getByText('Preuves : 0 publication')).toBeTruthy()
    expect(within(sheet).getByText(/ont expiré ou ont été supprimées/)).toBeTruthy()
  })

  test('a line opens its alert, writes it in the address and gives it the focus', async () => {
    const { user, router } = openQueueOfThree()
    await user.click(await screen.findByRole('link', { name: /grève/ }))
    const sheet = await findOpenAlert('grève')
    expect(router.state.location.search).toBe('?alert=12')
    expect(document.activeElement).toBe(sheet)
  })

  test('the way back returns to the line of the alert', async () => {
    const { user, router } = openQueueOfThree('/alertes?alert=12')
    await user.click(await screen.findByRole('link', { name: 'Retour à la liste' }))
    await waitFor(() => expect(router.state.location.search).toBe(''))
    expect(document.activeElement).toBe(screen.getByRole('link', { name: /grève/ }))
  })

  test('an unknown alert or tab in the address is ignored', async () => {
    const { router } = openQueueOfThree('/alertes?status=perdue&alert=999')
    expect(await findOpenAlert('panne')).toBeTruthy()
    await waitFor(() => expect(router.state.location.search).toBe(''))
  })
})

describe('a judged alert', () => {
  test('shows the date of the decision and the note, without a form', async () => {
    const { user, router } = renderPage('/alertes')
    await user.click(await screen.findByRole('tab', { name: 'Rejetées (1)' }))
    expect(router.state.location.search).toBe('?status=rejected')
    expect(screen.getByText(/^Décision prise le .+\.$/)).toBeTruthy()
    expect(screen.getByText(REJECTED_ALERT.analyst_note ?? '')).toBeTruthy()
    expect(screen.queryByRole('button', { name: "Confirmer l'alerte" })).toBeNull()
  })

  test('opens under its own tab, even with an old address', async () => {
    renderPage(`/alertes?alert=${REJECTED_ALERT.id}`)
    const tab = await screen.findByRole('tab', { name: 'Rejetées (1)' })
    expect(tab.getAttribute('aria-selected')).toBe('true')
  })
})

describe('the verdict', () => {
  test.each([
    ["Confirmer l'alerte", 'confirmed', 'Décision enregistrée : alerte confirmée.'],
    ["Rejeter l'alerte", 'rejected', 'Décision enregistrée : alerte rejetée.'],
  ])('"%s" sends the verdict and its note', async (buttonLabel, status, message) => {
    const { user, requests } = openQueueOfThree()
    await findOpenAlert('panne')
    await user.type(getNote(), ' Vu dans la presse ')
    await user.click(screen.getByRole('button', { name: buttonLabel }))

    expect(await screen.findByText(message)).toBeTruthy()
    const sent = requests.find((request) => request.method === 'PATCH')
    expect(sent?.route).toBe('/alerts/10')
    expect(sent?.body).toEqual({ status, analyst_note: 'Vu dans la presse' })
  })

  test('an empty note is sent as "no note"', async () => {
    const { user, requests } = openQueueOfThree()
    await user.click(await screen.findByRole('button', { name: "Rejeter l'alerte" }))
    await screen.findByText(/Décision enregistrée/)
    const sent = requests.find((request) => request.method === 'PATCH')
    expect(sent?.body).toEqual({ status: 'rejected', analyst_note: null })
  })

  test('the next alert opens, with the focus and an empty note', async () => {
    const { user, router } = openQueueOfThree('/alertes?alert=11')
    await findOpenAlert('prix')
    await user.type(getNote(), 'Trop cher')
    await user.click(screen.getByRole('button', { name: "Confirmer l'alerte" }))

    const sheet = await findOpenAlert('grève')
    expect(document.activeElement).toBe(sheet)
    expect(getNote().value).toBe('')
    await waitFor(() => expect(router.state.location.search).toBe('?alert=12'))
    expect(screen.getByRole('tab', { name: 'À vérifier (2)' })).toBeTruthy()

    // The judged alert can still be read again under its new tab.
    await user.click(screen.getByRole('tab', { name: 'Confirmées (1)' }))
    await user.click(screen.getByRole('link', { name: /prix/ }))
    expect(await findOpenAlert('prix')).toBeTruthy()
  })

  test('after the last alert, the page says that there is no more work', async () => {
    const { user } = renderPage('/alertes?alert=10', createAlertApi([FIRST_ALERT]))
    await user.click(await screen.findByRole('button', { name: "Confirmer l'alerte" }))
    const message = await screen.findByText('Aucune alerte à vérifier pour le moment.')
    expect(document.activeElement?.contains(message)).toBe(true)
  })

  test('a double click never judges the next alert', async () => {
    const { user, requests } = openQueueOfThree()
    await user.click(await screen.findByRole('button', { name: "Confirmer l'alerte" }))
    await findOpenAlert('prix')
    await user.click(screen.getByRole('button', { name: "Confirmer l'alerte" }))
    expect(requests.filter((request) => request.method === 'PATCH')).toHaveLength(1)

    await Bun.sleep(AFTER_A_DOUBLE_CLICK_MILLISECONDS)
    await user.click(screen.getByRole('button', { name: "Confirmer l'alerte" }))
    expect(await findOpenAlert('grève')).toBeTruthy()
  })

  test('the buttons are busy while the verdict is being saved', async () => {
    let finishSaving = () => {}
    const saving = new Promise<void>((resolve) => (finishSaving = resolve))
    const answer = createAlertApi([FIRST_ALERT, SECOND_ALERT])
    const { user, requests } = renderPage('/alertes', async (request) => {
      if (request.method === 'PATCH') await saving
      return answer(request)
    })

    await user.click(await screen.findByRole('button', { name: "Confirmer l'alerte" }))
    const busyButton = await screen.findByRole('button', { name: 'Enregistrement…' })
    await Bun.sleep(AFTER_A_DOUBLE_CLICK_MILLISECONDS)
    await user.click(busyButton)
    await user.click(screen.getByRole('button', { name: "Rejeter l'alerte" }))
    expect(requests.filter((request) => request.method === 'PATCH')).toHaveLength(1)

    finishSaving()
    expect(await findOpenAlert('prix')).toBeTruthy()
  })

  test('a failure keeps the alert and its note, and says why', async () => {
    const { user } = renderPage('/alertes', (request) =>
      request.method === 'PATCH' ? answerUnreachable() : answerFrom(FULL_ANSWERS)(request),
    )
    await findOpenAlert('panne')
    await user.type(getNote(), 'À garder')
    await user.click(screen.getByRole('button', { name: "Confirmer l'alerte" }))

    const form = screen.getByRole('form', { name: "Décision de l'analyste" })
    expect(await within(form).findByText(/La décision n'est pas enregistrée/)).toBeTruthy()
    expect(within(form).getByText(/Impossible de joindre l'API/)).toBeTruthy()
    expect(getNote().value).toBe('À garder')
    expect(screen.queryByText(/Décision enregistrée/)).toBeNull()
  })

  test('an unfinished note stays with its own alert', async () => {
    const { user } = openQueueOfThree()
    await findOpenAlert('panne')
    await user.type(getNote(), 'Brouillon')
    await user.click(screen.getByRole('link', { name: /prix/ }))
    await findOpenAlert('prix')
    expect(getNote().value).toBe('')

    await user.click(screen.getByRole('link', { name: /panne/ }))
    await findOpenAlert('panne')
    expect(getNote().value).toBe('Brouillon')
  })
})

describe('the way back to step 1', () => {
  test('each suggestion says what to do, with which term and why', async () => {
    renderPage('/alertes')
    const title = "Retour à l'étape 1\u00a0: affiner la fiche de veille"
    const section = await screen.findByRole('region', { name: title })
    expect(within(section).getByText('Terme ignoré')).toBeTruthy()
    expect(within(section).getByText('« poisson »')).toBeTruthy()
    expect(within(section).getByText("Alerte rejetée par l'analyste.")).toBeTruthy()
  })
})

describe('other situations', () => {
  test('without alerts, each tab and the suggestions explain it', async () => {
    const { user } = renderPage('/alertes', EMPTY_ANSWERS)
    expect(await screen.findByText('Aucune alerte à vérifier pour le moment.')).toBeTruthy()
    expect(screen.getByText('Aucune suggestion pour le moment.')).toBeTruthy()
    await user.click(screen.getByRole('tab', { name: 'Confirmées (0)' }))
    expect(screen.getByText('Aucune alerte confirmée pour le moment.')).toBeTruthy()
    await user.click(screen.getByRole('tab', { name: 'Rejetées (0)' }))
    expect(screen.getByText('Aucune alerte rejetée pour le moment.')).toBeTruthy()
  })

  test('a stopped API is explained once', async () => {
    renderPage('/alertes', answerUnreachable)
    expect(await screen.findAllByRole('alert')).toHaveLength(1)
    expect(screen.getByText(/Impossible de joindre l'API/)).toBeTruthy()
  })

})

describe('in English', () => {
  test('the texts of the page are in English, without a notice about French', async () => {
    localStorage.setItem('veille.language', 'en')
    renderPage('/alertes')
    expect(await screen.findByRole('tab', { name: 'To review (1)' })).toBeTruthy()
    expect(screen.getByRole('button', { name: 'Evidence: 1 publication' })).toBeTruthy()
    expect(screen.getByRole('button', { name: 'Confirm alert' })).toBeTruthy()
    expect(screen.getByRole('button', { name: 'Reject alert' })).toBeTruthy()
    expect(screen.queryByText(/available in French only/)).toBeNull()
  })

  test.each([
    [
      "« panne » est employé par 20 auteurs ou articles différents au cours des 3 dernières " +
        "heures, contre 4,5 d'habitude (× 4,4).",
      '"panne" was used by 20 different authors or articles in the last 3 hours, up from the ' +
        'usual 4.5 (× 4.4).',
    ],
    [
      'ChatGPT : 12 publications négatives sur 20 analysées au cours des 3 dernières heures, ' +
        'soit 60 %.',
      'ChatGPT: 12 of the 20 publications analysed in the last 3 hours were negative (60%).',
    ],
  ])('the message "%s" is translated', async (frenchMessage, englishMessage) => {
    localStorage.setItem('veille.language', 'en')
    const alert: AlertView = { ...PENDING_ALERT, message: frenchMessage }
    renderPage('/alertes', { ...FULL_ANSWERS, '/alerts': [alert] })
    const sheet = await findOpenAlert('panne')
    expect(within(sheet).getByText(englishMessage).lang).toBe('en')
  })

  test('the reason of a suggestion is translated, but not the note it quotes', async () => {
    localStorage.setItem('veille.language', 'en')
    const reason =
      "Alerte rejetée par un analyste : ce terme ne déclenche plus d'alerte. " +
      'Motif : Une plaisanterie'
    renderPage('/alertes', {
      ...FULL_ANSWERS,
      '/refinements': [{ action: 'ignore_term', term: 'poisson', reason }],
    })
    const translatedReason = await screen.findByText(
      'Rejected by an analyst: this term no longer raises alerts. Reason: Une plaisanterie',
    )
    expect(translatedReason.lang).toBe('en')
  })

  test('an unknown message or reason stays in French', async () => {
    localStorage.setItem('veille.language', 'en')
    renderPage('/alertes')
    const sheet = await findOpenAlert('panne')
    const message = within(sheet).getByText(/apparaît 4 fois plus que d'habitude/)
    expect(message.lang).toBe('fr')
    expect(screen.getByText("Alerte rejetée par l'analyste.").lang).toBe('fr')
  })

  test('the note of the analyst stays exactly as it was typed', async () => {
    localStorage.setItem('veille.language', 'en')
    renderPage(`/alertes?alert=${REJECTED_ALERT.id}`)
    expect(await screen.findByText('Une plaisanterie')).toBeTruthy()
  })
})
