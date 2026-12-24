/** Tests of the page of the reply network: the places, the reader's choice, the slider. */

import { describe, expect, test } from 'bun:test'
import { act, fireEvent, screen, waitFor, within } from '@testing-library/react'

import type { ReplyGraphView } from '../src/api/types'
import { drawArc } from '../src/pages/reply-network/arcShape'
import { type PlacedAuthor, placeAuthors } from '../src/pages/reply-network/networkLayout'
import { createRadiusScale } from '../src/pages/reply-network/networkMeasures'
import { countHiddenReplies, findNamedAuthors } from '../src/pages/reply-network/replyGraph'
import { EMPTY_ANSWERS, type FakeAnswers, FULL_ANSWERS } from './fakeAnswers'
import { answerUnreachable, type SentRequest } from './fakeApi'
import { renderPage } from './renderPage'

const SMALL_GRAPH = FULL_ANSWERS['/graph']
const MOST_ANSWERED = 'Auteur aaaaaa\u00a0: 2 réponses reçues, 0 réponse envoyée'

/** One author answered by 23 others, then pairs of authors: like the real data. */
function buildLargeGraph(): ReplyGraphView {
  const pairs = Array.from({ length: 38 }, (_, position) => [`p${position}`, `q${position}`])
  const replies = Array.from({ length: 23 }, (_, position) => [`fan${position}`, 'hub'])
  const arcs = [...replies, ...pairs].map(([source, target]) => ({
    source,
    target,
    reply_count: 1,
  }))
  const codes = [...new Set(arcs.flatMap((arc) => [arc.source, arc.target]))]
  const nodes = codes.map((code) => ({
    author_code: code,
    replies_received: arcs.filter((arc) => arc.target === code).length,
    replies_sent: arcs.filter((arc) => arc.source === code).length,
  }))
  return { order_n: 1316, size_m: 900, nodes, arcs }
}

function measureDistance(first: PlacedAuthor, second: PlacedAuthor): number {
  return Math.hypot(first.x - second.x, first.y - second.y)
}

function listAskedCounts(requests: readonly SentRequest[]): string[] {
  const graphRequests = requests.filter(({ route }) => route === '/graph')
  return graphRequests.map(({ parameters }) => parameters.maximum_nodes)
}

/** Wait for the points of the drawing. The list of periods has options too. */
async function findPoints(): Promise<HTMLElement[]> {
  const authors = await screen.findByRole('listbox', { name: 'Auteurs du réseau' })
  return within(authors).getAllByRole('option')
}

describe('places of the authors', () => {
  test.each([358, 1096])('on %i pixels, points are in the frame and separate', (width) => {
    const { authorOf, height } = placeAuthors(buildLargeGraph(), width)
    const authors = [...authorOf.values()]
    expect(authors).toHaveLength(100)

    for (const [position, author] of authors.entries()) {
      expect(author.x - author.radius).toBeGreaterThanOrEqual(0)
      expect(author.x + author.radius).toBeLessThanOrEqual(width)
      expect(author.y - author.radius).toBeGreaterThanOrEqual(0)
      expect(author.y + author.radius).toBeLessThanOrEqual(height)
      for (const other of authors.slice(position + 1)) {
        expect(measureDistance(author, other)).toBeGreaterThan(author.radius + other.radius)
      }
    }
  })

  test('there is always room for the head of an arrow', () => {
    const { arcs } = placeAuthors(buildLargeGraph(), 358)
    for (const { source, target } of arcs) {
      const room = measureDistance(source, target) - source.radius - target.radius
      expect(room).toBeGreaterThan(12)
    }
  })

  test('the same graph gives the same drawing, whatever the order of the answer', () => {
    const graph = buildLargeGraph()
    const reversedGraph = {
      ...graph,
      nodes: graph.nodes.toReversed(),
      arcs: graph.arcs.toReversed(),
    }
    const first = placeAuthors(graph, 700).authorOf.get('hub')
    expect(placeAuthors(reversedGraph, 700).authorOf.get('hub')).toEqual(first)
  })

  test('a graph without anybody has no place to give', () => {
    expect(placeAuthors(EMPTY_ANSWERS['/graph'], 700).authorOf.size).toBe(0)
  })
})

describe('shapes', () => {
  test('the area of a point follows the number of replies', () => {
    const radiusOf = createRadiusScale(16, 1000)
    expect(radiusOf(16) / radiusOf(4)).toBeCloseTo(2)
    expect(radiusOf(0)).toBeLessThan(radiusOf(1))
  })

  test('an arrow ends at the edge of its target', () => {
    const base = { repliesReceived: 1, repliesSent: 1, y: 0 }
    const source = { ...base, code: 'a', x: 0, radius: 4 }
    // The middle of the two authors is inside the large point.
    const target = { ...base, code: 'b', x: 60, radius: 32 }
    expect(drawArc(source, target, false)).toEqual({
      line: 'M6.0 0.0Q12.0 0.0 18.0 0.0',
      arrowHead: 'M26.0 0.0L18.0 -3.5L18.0 3.5Z',
    })
  })
})

describe('questions about the graph', () => {
  test('five authors at most are named, and never one without a reply', () => {
    expect(findNamedAuthors(buildLargeGraph().nodes).size).toBe(5)
    expect([...findNamedAuthors(SMALL_GRAPH.nodes)]).toEqual(['aaaaaaaa1'])
  })

  test('replies from authors who are not drawn are counted', () => {
    const [mostAnswered] = SMALL_GRAPH.nodes
    expect(countHiddenReplies(SMALL_GRAPH, { ...mostAnswered, replies_received: 7 })).toBe(4)
  })
})

describe('reply network page', () => {
  test('the three measures of the graph are shown', async () => {
    renderPage('/reseau')
    const order = await screen.findByText('Ordre : n = |V|')
    expect(order.nextElementSibling?.textContent).toBe('3auteurs')
    expect(screen.getByText('Taille : m = |E|').nextElementSibling?.textContent).toBe('2arcs')
    const received = screen.getByText(/Réponses reçues par l'auteur/)
    expect(received.textContent).toContain('aaaaaa')
    expect(received.nextElementSibling?.textContent).toStartWith('2')
    expect(screen.getByText(/jamais par leur nom/)).toBeTruthy()
  })

  test('a partial drawing says it', async () => {
    const answers: FakeAnswers = { ...FULL_ANSWERS, '/graph': buildLargeGraph() }
    renderPage('/reseau', answers)
    expect(
      await screen.findByText(/^100 auteurs dessinés sur 1\s316, ceux des plus grandes/),
    ).toBeTruthy()
  })

  test('the keyboard goes from author to author, and Escape shows everybody again', async () => {
    const { user } = renderPage('/reseau')
    const [firstPoint] = await findPoints()
    expect(firstPoint.getAttribute('aria-label')).toBe(MOST_ANSWERED)
    // One stop for the Tab key, whatever the number of authors.
    expect(document.querySelectorAll('[role=option][tabindex="0"]')).toHaveLength(1)

    act(() => firstPoint.focus())
    expect(firstPoint.getAttribute('aria-selected')).toBe('true')
    await user.keyboard('{ArrowRight}')
    expect(document.activeElement?.getAttribute('aria-label')).toStartWith('Auteur bbbbbb')
    expect(screen.getByText(/Réponses envoyées/).textContent).toEndWith('2')

    await user.keyboard('{Escape}')
    expect(screen.getByText(/^Choisissez un point/)).toBeTruthy()
  })

  test('the mouse fades the authors who are not in the exchange', async () => {
    renderPage('/reseau')
    const points = await findPoints()
    const isFaded = (point: HTMLElement) => point.getAttribute('class')?.includes('opacity-20')

    fireEvent.pointerEnter(points[1])
    expect(points.map(isFaded)).toEqual([false, false, true])
    fireEvent.pointerLeave(points[1])
    expect(points.map(isFaded)).toEqual([false, false, false])
  })

  test('moving the slider sends one request, and the choice is remembered', async () => {
    const { requests } = renderPage('/reseau')
    const slider = await screen.findByRole('slider')
    await waitFor(() => expect(listAskedCounts(requests)).toEqual(['40']))

    for (const value of ['50', '60', '70']) fireEvent.change(slider, { target: { value } })
    expect(screen.getByText('70')).toBeTruthy()
    await waitFor(() => expect(listAskedCounts(requests)).toEqual(['40', '70']))
    expect(sessionStorage.getItem('veille.maximum-authors')).toBe('70')
  })

  test('the table lists the authors, the most answered first', async () => {
    const { user } = renderPage('/reseau')
    await user.click(await screen.findByRole('button', { name: 'Voir les chiffres' }))
    const [header, ...rows] = within(screen.getByRole('table')).getAllByRole('row')
    expect(header.textContent).toBe('AuteurRéponses reçuesRéponses envoyées')
    expect(rows.map((row) => row.textContent)).toEqual(['aaaaaa20', 'bbbbbb02', 'cccccc01'])
  })

  test('a period without a reply is explained, and the slider stays', async () => {
    renderPage('/reseau', EMPTY_ANSWERS)
    expect(await screen.findByText(/Aucune réponse entre auteurs n'a été collectée/)).toBeTruthy()
    expect(screen.getByRole('slider')).toBeTruthy()
  })

  test('a stopped API is explained', async () => {
    renderPage('/reseau', answerUnreachable)
    expect(await screen.findByText(/Impossible de joindre l'API/)).toBeTruthy()
  })

  test('the page exists in English', async () => {
    localStorage.setItem('veille.language', 'en')
    renderPage('/reseau')
    expect(await screen.findByText('Order: n = |V|')).toBeTruthy()
    expect(screen.getByText('directed graph')).toBeTruthy()
    expect(screen.getByText(/^3 of 3 authors displayed\. The larger the point/)).toBeTruthy()
    expect(screen.getByText(/never by name/)).toBeTruthy()
  })
})
