/**
 * Tests of the English version of the backend's sentences.
 *
 * The French sentences were written by the real backend functions, not by hand.
 */

import { describe, expect, test } from 'bun:test'

import { translateBackendText } from '../src/language/backendText/translateBackendText'
import { WATCH_SHEET } from './fakeAnswers'

/** The space that the backend puts between thousands. */
const THIN_SPACE = '\u202f'

function translate(frenchText: string): string | null {
  return translateBackendText(frenchText, WATCH_SHEET)
}

describe('alerts and suggestions', () => {
  test.each([
    [
      "« panne » est employé par 8 auteurs ou articles différents au cours de la dernière heure, contre moins de 1 d'habitude.",
      '"panne" was used by 8 different authors or articles in the last hour, up from fewer than 1 normally.',
    ],
    [
      "« panne » est employé par 12 auteurs ou articles différents au cours des 3 dernières heures, contre 3,2 d'habitude (× 3,7).",
      '"panne" was used by 12 different authors or articles in the last 3 hours, up from the usual 3.2 (× 3.7).',
    ],
    [
      'Claude : 9 publications négatives sur 12 analysées au cours des 45 dernières minutes, soit 75 %.',
      'Claude: 9 of the 12 publications analysed in the last 45 minutes were negative (75%).',
    ],
    [
      "Signal confirmé par un analyste : ce terme mérite d'être suivi dans la fiche de veille.",
      'Confirmed by an analyst: this term is worth adding to the monitoring plan.',
    ],
  ])('%s', (french, english) => {
    expect(translate(french)).toBe(english)
  })

  test('the reason typed by the analyst keeps its language and its lines', () => {
    const french =
      "Alerte rejetée par un analyste : ce terme ne déclenche plus d'alerte. " +
      'Motif : Une blague.\nRien de grave'
    expect(translate(french)).toBe(
      'Rejected by an analyst: this term no longer raises alerts. ' +
        'Reason: Une blague.\nRien de grave',
    )
  })
})

describe('briefs', () => {
  test.each([
    ["L'essentiel", 'Key points'],
    [
      "Période observée : du 23/12/2026 à 14 h 05 au 24/12/2026 à 14 h 05 (heure d'Alger).",
      'Time period: 23/12/2026 at 14:05 to 24/12/2026 at 14:05 (Algiers time).',
    ],
    [`Publications collectées : 12${THIN_SPACE}345.`, 'Publications collected: 12,345.'],
    [
      'Marques les plus citées, à égalité : ChatGPT, Claude et Grok, avec 33,3 % des mentions chacune.',
      'Most mentioned brands, tied: ChatGPT, Claude and Grok, with 33.3% of mentions each.',
    ],
    ['ChatGPT : 100,0 % (1 mention)', 'ChatGPT: 100.0% (1 mention)'],
    [
      'Claude : 71 % positive, 0 % neutre, 29 % négative (7 publications analysées, trop peu pour conclure)',
      'Claude: 71% positive, 0% neutral, 29% negative (7 publications analysed, too few to draw conclusions)',
    ],
    [
      "« panne » : 1 auteur ou article, contre moins de 1 d'habitude",
      '"panne": 1 author or article, up from fewer than 1 normally',
    ],
    ['Non détaillé ici : 1 autre alerte confirmée.', 'Not detailed here: 1 more confirmed alert.'],
  ])('%s', (french, english) => {
    expect(translate(french)).toBe(english)
  })

  test('a confirmed alert keeps the note of the analyst as it was typed', () => {
    const french =
      'Claude : 9 publications négatives sur 12 analysées au cours de la dernière heure, ' +
      "soit 75 %. Note de l'analyste : « Vrai signal : à suivre. »"
    expect(translate(french)).toBe(
      'Claude: 9 of the 12 publications analysed in the last hour were negative (75%). ' +
        'Analyst\'s note: "Vrai signal : à suivre."',
    )
  })

  test('the title, the question and the decision-maker come from the watch sheet', () => {
    const title = `${WATCH_SHEET.title} : note de synthèse du 24/12/2026`
    expect(translate(title)).toBe('AI assistant monitoring: summary brief, 24/12/2026')
    expect(translate(WATCH_SHEET.question)).toBe('Which assistants are gaining public trust?')
    expect(translate(`Destinataire : ${WATCH_SHEET.decision_maker}.`)).toBe(
      'Prepared for: Product leadership.',
    )
  })
})

describe('texts without a known English version', () => {
  test('an unknown sentence gives null, so that it is shown in French', () => {
    expect(translate('Une phrase que personne ne connaît.')).toBeNull()
  })

  test('a watch sheet without English texts gives null', () => {
    const frenchSheet = { ...WATCH_SHEET, english: null }
    expect(translateBackendText(WATCH_SHEET.question, frenchSheet)).toBeNull()
  })
})
