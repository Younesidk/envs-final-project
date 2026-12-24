/** Tests of the texts written by strangers: they must never act on the page. */

import { describe, expect, test } from 'bun:test'
import { screen } from '@testing-library/react'

import { HighlightedText } from '../src/ui/HighlightedText'
import { isSafeLink } from '../src/ui/ExternalLink'
import { PublicationRow } from '../src/ui/PublicationRow'
import { ANALYSED_ITEM, HOSTILE_EXCERPT, ITEM_WAITING_FOR_ANALYSIS } from './fakeAnswers'
import { renderComponent } from './renderPage'

/** Return the highlighted pieces of the page. */
function readMarks(container: HTMLElement): (string | null)[] {
  return [...container.querySelectorAll('mark')].map((mark) => mark.textContent)
}

describe('highlighted text', () => {
  test('a hostile post is shown as plain text', () => {
    const { container } = renderComponent(
      <p>
        <HighlightedText text={HOSTILE_EXCERPT} search="script" />
      </p>,
    )
    expect(container.querySelector('p')?.textContent).toBe(HOSTILE_EXCERPT)
    expect(container.querySelector('p script, p a')).toBeNull()
    expect(readMarks(container)).toEqual(['script', 'script'])
  })

  test('capitals do not matter, and the text keeps its own', () => {
    const text = 'Claude et CLAUDE'
    const { container } = renderComponent(<HighlightedText text={text} search=" claude " />)
    expect(readMarks(container)).toEqual(['Claude', 'CLAUDE'])
  })

  test.each(['(', '3.5', '[a-z', '\\', 'a/b-c'])('the search %p is not a pattern', (search) => {
    const text = `avant ${search} après 345`
    const { container } = renderComponent(<HighlightedText text={text} search={search} />)
    expect(readMarks(container)).toEqual([search])
  })

  test('an empty search marks nothing', () => {
    const { container } = renderComponent(<HighlightedText text="Claude" search="  " />)
    expect(readMarks(container)).toEqual([])
  })
})

describe('publication', () => {
  test('the original is one click away, in a new tab', () => {
    renderComponent(<PublicationRow item={ANALYSED_ITEM} />)
    const link = screen.getByRole('link', { name: /Voir l'original/ })
    expect(link.getAttribute('href')).toBe(ANALYSED_ITEM.url)
    expect(link.getAttribute('rel')).toContain('noopener')
    expect(screen.getByText('Un <b>titre</b>')).toBeTruthy()
  })

  test('an English reader gets its analysis in English', () => {
    localStorage.setItem('veille.language', 'en')
    renderComponent(<PublicationRow item={ANALYSED_ITEM} />)
    expect(screen.getByRole('link', { name: /View original/ })).toBeTruthy()
    expect(screen.getByText(/monitoring · Sentiment: \w+ · Estimated credibility:/)).toBeTruthy()
  })

  test('a dangerous address gives no link', () => {
    renderComponent(<PublicationRow item={ITEM_WAITING_FOR_ANALYSIS} />)
    expect(screen.queryByRole('link')).toBeNull()
    expect(screen.getByText(/pas encore analysée/)).toBeTruthy()
  })

  test.each([
    ['https://example.org', true],
    ['HTTP://example.org', true],
    ['javascript:alert(1)', false],
    ['data:text/html,x', false],
    ['//example.org', false],
  ])('only web addresses are safe: %s', (address, isSafe) => {
    expect(isSafeLink(address)).toBe(isSafe)
  })
})
