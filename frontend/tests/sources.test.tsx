/** Tests of the page of the sources: the marks, their order, their explanation. */

import { describe, expect, test } from 'bun:test'
import { screen, waitFor, within } from '@testing-library/react'

import { tintOfMark } from '../src/pages/sources/markTint'
import { EMPTY_ANSWERS, type FakeAnswers, FULL_ANSWERS } from './fakeAnswers'
import { answerUnreachable } from './fakeApi'
import { renderPage } from './renderPage'

const [NUMERAMA] = FULL_ANSWERS['/sources/credibility']
const TWO_SOURCES: FakeAnswers = {
  ...FULL_ANSWERS,
  '/sources/credibility': [
    {
      ...NUMERAMA,
      source_name: 'Bluesky',
      source_type: 'informal',
      item_count: 6296,
      credibility: 40.7,
    },
    NUMERAMA,
  ],
}
const MATRIX_NAME = 'Crédibilité globale et notes de chaque source'

describe('sources', () => {
  test('the page starts by saying that the marks are estimates', async () => {
    renderPage('/sources')
    expect(await screen.findByText('estimations')).toBeTruthy()
    expect(screen.getByText(/un jugement de l'équipe, écrit dans la fiche de veille/)).toBeTruthy()
  })

  test('a source shows its credibility, then its five marks', async () => {
    renderPage('/sources')
    const matrix = await screen.findByRole('table', { name: MATRIX_NAME })
    const cells = within(matrix).getAllByRole('cell')
    const marks = ['4,0', '4,0', '3,5', '3,0', '4,8']
    expect(cells.map((cell) => cell.textContent)).toEqual(['77', ...marks])
    const name = within(matrix).getByRole('rowheader')
    expect(name.textContent).toBe('NumeramaFormelle (presse), 2 publications')
  })

  test('the most credible source comes first', async () => {
    renderPage('/sources', TWO_SOURCES)
    const matrix = await screen.findByRole('table', { name: MATRIX_NAME })
    const names = within(matrix).getAllByRole('rowheader')
    expect(names.map((name) => name.textContent?.slice(0, 7))).toEqual(['Numeram', 'Bluesky'])
  })

  test('a higher mark has more ink, on a scale that goes from 1 to 5', () => {
    expect(tintOfMark(1)).toContain('var(--color-ink) 4%')
    expect(tintOfMark(3)).toContain('var(--color-ink) 21%')
    expect(tintOfMark(5)).toContain('var(--color-ink) 38%')
  })

  test('the numbers have every column', async () => {
    const { user } = renderPage('/sources')
    await user.click(await screen.findByRole('button', { name: 'Voir les chiffres' }))
    const headers = screen.getAllByRole('columnheader').map((header) => header.textContent)
    expect(headers).toEqual([
      'Source',
      'Type',
      'Publications',
      'Crédibilité',
      'Fiabilité',
      'Réputation',
      'Objectivité',
      'Exactitude',
      'Actualité',
    ])
  })

  test('the five criteria are explained on demand', async () => {
    const { user } = renderPage('/sources')
    await user.click(await screen.findByRole('button', { name: /cinq critères/ }))
    expect(screen.getAllByRole('definition')).toHaveLength(5)
    expect(screen.getByText(/Combien de sources de presse confirment/)).toBeTruthy()
  })

  test('changing the period asks for the marks of this period', async () => {
    const { user, requests } = renderPage('/sources')
    await user.selectOptions(await screen.findByLabelText('Période observée'), '7 jours')
    await waitFor(() => {
      const credibilityRequests = requests.filter(({ route }) => route === '/sources/credibility')
      expect(credibilityRequests.map(({ parameters }) => parameters.hours)).toEqual(['24', '168'])
    })
  })

  test('a period without data is explained', async () => {
    renderPage('/sources', EMPTY_ANSWERS)
    expect(await screen.findByText('Aucune donnée pour cette période.')).toBeTruthy()
  })

  test('a stopped API is explained', async () => {
    renderPage('/sources', answerUnreachable)
    expect(await screen.findByText(/Impossible de joindre l'API/)).toBeTruthy()
  })

  test('the page exists in English', async () => {
    localStorage.setItem('veille.language', 'en')
    renderPage('/sources')
    expect(await screen.findByRole('columnheader', { name: 'Timeliness' })).toBeTruthy()
    expect(screen.getByRole('heading', { level: 1, name: 'Source credibility' })).toBeTruthy()
    expect(screen.getByText('estimates')).toBeTruthy()
    expect(screen.getByRole('button', { name: 'What do the five criteria mean?' })).toBeTruthy()
  })
})
