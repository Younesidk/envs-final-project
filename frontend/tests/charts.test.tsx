/** Tests of the charts: what they show, with the mouse, the keyboard and in words. */

import { describe, expect, test } from 'bun:test'
import { screen, waitFor } from '@testing-library/react'

import type { TimelinePoint } from '../src/api/types'
import { ChartFrame } from '../src/charts/ChartFrame'
import { MentionsTimeline } from '../src/charts/timeline/MentionsTimeline'
import { buildTimelineSlices } from '../src/charts/timeline/timelineSlices'
import { chooseTimeMarks } from '../src/charts/timeline/timeMarks'
import { ToneBars } from '../src/charts/ToneBars'
import { FULL_ANSWERS } from './fakeAnswers'
import { renderComponent } from './renderPage'

const PERIOD = { periodEnd: new Date('2026-12-24T16:05:00Z'), periodHours: 24, sliceMinutes: 60 }
const POINTS: TimelinePoint[] = [
  { slice_start: '2026-12-24T15:00:00Z', brand: 'ChatGPT', mention_count: 70 },
  { slice_start: '2026-12-24T15:00:00Z', brand: 'Claude', mention_count: 5 },
]

/** Draw the timeline, and wait for the brands of the watch sheet. */
async function renderTimeline(points = POINTS, period = PERIOD) {
  const view = renderComponent(<MentionsTimeline points={points} {...period} />)
  await screen.findByRole('button', { name: 'ChatGPT' })
  return { ...view, slider: screen.getByRole('slider') }
}

/** Return the numbers on the vertical axis. */
function readVerticalAxis(container: HTMLElement): string[] {
  const texts = [...container.querySelectorAll('svg text[text-anchor=end]')]
  return texts.map((text) => text.textContent ?? '')
}

describe('slices of the timeline', () => {
  test('hours without any mention stay visible', () => {
    const slices = buildTimelineSlices(POINTS, PERIOD)
    // From 16:00 the day before to 16:00 today, both included.
    expect(slices).toHaveLength(25)
    expect(slices.filter((slice) => slice.mentionsOf.size > 0)).toHaveLength(1)
  })

  test('two rows of the same brand and day are added up', () => {
    const point = { slice_start: '2026-12-24T00:00:00Z', brand: 'Claude', mention_count: 10 }
    const slices = buildTimelineSlices([point, point], { ...PERIOD, sliceMinutes: 1440 })
    expect(slices.at(-1)?.mentionsOf.get('Claude')).toBe(20)
  })

  test('a phone gets fewer time marks than a large screen', () => {
    const slices = buildTimelineSlices([], PERIOD)
    const phoneMarks = chooseTimeMarks(slices, 60, 300)
    expect(phoneMarks.length).toBeLessThan(chooseTimeMarks(slices, 60, 1000).length)
    expect(phoneMarks.map((mark) => mark.label)).toEqual(['18:00', '00:00', '06:00', '12:00'])
    // The day is written once, then only when it changes.
    const dayLabels = phoneMarks.map((mark) => mark.dayLabel)
    expect(dayLabels).toEqual(['23/12', '24/12', undefined, undefined])
  })
})

describe('timeline', () => {
  test('the arrows go through the slices, and each one is said in words', async () => {
    const { user, slider } = await renderTimeline()
    await user.tab()
    await user.tab()
    await user.tab()
    expect(document.activeElement).toBe(slider)
    expect(slider.getAttribute('aria-valuetext')).toContain('17:00 – 18:00')
    expect(slider.getAttribute('aria-valuetext')).toContain('aucune mention')

    await user.keyboard('{ArrowLeft}')
    expect(slider.getAttribute('aria-valuetext')).toContain('16:00 – 17:00')
    expect(slider.getAttribute('aria-valuetext')).toContain('ChatGPT 70, Claude 5')
    expect(screen.getByText('75')).toBeTruthy()
  })

  test('hiding a brand adapts the vertical axis', async () => {
    const { user, container } = await renderTimeline()
    expect(readVerticalAxis(container)).toContain('80')

    const button = screen.getByRole('button', { name: 'ChatGPT' })
    await user.click(button)
    expect(button.getAttribute('aria-pressed')).toBe('false')
    expect(Math.max(...readVerticalAxis(container).map(Number))).toBeLessThan(10)
  })

  test('a slice of a whole day has no hour', async () => {
    const { slider } = await renderTimeline([], { ...PERIOD, sliceMinutes: 1440 })
    expect(slider.getAttribute('aria-valuetext')).toStartWith('24/12/2026\u00a0:')
  })

  test('a period without data is still drawn', async () => {
    const { container } = await renderTimeline([])
    expect(readVerticalAxis(container)).toEqual(['0', '1'])
  })
})

describe('other charts', () => {
  test('a brand without analysed publications is not shown as 0 %', async () => {
    renderComponent(<ToneBars brandTones={FULL_ANSWERS['/mentions/tone']} />)
    expect(screen.getByText('Non analysée')).toBeTruthy()
    expect(screen.getByRole('img', { name: /ChatGPT\s: Négative 20,0\s%/ })).toBeTruthy()
  })

  test('a button replaces the drawing by its numbers', async () => {
    const { user } = renderComponent(
      <ChartFrame
        title="Part de voix"
        explanation="Une phrase."
        table={{
          fileName: 'part-de-voix',
          rows: FULL_ANSWERS['/mentions/share-of-voice'],
          columns: [{ header: 'Marque', type: 'text', readValue: (share) => share.brand }],
        }}
      >
        <p>Le dessin</p>
      </ChartFrame>,
    )
    await user.click(screen.getByRole('button', { name: 'Voir les chiffres' }))
    expect(screen.getByRole('table')).toBeTruthy()
    expect(screen.queryByText('Le dessin')).toBeNull()

    await user.click(screen.getByRole('button', { name: 'Voir le graphique' }))
    await waitFor(() => expect(screen.getByText('Le dessin')).toBeTruthy())
  })
})
