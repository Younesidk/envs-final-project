/** Tests of the writing of numbers and dates. */

import { describe, expect, test } from 'bun:test'

import {
  formatCount,
  formatDateTime,
  formatDay,
  formatElapsedTime,
  formatNumber,
  formatPercent,
  preventBadLineBreaks,
  shareInPercent,
} from '../src/language/formatting'

const MINUTE = 60_000
const HOUR = 60 * MINUTE
const DAY = 24 * HOUR

describe('numbers', () => {
  test('thousands are separated by a space that never breaks in French', () => {
    expect(formatNumber(1234567, 'fr')).toBe('1\u00a0234\u00a0567')
  })

  test('decimals are written after a comma in French', () => {
    expect(formatNumber(1234.56, 'fr', 1)).toBe('1\u00a0234,6')
  })

  test('English uses a comma for thousands and a point for decimals', () => {
    expect(formatNumber(1234.56, 'en', 1)).toBe('1,234.6')
  })

  test('a percentage has a comma and a space in French', () => {
    expect(formatPercent(12.5, 'fr')).toBe('12,5\u00a0%')
    expect(formatPercent(12.5, 'en')).toBe('12.5%')
  })

  test.each([
    [0, '0 source'],
    [1, '1 source'],
    [2, '2 sources'],
  ])('zero and one are singular in French: %p', (count, expected) => {
    expect(formatCount(count, 'source', 'sources', 'fr')).toBe(expected)
  })

  test('zero is plural in English', () => {
    expect(formatCount(0, 'source', 'sources', 'en')).toBe('0 sources')
  })

  test('a share of nothing is zero', () => {
    expect(shareInPercent(3, 0)).toBe(0)
  })
})

describe('texts', () => {
  test('a question mark never starts a line', () => {
    expect(preventBadLineBreaks('Pourquoi ?')).toBe('Pourquoi\u00a0?')
  })

  test('French quotation marks stay attached to their word', () => {
    expect(preventBadLineBreaks('Le terme « panne »')).toBe('Le terme «\u00a0panne\u00a0»')
  })

  test.each([
    ['48,9 % des mentions', '48,9\u00a0% des mentions'],
    ['à 18 h 19, heure', 'à 18\u00a0h\u00a019, heure'],
    ['(× 5,5)', '(×\u00a05,5)'],
    ['0 € par mois', '0\u00a0€ par mois'],
  ])('a number stays with its unit: %s', (text, expected) => {
    expect(preventBadLineBreaks(text)).toBe(expected)
  })

  test('a thin space of the API, absent from our font, becomes a visible one', () => {
    expect(preventBadLineBreaks('1\u202f784 publications')).toBe('1\u00a0784 publications')
  })
})

describe('dates', () => {
  test('a UTC time is shown in the time of Algiers', () => {
    expect(formatDateTime('2026-12-24T16:05:00Z', 'fr')).toBe('24/12/2026 à 17:05')
    expect(formatDateTime('2026-12-24T16:05:00Z', 'en')).toBe('24/12/2026 at 17:05')
  })

  test('a time without time zone is read as UTC', () => {
    expect(formatDateTime('2026-12-24T16:05:00', 'fr')).toBe('24/12/2026 à 17:05')
  })

  test('a time with microseconds and an offset is understood', () => {
    expect(formatDateTime('2026-12-24T16:05:00.123456+00:00', 'fr')).toBe('24/12/2026 à 17:05')
  })

  test('midnight is written 00:00', () => {
    expect(formatDateTime('2026-12-24T23:00:00Z', 'fr')).toBe('25/12/2026 à 00:00')
  })

  test('a day is written day first', () => {
    expect(formatDay('2026-12-04')).toBe('04/12/2026')
  })

  test.each([
    [20_000, "à l'instant", 'just now'],
    [5 * MINUTE + 10_000, 'il y a 5 min', '5 min ago'],
    [3 * HOUR + 10 * MINUTE, 'il y a 3 h', '3 h ago'],
    [DAY + 2 * HOUR, 'il y a 1 jour', '1 day ago'],
    [2 * DAY + HOUR, 'il y a 2 jours', '2 days ago'],
  ])('elapsed time uses the largest unit: %p ms', (elapsed, french, english) => {
    const now = new Date('2026-12-24T16:05:00Z')
    const moment = new Date(now.getTime() - elapsed)
    expect(formatElapsedTime(moment, 'fr', now)).toBe(french)
    expect(formatElapsedTime(moment, 'en', now)).toBe(english)
  })
})
