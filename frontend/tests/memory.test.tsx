/** Tests of the memory page: its additions, its charts, its table and its states. */

import { describe, expect, test } from 'bun:test'
import { screen, waitFor, within } from '@testing-library/react'

import type { DailyIndicatorView } from '../src/api/types'
import { buildTimelineSlices } from '../src/charts/timeline/timelineSlices'
import {
  addUpMentions,
  addUpTones,
  buildDailyPeriod,
} from '../src/pages/memory/dailyTotals'
import { EMPTY_ANSWERS } from './fakeAnswers'
import { answerUnreachable } from './fakeApi'
import { renderPage } from './renderPage'

const MENTIONS_TITLE = 'Nombre de mentions archivées par jour et par marque'
const FORMAL_ROW: DailyIndicatorView = {
  day: '2026-12-23',
  brand: 'ChatGPT',
  source_type: 'formal',
  mention_count: 10,
  positive_count: 3,
  neutral_count: 5,
  negative_count: 2,
}
const INFORMAL_ROW: DailyIndicatorView = {
  ...FORMAL_ROW,
  source_type: 'informal',
  mention_count: 100,
  positive_count: 30,
}
const NEXT_DAY_ROW: DailyIndicatorView = { ...FORMAL_ROW, day: '2026-12-24' }
const OTHER_BRAND_ROW: DailyIndicatorView = { ...FORMAL_ROW, brand: 'Claude' }
const ARCHIVE = [FORMAL_ROW, INFORMAL_ROW, OTHER_BRAND_ROW, NEXT_DAY_ROW]

describe('additions', () => {
  test('the mentions of a day add formal and informal sources, and separate the brands', () => {
    expect(addUpMentions(ARCHIVE)).toEqual([
      { slice_start: '2026-12-23T00:00:00Z', brand: 'ChatGPT', mention_count: 110 },
      { slice_start: '2026-12-23T00:00:00Z', brand: 'Claude', mention_count: 10 },
      { slice_start: '2026-12-24T00:00:00Z', brand: 'ChatGPT', mention_count: 10 },
    ])
  })

  test('the tones of a brand add all its days', () => {
    expect(addUpTones(ARCHIVE)).toEqual([
      { brand: 'ChatGPT', positive_count: 36, neutral_count: 15, negative_count: 6 },
      { brand: 'Claude', positive_count: 3, neutral_count: 5, negative_count: 2 },
    ])
  })

  test('an empty archive gives nothing to draw', () => {
    expect(addUpMentions([])).toEqual([])
    expect(addUpTones([])).toEqual([])
  })

  test('the axis has one slice per day, and the whole bar of today just after midnight', () => {
    const justAfterMidnight = new Date('2026-12-24T00:01:00Z')
    const slices = buildTimelineSlices(
      addUpMentions(ARCHIVE),
      buildDailyPeriod(30, justAfterMidnight),
    )
    expect(slices).toHaveLength(30)
    expect(slices[0].start.toISOString()).toBe('2026-11-25T00:00:00.000Z')
    expect(slices.at(-1)?.mentionsOf.get('ChatGPT')).toBe(10)
  })
})

describe('memory page', () => {
  test('both charts are drawn', async () => {
    renderPage('/memoire')
    expect(await screen.findByRole('region', { name: MENTIONS_TITLE })).toBeTruthy()
    const toneChart = screen.getByRole('region', { name: 'Tonalité archivée par marque' })
    // 4 negative publications out of 20, with the two types of source together.
    expect(within(toneChart).getByRole('img', { name: /Négative 20,0\s%/ })).toBeTruthy()
    expect(within(toneChart).getByText('(20)')).toBeTruthy()
  })

  test('the table separates formal and informal sources', async () => {
    const { user } = renderPage('/memoire')
    const chart = await screen.findByRole('region', { name: MENTIONS_TITLE })
    await user.click(within(chart).getByRole('button', { name: 'Voir les chiffres' }))
    const headers = within(chart).getAllByRole('columnheader')
    expect(headers.map((header) => header.textContent)).toEqual([
      'Jour',
      'Marque',
      'Type de source',
      'Mentions',
      'Positive',
      'Neutre',
      'Négative',
    ])
    expect(within(chart).getByText('Formelle (presse)')).toBeTruthy()
    expect(within(chart).getByText('Informelle (réseau social)')).toBeTruthy()
  })

  test('the length of the history is sent to the API, and remembered', async () => {
    const { user, requests, unmount } = renderPage('/memoire')
    await screen.findByRole('region', { name: MENTIONS_TITLE })
    const readAskedDays = () =>
      requests
        .filter((sent) => sent.route === '/mentions/history')
        .map((sent) => sent.parameters.days)
    expect(readAskedDays()).toEqual(['30'])

    await user.click(screen.getByRole('radio', { name: '1 an' }))
    await waitFor(() => expect(readAskedDays()).toEqual(['30', '365']))
    unmount()

    renderPage('/memoire')
    const oneYear = await screen.findByRole<HTMLInputElement>('radio', { name: '1 an' })
    expect(oneYear.checked).toBe(true)
  })

  test('an empty archive says who fills it', async () => {
    renderPage('/memoire', EMPTY_ANSWERS)
    expect(await screen.findByText(/aucun jour n'est encore archivé/)).toBeTruthy()
    expect(screen.getByText(/L'archivage est fait par l'étape 6/)).toBeTruthy()
    expect(screen.queryByRole('alert')).toBeNull()
  })

  test('a stopped API is explained once, with the command that starts it', async () => {
    renderPage('/memoire', answerUnreachable)
    expect(await screen.findByText(/Impossible de joindre l'API/)).toBeTruthy()
    expect(screen.getAllByRole('alert')).toHaveLength(1)
    expect(screen.getByText('docker compose up -d api')).toBeTruthy()
  })

  test('the page exists in English', async () => {
    localStorage.setItem('veille.language', 'en')
    renderPage('/memoire')
    expect(await screen.findByRole('region', { name: 'Archived sentiment by brand' })).toBeTruthy()
    expect(screen.getByRole('heading', { level: 1, name: 'Archive' })).toBeTruthy()
    expect(screen.getByRole('radio', { name: '3 months' })).toBeTruthy()
    expect(screen.getByText(/Publication texts expire/)).toBeTruthy()
  })
})
