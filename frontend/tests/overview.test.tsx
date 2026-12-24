/** Tests of the overview: the question, the key figures, the charts, and their states. */

import { describe, expect, test } from 'bun:test'
import { act, screen, waitFor, within } from '@testing-library/react'

import { EMPTY_ANSWERS, type FakeAnswers, FULL_ANSWERS, WATCH_SHEET } from './fakeAnswers'
import { answerFrom, answerUnreachable, answerWithError } from './fakeApi'
import { renderPage } from './renderPage'

const TIMELINE_TITLE = 'Nombre de mentions par marque au fil du temps'
const CHART_TITLES = [
  TIMELINE_TITLE,
  'Part de voix de chaque marque',
  'Tonalité des publications par marque',
  'Nombre de publications par type de veille',
  'Sources formelles et informelles',
]
const ENGLISH_CHART_TITLES = [
  'Mentions by brand over time',
  'Share of voice by brand',
  'Publication sentiment by brand',
  'Publications by monitoring type',
  'Formal and informal sources',
]

/** Return the same answers, with some key figures replaced. */
function withFigures(figures: Partial<FakeAnswers['/mentions/overview']>): FakeAnswers {
  const overview = { ...FULL_ANSWERS['/mentions/overview'], ...figures }
  return { ...FULL_ANSWERS, '/mentions/overview': overview }
}

/** Return the text of a key figure: its label, its value and its note. */
async function readFigure(label: string): Promise<string> {
  const term = await screen.findByText(label)
  return (term.parentElement?.textContent ?? '').replace(/\s/g, ' ')
}

describe('question of the veille', () => {
  test('the question and its limits come from the watch sheet', async () => {
    renderPage('/')
    expect(await screen.findByRole('heading', { level: 2, name: /Quels assistants/ })).toBeTruthy()
    expect(screen.getByText('Direction produit')).toBeTruthy()
    expect(screen.getByText('0 €')).toBeTruthy()
    expect(screen.getByText('Données publiques')).toBeTruthy()
  })

  test('the question stays when the period is empty', async () => {
    renderPage('/', EMPTY_ANSWERS)
    expect(await screen.findByText('Aucune donnée pour cette période.')).toBeTruthy()
    expect(screen.getByText(/Quels assistants/)).toBeTruthy()
    expect(screen.queryByText(TIMELINE_TITLE)).toBeNull()
  })
})

describe('key figures', () => {
  test('the five figures are written with their explanation', async () => {
    renderPage('/')
    expect(await readFigure('Publications collectées')).toContain('12')
    // 2 negative publications out of 10 analysed: the 2 others are not counted.
    expect(await readFigure('Tonalité négative')).toContain('20,0 %')
    expect(await readFigure('Crédibilité moyenne')).toContain('61/100Estimation par des règles')
    expect(await readFigure('Alertes à vérifier')).toContain('1')
    expect(await readFigure('Dernière publication')).toContain('il y a 1 h')
  })

  test('publications that wait for the analysis are announced', async () => {
    renderPage('/')
    expect(await screen.findByText("En attente d'analyse : 2 publications.")).toBeTruthy()
  })

  test('nothing is announced when everything is analysed', async () => {
    renderPage('/', withFigures({ not_analysed_count: 0 }))
    await readFigure('Publications collectées')
    expect(screen.queryByText(/En attente d'analyse/)).toBeNull()
  })

  test('a tone or a credibility that is not known yet is not shown as zero', async () => {
    renderPage('/', withFigures({ not_analysed_count: 12, average_credibility: null }))
    expect(await readFigure('Tonalité négative')).toContain('Non analysée')
    expect(await readFigure('Crédibilité moyenne')).toContain('Non estimée')
  })

  test('the number of alerts is only highlighted when there is one to check', async () => {
    const { unmount } = renderPage('/')
    const term = await screen.findByText('Alertes à vérifier')
    expect(term.parentElement?.querySelector('mark')?.textContent).toBe('1')
    unmount()

    renderPage('/', withFigures({ pending_alert_count: 0 }))
    const termWithoutAlert = await screen.findByText('Alertes à vérifier')
    expect(termWithoutAlert.parentElement?.querySelector('mark')).toBeNull()
  })

  test.each([
    ['Voir la page Sources', 'Crédibilité des sources'],
    ['Voir la page Alertes', 'Alertes'],
  ])('the link "%s" opens its page', async (linkName, pageTitle) => {
    const { user } = renderPage('/')
    await user.click(await screen.findByRole('link', { name: linkName }))
    expect(await screen.findByRole('heading', { level: 1, name: pageTitle })).toBeTruthy()
  })
})

describe('charts', () => {
  test('every block is drawn', async () => {
    renderPage('/')
    await screen.findByText(TIMELINE_TITLE)
    for (const title of CHART_TITLES) {
      expect(screen.getByRole('region', { name: title })).toBeTruthy()
    }
    expect(screen.queryByRole('alert')).toBeNull()
  })

  test('the time axis ends today', async () => {
    renderPage('/')
    await screen.findByText(TIMELINE_TITLE)
    const year = new Date().getFullYear()
    const lastSlice = screen.getByRole('slider').getAttribute('aria-valuetext')
    expect(lastSlice).toContain(String(year))
  })

  test('formal and informal sources show their share and their number', async () => {
    renderPage('/', withFigures({ item_count: 6484, formal_count: 12, informal_count: 6472 }))
    const section = await screen.findByRole('region', { name: 'Sources formelles et informelles' })
    expect(within(section).getByText(/^0,2\s%$/)).toBeTruthy()
    expect(within(section).getByText(/^99,8\s%$/)).toBeTruthy()
    expect(within(section).getByText('12 publications')).toBeTruthy()
    expect(within(section).getByText(/^6\s472 publications$/)).toBeTruthy()
  })

  test.each([
    [TIMELINE_TITLE, ['Début', 'Marque', 'Mentions']],
    ['Part de voix de chaque marque', ['Marque', 'Mentions', 'Part de voix']],
    ['Tonalité des publications par marque', ['Marque', 'Négative', 'Neutre', 'Positive']],
    ['Nombre de publications par type de veille', ['Type de veille', 'Publications']],
  ])('the table of "%s" has its columns', async (title, expectedHeaders) => {
    const { user } = renderPage('/')
    const chart = await screen.findByRole('region', { name: title })
    await user.click(within(chart).getByRole('button', { name: 'Voir les chiffres' }))
    const headers = within(chart).getAllByRole('columnheader')
    expect(headers.map((header) => header.textContent)).toEqual(expectedHeaders)
  })
})

describe('period and problems', () => {
  test('the page starts with 24 hours, and another period changes every request', async () => {
    const { user, requests } = renderPage('/')
    await screen.findByText(TIMELINE_TITLE)
    const firstRequest = requests.find((sent) => sent.route === '/mentions/overview')
    expect(firstRequest?.parameters.hours).toBe('24')

    requests.length = 0
    await user.selectOptions(screen.getByLabelText('Période observée'), '7d')
    await waitFor(() => expect(requests).toHaveLength(5))
    expect(requests.every((sent) => sent.parameters.hours === '168')).toBe(true)
  })

  test('the axis keeps its period while the numbers of another one are loading', async () => {
    const answer = answerFrom(FULL_ANSWERS)
    const { user } = renderPage('/', (request) =>
      request.parameters.hours === '168' ? new Promise<Response>(() => {}) : answer(request),
    )
    await screen.findByText(TIMELINE_TITLE)
    const sliceCount = screen.getByRole('slider').getAttribute('aria-valuemax')
    await user.selectOptions(screen.getByLabelText('Période observée'), '7d')
    expect(screen.getByRole('slider').getAttribute('aria-valuemax')).toBe(sliceCount)
  })

  test('a stopped API is explained once, with the command that starts it', async () => {
    renderPage('/', answerUnreachable)
    expect(await screen.findByText(/Impossible de joindre l'API/)).toBeTruthy()
    expect(screen.getAllByRole('alert')).toHaveLength(1)
    expect(screen.getByText('docker compose up -d api')).toBeTruthy()
  })

  test('the question stays when the database is unreachable', async () => {
    const answer = answerFrom(FULL_ANSWERS)
    const refuse = answerWithError(503, 'La base de données est injoignable.')
    renderPage('/', (request) =>
      request.route === '/watch-sheet' ? answer(request) : refuse(request),
    )
    expect(await screen.findByText(/code 503.*La base de données est injoignable/)).toBeTruthy()
    expect(screen.getByText(/Quels assistants/)).toBeTruthy()
  })

  test('a failed refresh keeps the numbers', async () => {
    let isApiRunning = true
    const answer = answerFrom(FULL_ANSWERS)
    const { queryClient } = renderPage('/', (request) =>
      isApiRunning ? answer(request) : answerUnreachable(),
    )
    await screen.findByText(TIMELINE_TITLE)
    isApiRunning = false
    await act(() => queryClient.refetchQueries({ type: 'active' }))
    expect(await screen.findByText('Données anciennes')).toBeTruthy()
    expect(screen.getByText(TIMELINE_TITLE)).toBeTruthy()
  })
})

describe('in English', () => {
  test('the figures and the charts are in English', async () => {
    localStorage.setItem('veille.language', 'en')
    renderPage('/')
    expect(await screen.findByText('Publications collected')).toBeTruthy()
    expect(screen.getByText('Awaiting analysis: 2 publications.')).toBeTruthy()
    expect(screen.getByRole('link', { name: 'View source credibility' })).toBeTruthy()
    expect(screen.getByRole('link', { name: 'View alerts' })).toBeTruthy()
    for (const title of ENGLISH_CHART_TITLES) {
      expect(screen.getByRole('region', { name: title })).toBeTruthy()
    }
  })

  test('the question and its limits are the English ones of the watch sheet', async () => {
    localStorage.setItem('veille.language', 'en')
    renderPage('/')
    const question = await screen.findByText('Which assistants are gaining public trust?')
    expect(question.lang).toBe('en')
    for (const limit of ['Product leadership', '€0', 'Public data']) {
      expect(screen.getByText(limit).lang).toBe('en')
    }
    expect(screen.queryByText(/Quels assistants/)).toBeNull()
    expect(screen.queryByText(/available in French only/)).toBeNull()
  })

  test('a watch sheet without English texts is shown in French, and this is said', async () => {
    localStorage.setItem('veille.language', 'en')
    renderPage('/', { ...FULL_ANSWERS, '/watch-sheet': { ...WATCH_SHEET, english: null } })
    expect((await screen.findByText(/Quels assistants/)).lang).toBe('fr')
    expect(screen.getByText('Direction produit').lang).toBe('fr')
    expect(screen.getByText('Monitoring plan: available in French only.')).toBeTruthy()
  })
})
