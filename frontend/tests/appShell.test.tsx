/** Tests of what stays on every page: menu, language, theme, period, errors. */

import { describe, expect, test } from 'bun:test'
import { act, screen, waitFor, within } from '@testing-library/react'

import { useOverview } from '../src/api/queries'
import { PageHeader } from '../src/layout/PageHeader'
import { PeriodSelector } from '../src/layout/PeriodSelector'
import { ErrorMessage } from '../src/ui/ErrorMessage'
import { QueryBoundary } from '../src/ui/QueryBoundary'
import { EMPTY_ANSWERS, FULL_ANSWERS } from './fakeAnswers'
import { answerFrom, answerUnreachable, answerWithError } from './fakeApi'
import { renderComponent, renderPage } from './renderPage'

const PAGES = [
  ['/', "Vue d'ensemble"],
  ['/publications', 'Publications'],
  ['/signaux-faibles', 'Signaux faibles'],
  ['/sources', 'Crédibilité des sources'],
  ['/reseau', 'Réseau des réponses'],
  ['/alertes', 'Alertes'],
  ['/note-de-synthese', 'Note de synthèse'],
  ['/memoire', 'Mémoire de la veille'],
  ['/cours', "Le cours dans l'application"],
  ['/vue-ensemble', "Vue d'ensemble"],
  ['/nulle-part', 'Page introuvable'],
] as const

const ENGLISH_PAGE_NAMES = [
  'Overview',
  'Publications',
  'Weak signals',
  'Source credibility',
  'Reply network',
  'Alerts',
  'Summary brief',
  'Archive',
  'Course concepts',
]

/** Choose English before the app opens, as on a second visit. */
function rememberEnglish(): void {
  localStorage.setItem('veille.language', 'en')
}

/** A small page that shows one number. */
function PublicationCount() {
  const overview = useOverview(24)
  return (
    <>
      <PageHeader title="Essai" />
      <QueryBoundary queries={[overview]}>
        {([figures]) => <p>{figures.item_count} publications</p>}
      </QueryBoundary>
    </>
  )
}

describe('pages', () => {
  test.each(PAGES)('the address %s opens its page', async (route, title) => {
    renderPage(route)
    expect(await screen.findByRole('heading', { level: 1, name: title })).toBeTruthy()
    await waitFor(() => expect(document.title).toStartWith(title))
  })

  test('changing the page moves the focus to its title', async () => {
    const { user } = renderPage('/')
    await user.click(await screen.findByRole('link', { name: 'Sources' }))
    const title = await screen.findByRole('heading', { level: 1, name: /Crédibilité/ })
    await waitFor(() => expect(document.activeElement).toBe(title))
  })
})

describe('menu', () => {
  test('the pages are grouped by step of the course', async () => {
    renderPage('/cours')
    const menu = await screen.findByRole('navigation', { name: 'Pages' })
    const groups = within(menu).getAllByRole('heading', { level: 2 })
    expect(groups.map((group) => group.textContent?.replace(/^[\d–]+/, ''))).toEqual([
      'Étape 1\u00a0: définir les besoins',
      'Étapes 2 et 3\u00a0: collecter, regrouper',
      'Étape 4\u00a0: analyser',
      'Étape 5\u00a0: diffuser',
      'Étape 6\u00a0: stocker',
      'Comprendre',
    ])
  })

  test('an English reader finds every page under its English name', async () => {
    rememberEnglish()
    renderPage('/cours', EMPTY_ANSWERS)
    const menu = await screen.findByRole('navigation', { name: 'Pages' })
    const links = within(menu).getAllByRole('link')
    expect(links.map((link) => link.textContent)).toEqual(ENGLISH_PAGE_NAMES)
    await waitFor(() => expect(document.title).toEndWith('· AI assistant monitoring'))
  })

  test('the number of alerts to check is beside their page', async () => {
    const { user } = renderPage('/cours', FULL_ANSWERS)
    expect(await screen.findByRole('link', { name: 'Alertes 1 à vérifier' })).toBeTruthy()

    await user.click(screen.getByRole('radio', { name: 'English' }))
    expect(screen.getByRole('link', { name: 'Alerts 1 to review' })).toBeTruthy()
  })

  test('no number is shown when there is nothing to check', async () => {
    const { requests } = renderPage('/cours', EMPTY_ANSWERS)
    await waitFor(() => expect(requests.length).toBeGreaterThan(0))
    expect(await screen.findByRole('link', { name: 'Alertes' })).toBeTruthy()
  })
})

describe('choices of the user', () => {
  test('the app starts in French, and English is remembered', async () => {
    const { user } = renderPage('/alertes')
    await screen.findByRole('heading', { level: 1, name: 'Alertes' })
    expect(document.documentElement.lang).toBe('fr')

    await user.click(screen.getByRole('radio', { name: 'English' }))
    expect(screen.getByRole('heading', { level: 1, name: 'Alerts' })).toBeTruthy()
    expect(document.documentElement.lang).toBe('en')
    expect(localStorage.getItem('veille.language')).toBe('en')
  })

  test('the theme is written on the page and remembered', async () => {
    const { user } = renderPage('/cours')
    await user.click(await screen.findByRole('radio', { name: 'Sombre' }))
    expect(document.documentElement.dataset.theme).toBe('dark')
    expect(localStorage.getItem('veille.theme')).toBe('dark')
  })

  test('the period is kept on another page', async () => {
    const { user } = renderPage('/')
    await user.selectOptions(await screen.findByLabelText('Période observée'), '7 jours')
    await user.click(screen.getByRole('link', { name: 'Sources' }))
    await screen.findByRole('heading', { level: 1, name: /Crédibilité/ })
    expect(screen.getByLabelText<HTMLSelectElement>('Période observée').value).toBe('7d')
  })

  test('an unknown stored period is ignored', () => {
    sessionStorage.setItem('veille.period', '99 ans')
    renderComponent(<PeriodSelector />)
    expect(screen.getByLabelText<HTMLSelectElement>('Période observée').value).toBe('24h')
  })
})

describe('errors', () => {
  test('a stopped API is explained with the command that starts it', async () => {
    renderComponent(<PublicationCount />, answerUnreachable)
    expect(await screen.findByText(/Impossible de joindre l'API/)).toBeTruthy()
    expect(screen.getByText('docker compose up -d api')).toBeTruthy()
  })

  test('an error code is explained in the language of the user', async () => {
    const answer = answerWithError(503, 'La base de données est injoignable.')
    renderComponent(<PublicationCount />, answer)
    expect(
      await screen.findByText(/\(code 503\)\. La base de données est injoignable\./),
    ).toBeTruthy()
  })

  test('an English reader never gets the French sentence of the API', async () => {
    rememberEnglish()
    const answer = answerWithError(503, 'La base de données est injoignable.')
    renderComponent(<PublicationCount />, answer)
    expect(await screen.findByText(/\(code 503\)\. The database can't be reached\./)).toBeTruthy()
    expect(screen.queryByText(/base de données/)).toBeNull()
  })

  test('an unexpected error keeps its technical message in English', () => {
    rememberEnglish()
    renderComponent(<ErrorMessage error={new Error('x is undefined')} />)
    expect(screen.getByText('Unexpected error: x is undefined')).toBeTruthy()
  })

  test('the button tries again', async () => {
    let isStarted = false
    const { user } = renderComponent(<PublicationCount />, (request) =>
      isStarted ? answerFrom(FULL_ANSWERS)(request) : answerUnreachable(),
    )
    const button = await screen.findByRole('button', { name: 'Réessayer' })
    isStarted = true
    await user.click(button)
    expect(await screen.findByText('12 publications')).toBeTruthy()
  })

  test('a failed refresh keeps the old numbers and says that they are old', async () => {
    let isStarted = true
    const { queryClient } = renderComponent(<PublicationCount />, (request) =>
      isStarted ? answerFrom(FULL_ANSWERS)(request) : answerUnreachable(),
    )
    await screen.findByText('12 publications')

    isStarted = false
    await act(() => queryClient.refetchQueries())
    expect(await screen.findByText('Données anciennes')).toBeTruthy()
    expect(screen.getByText('12 publications')).toBeTruthy()
  })
})
