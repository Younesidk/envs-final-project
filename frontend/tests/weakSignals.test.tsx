/** Tests of the page of the weak signals: the bars, the table, the link to the alerts. */

import { describe, expect, test } from 'bun:test'
import { screen, waitFor, within } from '@testing-library/react'

import type { TermTrendView } from '../src/api/types'
import { EMPTY_ANSWERS, type FakeAnswers, FULL_ANSWERS } from './fakeAnswers'
import { answerUnreachable } from './fakeApi'
import { renderPage } from './renderPage'

const [TREND] = FULL_ANSWERS['/trends']
const CHART_NAME = 'Termes les plus en hausse'

function answersWithTrends(trends: TermTrendView[]): FakeAnswers {
  return { ...FULL_ANSWERS, '/trends': trends }
}

/** Return the widths of the parts of the bar of a term, in percent. */
function readBar(term: string): (string | null)[] {
  const row = screen.getByRole('rowheader', { name: term }).closest('[role=row]')
  const parts = row?.querySelectorAll<HTMLElement>('[aria-hidden] > span') ?? []
  return [...parts].map((part) => part.style.width)
}

describe('weak signals', () => {
  test('a rising term shows its two numbers and its rise', async () => {
    renderPage('/signaux-faibles')
    const chart = await screen.findByRole('table', { name: CHART_NAME })
    const cells = within(chart).getAllByRole('cell')
    expect(cells.map((cell) => cell.textContent)).toEqual(['20', '4,5', '× 4,4'])
    expect(screen.getByText('panne').tagName).toBe('MARK')
    expect(screen.getByText(/^Calcul du .* à .*\. Un auteur compte une seule fois/)).toBeTruthy()
  })

  test('the page says that a human must check the terms', async () => {
    renderPage('/signaux-faibles')
    expect(await screen.findByText('candidats à vérifier par un humain')).toBeTruthy()
    expect(screen.getByText(/une plaisanterie, d'une publicité ou du hasard/)).toBeTruthy()
  })

  test('the bar is cut at the usual level', async () => {
    renderPage('/signaux-faibles')
    await screen.findByRole('table', { name: CHART_NAME })
    expect(readBar('panne')).toEqual(['22.5%', '77.5%'])
    expect(screen.queryByText('En dessous du niveau habituel')).toBeNull()
  })

  test('a term used less than usual shows what is missing', async () => {
    const answers = answersWithTrends([{ ...TREND, recent_count: 3, usual_count: 4 }])
    renderPage('/signaux-faibles', answers)
    expect(await screen.findByText('En dessous du niveau habituel')).toBeTruthy()
    expect(readBar('panne')).toEqual(['75%', '25%'])
  })

  test('the rise of a rare term is explained', async () => {
    const answers = answersWithTrends([{ ...TREND, recent_count: 6, usual_count: 0.2 }])
    renderPage('/signaux-faibles', answers)
    expect(await screen.findByText(/le niveau habituel compte au moins pour 1/)).toBeTruthy()
  })

  test('the chart shows ten terms and the table shows them all', async () => {
    const trends = Array.from({ length: 30 }, (_, position) => ({
      ...TREND,
      term: `terme ${position}`,
    }))
    const { user } = renderPage('/signaux-faibles', answersWithTrends(trends))
    await screen.findByRole('table', { name: CHART_NAME })
    expect(screen.getAllByRole('rowheader')).toHaveLength(10)

    await user.click(screen.getByRole('button', { name: 'Voir les chiffres' }))
    const [header, ...rows] = screen.getAllByRole('row')
    expect(rows).toHaveLength(30)
    expect(header.textContent).toBe("TermeMaintenantD'habitudeHausse")
    expect(within(rows[0]).getByText('× 4,4')).toBeTruthy()
  })

  test('a term written like HTML stays a text', async () => {
    const term = '<img src=x onerror=alert(1)>'
    const { container } = renderPage('/signaux-faibles', answersWithTrends([{ ...TREND, term }]))
    expect(await screen.findByText(term)).toBeTruthy()
    expect(container.querySelector('img')).toBeNull()
  })

  test('the link opens the alerts', async () => {
    const { user, router } = renderPage('/signaux-faibles')
    await user.click(await screen.findByRole('link', { name: 'page Alertes' }))
    await waitFor(() => expect(router.state.location.pathname).toBe('/alertes'))
  })

  test('an empty list explains that the analysis needs time', async () => {
    renderPage('/signaux-faibles', EMPTY_ANSWERS)
    expect(await screen.findByText('Aucun terme en hausse pour le moment.')).toBeTruthy()
    expect(screen.getByText(/quelques heures de collecte/)).toBeTruthy()
  })

  test('a stopped API is explained', async () => {
    renderPage('/signaux-faibles', answerUnreachable)
    expect(await screen.findByText(/Impossible de joindre l'API/)).toBeTruthy()
  })

  test('the page exists in English', async () => {
    localStorage.setItem('veille.language', 'en')
    renderPage('/signaux-faibles')
    expect(await screen.findByText('candidates for a human to check')).toBeTruthy()
    expect(await screen.findByText('× 4.4')).toBeTruthy()
    expect(screen.getByRole('link', { name: 'View alerts' })).toBeTruthy()
  })
})
