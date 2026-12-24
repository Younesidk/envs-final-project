/** Tests of the page of publications: the filters, the search, the pages of results. */

import { describe, expect, test } from 'bun:test'
import { screen, waitFor, within } from '@testing-library/react'

import { ANALYSED_ITEM, EMPTY_ANSWERS, FULL_ANSWERS, HOSTILE_EXCERPT } from './fakeAnswers'
import { answerFrom, type AnswerRequest, answerUnreachable, type SentRequest } from './fakeApi'
import { renderPage } from './renderPage'

const MATCHING_BRAND = 'Claude'

/** Return the parameters of the last request for publications. */
function lastSearch(requests: SentRequest[]): Record<string, string> {
  const searches = requests.filter((request) => request.route === '/items')
  return searches[searches.length - 1].parameters
}

/** An API with 45 publications about Claude, and none about the other brands. */
const answerOnlyAboutClaude: AnswerRequest = (request) => {
  const { route, parameters } = request
  const isEmpty = parameters.brand !== undefined && parameters.brand !== MATCHING_BRAND
  return answerFrom(route === '/items' && isEmpty ? EMPTY_ANSWERS : FULL_ANSWERS)(request)
}

describe('the list', () => {
  test('the publications are shown with their number and a link to the original', async () => {
    const { requests } = renderPage('/publications')
    expect(await screen.findByRole('heading', { name: '45 publications trouvées' })).toBeTruthy()
    expect(screen.getByText('page 1 sur 3')).toBeTruthy()
    expect(screen.getByText('Numerama')).toBeTruthy()
    // The second publication has an address that would run code: it gets no link.
    const links = screen.getAllByRole('link', { name: /Voir l'original/ })
    expect(links.map((link) => link.getAttribute('href'))).toEqual([ANALYSED_ITEM.url])
    expect(lastSearch(requests)).toEqual({ hours: '24', limit: '20', offset: '0' })
  })

  test('the text of a post is never interpreted', async () => {
    renderPage('/publications')
    expect((await screen.findAllByText(HOSTILE_EXCERPT)).length).toBeGreaterThan(0)
    expect(screen.queryByRole('link', { name: 'cliquez ici' })).toBeNull()
  })

  test('the page exists in English', async () => {
    localStorage.setItem('veille.language', 'en')
    renderPage('/publications?tone=negative')
    expect(await screen.findByRole('heading', { name: '45 publications found' })).toBeTruthy()
    expect(screen.getByText('page 1 of 3')).toBeTruthy()
    expect(screen.getByLabelText('Source type')).toBeTruthy()
    expect(screen.getByRole('option', { name: 'Societal' })).toBeTruthy()
    expect(screen.getByLabelText('Monitoring type')).toBeTruthy()
    expect(screen.getByLabelText<HTMLSelectElement>('Sentiment').value).toBe('negative')
    expect(screen.getByRole('button', { name: 'Clear filters' })).toBeTruthy()
  })
})

describe('the filters', () => {
  test('a filter is sent to the API and written in the address', async () => {
    const { user, requests, router } = renderPage('/publications?page=2')
    await user.selectOptions(await screen.findByLabelText('Marque'), 'Claude')
    await user.selectOptions(screen.getByLabelText('Type de source'), 'Formelle (presse)')
    await user.selectOptions(screen.getByLabelText('Tonalité'), 'Négative')
    await user.selectOptions(screen.getByLabelText('Type de veille'), 'Sociétale')

    const filters = {
      brand: 'Claude',
      source_type: 'formal',
      tone: 'negative',
      watch_type: 'sociétale',
    }
    await waitFor(() => expect(lastSearch(requests)).toMatchObject({ ...filters, offset: '0' }))
    const address = new URLSearchParams(router.state.location.search)
    expect(Object.fromEntries(address)).toEqual(filters)
  })

  test('the filters of the address are applied, and the unknown ones are ignored', async () => {
    const { requests } = renderPage(
      '/publications?brand=Claude&tone=furieuse&watch_type=x&source_type=x&page=-4',
    )
    expect((await screen.findByLabelText<HTMLSelectElement>('Marque')).value).toBe('Claude')
    await screen.findByText(/publications trouvées/)
    expect(screen.getByLabelText<HTMLSelectElement>('Tonalité').value).toBe('')
    expect(lastSearch(requests)).toEqual({
      hours: '24',
      brand: 'Claude',
      limit: '20',
      offset: '0',
    })
  })

  test('the button removes all the filters', async () => {
    const { user, requests, router } = renderPage('/publications?tone=negative&search=titre')
    await user.click(await screen.findByRole('button', { name: 'Retirer les filtres' }))
    await waitFor(() => expect(lastSearch(requests)).not.toHaveProperty('tone'))
    expect(router.state.location.search).toBe('')
    expect(screen.getByLabelText<HTMLInputElement>('Recherche').value).toBe('')
    expect(screen.queryByRole('button', { name: 'Retirer les filtres' })).toBeNull()
  })

  test('the filters stay after a change of language', async () => {
    const { user } = renderPage('/publications?brand=Claude')
    await screen.findByLabelText('Marque')
    await user.click(screen.getByRole('radio', { name: 'English' }))
    expect(screen.getByLabelText<HTMLSelectElement>('Brand').value).toBe('Claude')
  })

  test('on a phone, the button says how many lists are used', async () => {
    const { user } = renderPage('/publications?brand=Claude&tone=negative&search=titre')
    const button = await screen.findByRole('button', { name: 'Filtres (2)' })
    expect(button.getAttribute('aria-expanded')).toBe('false')
    await user.click(button)
    expect(button.getAttribute('aria-expanded')).toBe('true')
  })
})

describe('the search', () => {
  test('one request is sent after a pause, and the word is highlighted', async () => {
    const { user, requests } = renderPage('/publications')
    await user.type(await screen.findByLabelText('Recherche'), ' titre ')
    await waitFor(() => expect(lastSearch(requests)).toMatchObject({ search: 'titre' }))

    const searches = requests.filter((request) => request.parameters.search !== undefined)
    expect(searches).toHaveLength(1)
    const results = screen.getByRole('region', { name: 'Résultats' })
    const marks = [...results.querySelectorAll('mark')].map((mark) => mark.textContent)
    expect(marks).toContain('titre')
  })

  test('Enter searches without waiting', async () => {
    const { user, router } = renderPage('/publications')
    await user.type(await screen.findByLabelText('Recherche'), 'panne{Enter}')
    expect(router.state.location.search).toBe('?search=panne')
  })

  test('a search has at most 200 characters', async () => {
    const { requests } = renderPage(`/publications?search=${'a'.repeat(201)}`)
    const field = await screen.findByLabelText<HTMLInputElement>('Recherche')
    expect(field.maxLength).toBe(200)
    await screen.findByText(/publications trouvées/)
    expect(lastSearch(requests)).not.toHaveProperty('search')
  })
})

describe('the pages of results', () => {
  test('another page is asked for, and the focus goes back to the start', async () => {
    const { user, requests, router } = renderPage('/publications?brand=Claude')
    await user.click(await screen.findByRole('button', { name: 'Page 2' }))
    await waitFor(() => expect(lastSearch(requests)).toMatchObject({ offset: '20' }))
    expect(router.state.location.search).toBe('?brand=Claude&page=2')
    expect(document.activeElement).toBe(screen.getByRole('region', { name: 'Résultats' }))
  })

  test('a change of period returns to page 1', async () => {
    const { user, requests, router } = renderPage('/publications?page=3')
    await screen.findByText('page 3 sur 3')
    await user.selectOptions(screen.getByLabelText('Période observée'), '7 jours')
    await screen.findByText('page 1 sur 3')
    await waitFor(() => expect(router.state.location.search).toBe(''))
    // The third page of the new period was never asked for.
    const newSearches = requests.filter((request) => request.parameters.hours === '168')
    expect(newSearches.map((request) => request.parameters.offset)).not.toContain('40')
  })

  test('a page that does not exist becomes the last one', async () => {
    const { router } = renderPage('/publications?page=30')
    await screen.findByText('page 3 sur 3')
    expect(router.state.location.search).toBe('?page=3')
  })
})

describe('without publications', () => {
  test('an empty period is explained', async () => {
    renderPage('/publications', EMPTY_ANSWERS)
    expect(await screen.findByText('Aucune donnée pour cette période.')).toBeTruthy()
  })

  test('an empty search is explained, with a button that removes the filters', async () => {
    const { user } = renderPage('/publications?brand=ChatGPT', answerOnlyAboutClaude)
    await screen.findByText('Aucune donnée pour cette période et ces filtres.')
    expect(screen.getByText(/Retirez un filtre ou choisissez une période plus longue/)).toBeTruthy()
    await user.click(screen.getByRole('button', { name: 'Retirer les filtres' }))
    expect(await screen.findByText(/45 publications trouvées/)).toBeTruthy()
  })

  test('an empty search is explained in English too', async () => {
    localStorage.setItem('veille.language', 'en')
    renderPage('/publications?brand=ChatGPT', answerOnlyAboutClaude)
    const message = 'No publications match these filters in this period'
    expect(await screen.findByText(message)).toBeTruthy()
    expect(screen.getByRole('button', { name: 'Clear filters' })).toBeTruthy()
  })

  test('a stopped API is explained once', async () => {
    renderPage('/publications', answerUnreachable)
    const messages = await screen.findAllByRole('alert')
    expect(messages).toHaveLength(1)
    expect(within(messages[0]).getByText('docker compose up -d api')).toBeTruthy()
  })
})
