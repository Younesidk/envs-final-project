/**
 * The French sentences of a brief, and how each one is said in English.
 *
 * They are written by the backend in `step5_diffuse/brief_sections.py`, and they are listed
 * here in the same order. When a sentence changes there, change it here too.
 */

import { ALERT_SENTENCES } from './alertSentences'
import { countOf, toEnglishList, toEnglishMoment, toEnglishNumber } from './frenchValues'
import {
  MOMENT,
  NUMBER,
  sentence,
  type SentenceTranslation,
  translateWith,
} from './sentenceTranslation'

const TONE =
  `(${NUMBER}) % positive, (${NUMBER}) % neutre, (${NUMBER}) % négative ` +
  `\\((${NUMBER}) publications? analysées?(, trop peu pour conclure)?\\)`

const HEADINGS: readonly SentenceTranslation[] = [
  sentence('La question posée', () => 'The question'),
  sentence("L'essentiel", () => 'Key points'),
  sentence('Part de voix', () => 'Share of voice'),
  sentence('Tonalité', () => 'Sentiment'),
  sentence('Signaux faibles à surveiller', () => 'Weak signals to watch'),
  sentence('Alertes confirmées', () => 'Confirmed alerts'),
  sentence('Sources et limites', () => 'Sources and limitations'),
]

const QUESTION: readonly SentenceTranslation[] = [
  sentence(
    `Période observée : du (${MOMENT}) au (${MOMENT}) \\(heure d'Alger\\)\\.`,
    (start, end) =>
      `Time period: ${toEnglishMoment(start)} to ${toEnglishMoment(end)} (Algiers time).`,
  ),
]

const KEY_POINTS: readonly SentenceTranslation[] = [
  sentence(
    "Aucune publication n'a été collectée sur cette période : cette note ne permet donc " +
      'aucune conclusion\\.',
    () => 'No publications were collected in this period, so this brief supports no conclusions.',
  ),
  sentence(
    'Il faut vérifier que la collecte fonctionne avant de conclure que personne ne parle du ' +
      'sujet\\.',
    () => 'Check that collection is working before concluding that nobody is discussing the topic.',
  ),
  sentence(
    `Publications collectées : (${NUMBER})\\.`,
    (count) => `Publications collected: ${toEnglishNumber(count)}.`,
  ),
  sentence(
    `Marque la plus citée : (.+), avec (${NUMBER}) % des mentions\\.`,
    (brand, percent) =>
      `Most mentioned brand: ${brand}, with ${toEnglishNumber(percent)}% of mentions.`,
  ),
  sentence(
    `Marques les plus citées, à égalité : (.+), avec (${NUMBER}) % des mentions chacune\\.`,
    (brands, percent) =>
      `Most mentioned brands, tied: ${toEnglishList(brands)}, with ` +
      `${toEnglishNumber(percent)}% of mentions each.`,
  ),
  sentence(
    `Tonalité générale : ${TONE}\\.`,
    (...tone) => `Overall sentiment: ${describeTone(...tone)}.`,
  ),
  sentence(
    `Alertes confirmées par un analyste : (${NUMBER}) ; alertes non vérifiées : (${NUMBER})\\.`,
    (confirmed, unchecked) =>
      `Alerts confirmed by an analyst: ${toEnglishNumber(confirmed)}; ` +
      `alerts still to review: ${toEnglishNumber(unchecked)}.`,
  ),
]

const SHARE_OF_VOICE: readonly SentenceTranslation[] = [
  sentence(
    "Aucune marque n'a été mentionnée sur cette période\\.",
    () => 'No brands were mentioned in this period.',
  ),
  sentence(
    `(.+) : (${NUMBER}) % \\((${NUMBER}) mentions?\\)`,
    (brand, percent, count) =>
      `${brand}: ${toEnglishNumber(percent)}% (${countOf(count, 'mention', 'mentions')})`,
  ),
  sentence('Aucune mention : (.+)\\.', (brands) => `No mentions: ${toEnglishList(brands)}.`),
]

const BRAND_TONES: readonly SentenceTranslation[] = [
  sentence(`(.+) : ${TONE}`, (brand, ...tone) => `${brand}: ${describeTone(...tone)}`),
  sentence(
    "La tonalité n'est connue pour aucune marque sur cette période\\.",
    () => 'No sentiment data is available for any brand in this period.',
  ),
]

const WEAK_SIGNALS: readonly SentenceTranslation[] = [
  sentence(
    "Aucun terme en hausse n'a été repéré sur cette période\\.",
    () => 'No rising terms were detected in this period.',
  ),
  sentence(
    `Hausses détectées automatiquement le (${MOMENT}), à interpréter par un humain :`,
    (moment) =>
      `Rises detected automatically on ${toEnglishMoment(moment)}, for a human to interpret:`,
  ),
  sentence(
    `« (.+) » : (${NUMBER}) auteurs? ou articles?, contre moins de 1 d'habitude`,
    (term, count) =>
      `"${term}": ${countOf(count, 'author or article', 'authors or articles')}, ` +
      'up from fewer than 1 normally',
  ),
  sentence(
    `« (.+) » : (${NUMBER}) auteurs? ou articles?, contre (${NUMBER}) d'habitude ` +
      `\\(× (${NUMBER})\\)`,
    (term, count, usualCount, ratio) =>
      `"${term}": ${countOf(count, 'author or article', 'authors or articles')}, ` +
      `up from the usual ${toEnglishNumber(usualCount)} (× ${toEnglishNumber(ratio)})`,
  ),
]

const ALERTS: readonly SentenceTranslation[] = [
  sentence(
    "Aucune alerte n'a été confirmée sur cette période\\.",
    () => 'No alerts were confirmed in this period.',
  ),
  sentence(
    `Non détaillé ici : (${NUMBER}) autres? alertes? confirmées?\\.`,
    (count) =>
      `Not detailed here: ${countOf(count, 'more confirmed alert', 'more confirmed alerts')}.`,
  ),
  sentence(
    "1 alerte non vérifiée attend l'avis d'un analyste : ce n'est pas un fait établi\\.",
    () => '1 alert is still waiting for an analyst to review it: it is not an established fact.',
  ),
  sentence(
    `(${NUMBER}) alertes non vérifiées attendent l'avis d'un analyste : ce ne sont pas des ` +
      'faits établis\\.',
    (count) =>
      `${toEnglishNumber(count)} alerts are still waiting for an analyst to review them: ` +
      'they are not established facts.',
  ),
  ...ALERT_SENTENCES,
  translateAlertWithNote,
]

const LIMITATIONS: readonly SentenceTranslation[] = [
  sentence(
    `Sources formelles : (${NUMBER}) articles? de presse\\. Sources informelles : ` +
      `(${NUMBER}) messages? publics? sur (.+)\\. ` +
      'Ce réseau ne représente pas toute la population\\.',
    (articles, posts, network) =>
      `Formal sources: ${countOf(articles, 'press article', 'press articles')}. ` +
      `Informal sources: ${countOf(posts, 'public post', 'public posts')} on ${network}. ` +
      'This network does not represent the whole population.',
  ),
  sentence(
    `Tonalité encore inconnue : (${NUMBER}) publications?\\.`,
    (count) => `Sentiment not yet known: ${countOf(count, 'publication', 'publications')}.`,
  ),
  sentence(
    'La tonalité est attribuée automatiquement : elle peut se tromper, par exemple devant ' +
      "l'ironie\\.",
    () => 'Sentiment is assigned automatically and can be wrong, for example with irony.',
  ),
  sentence(
    `Crédibilité moyenne : (${NUMBER}) sur 100\\. Cette note est une estimation calculée par ` +
      'des règles simples, pas un fait établi\\.',
    (mark) =>
      `Average credibility: ${toEnglishNumber(mark)} out of 100. This score is an estimate ` +
      'based on simple rules, not an established fact.',
  ),
  sentence(
    'Les outils collectent, les humains décident\\.',
    () => 'Tools collect, humans decide.',
  ),
]

/** All the sentences of a brief that do not depend on the watch sheet. */
export const BRIEF_SENTENCES: readonly SentenceTranslation[] = [
  ...HEADINGS,
  ...QUESTION,
  ...KEY_POINTS,
  // Before the share of voice: its pattern is longer, so it must have the first try.
  ...BRAND_TONES,
  ...SHARE_OF_VOICE,
  ...WEAK_SIGNALS,
  ...ALERTS,
  ...LIMITATIONS,
]

/** Write the three parts of a tone, with the warning of the backend about small samples. */
function describeTone(...parts: string[]): string {
  const [positive, neutral, negative, count, smallSampleWarning] = parts.map((part) => part ?? '')
  const warning = smallSampleWarning ? ', too few to draw conclusions' : ''
  return (
    `${positive}% positive, ${neutral}% neutral, ${negative}% negative ` +
    `(${countOf(count ?? '', 'publication analysed', 'publications analysed')}${warning})`
  )
}

/** A confirmed alert may end with the note of the analyst, which stays as they typed it. */
function translateAlertWithNote(frenchSentence: string): string | null {
  const parts = /^(.+?) Note de l'analyste : « (.+) »$/s.exec(frenchSentence)
  if (parts === null) return null
  const [, frenchMessage = '', note = ''] = parts
  const message = translateWith(ALERT_SENTENCES, frenchMessage)
  return message && `${message} Analyst's note: "${note}"`
}
