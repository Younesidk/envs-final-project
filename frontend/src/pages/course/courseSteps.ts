/**
 * The six steps of the *processus de veille*, and how the app applies each one.
 *
 * Course: Chapter 2, §3. In English, the French name of a course term follows it, so that
 * the reader can find it in the course of Pr Nacer. It stands between asterisks:
 * `CourseText` sets it apart.
 */

import type { BilingualText } from '../../language/LanguageProvider'

/** One step of the process: what the course says, and what the app does. */
export interface CourseStep {
  name: BilingualText
  /** What the content has become after this step. */
  result: BilingualText
  concepts: BilingualText
  application: BilingualText
}

/** In the order of the course: the first one is step 1. */
export const COURSE_STEPS: readonly CourseStep[] = [
  {
    name: ['Définir les besoins', 'Define needs'],
    result: ['Une question', 'A question'],
    concepts: [
      'Plan de recherche, types de veille, niveau « proactif » de Jain (1984)',
      'Research plan (*plan de recherche*), monitoring types (*types de veille*), ' +
        "Jain's “proactive” level (1984)",
    ],
    application: [
      'Une fiche de veille : décideur, question, marques, mots-clés, seuils. Elle pilote ' +
        'toutes les autres étapes.',
      'A monitoring plan: decision-maker, question, brands, keywords, thresholds. It drives ' +
        'all the other steps.',
    ],
  },
  {
    name: ['Collecter les informations', 'Collect information'],
    result: ['Des données', 'Data'],
    concepts: [
      'Sources externes, formelles et informelles, information blanche',
      'External sources, formal and informal, open information (*information blanche*)',
    ],
    application: [
      'Le flux public de Bluesky et des fils RSS de presse, reçus en continu.',
      "Bluesky's public stream and press RSS feeds, received continuously.",
    ],
  },
  {
    name: ['Regrouper les informations', 'Organise information'],
    result: ['Des informations', 'Information'],
    concepts: [
      "Curation, lutte contre la surcharge d'informations",
      "Curation, reducing information overload (*surcharge d'informations*)",
    ],
    application: [
      'Suppression du hors-sujet, des doublons et du spam, puis classement par marque, type ' +
        'de veille et type de source.',
      'Off-topic content, duplicates and spam are removed, then the rest is sorted by brand, ' +
        'monitoring type and source type.',
    ],
  },
  {
    name: ['Analyser les informations', 'Analyse information'],
    result: ['Des connaissances', 'Knowledge'],
    concepts: [
      'Vérifier les sources, e-réputation, signaux faibles, graphe orienté',
      'Source checking, online reputation (*e-réputation*), weak signals ' +
        '(*signaux faibles*), directed graph (*graphe orienté*)',
    ],
    application: [
      'Notes de crédibilité, part de voix, tonalité, termes en hausse et réseau des réponses.',
      'Credibility scores, share of voice, sentiment, rising terms and reply network.',
    ],
  },
  {
    name: ["Diffuser l'information", 'Share information'],
    result: ['Des résultats', 'Results'],
    concepts: [
      'Formes électronique et papier, visualisation, distillation, chronologie',
      'Electronic and paper formats, visualisation, distillation, chronology',
    ],
    application: [
      'Ces pages, les alertes à vérifier et une note de synthèse en PDF.',
      'These pages, the alerts to review and a summary brief as a PDF.',
    ],
  },
  {
    name: ["Stocker l'information", 'Store information'],
    result: ['Une mémoire', 'An archive'],
    concepts: [
      'Résultats utiles à une veille future, étapes itératives',
      'Results useful for future monitoring, iterative steps',
    ],
    application: [
      'Indicateurs quotidiens archivés, décisions gardées, textes supprimés après expiration.',
      'Daily indicators archived, decisions kept, texts deleted on expiry.',
    ],
  },
]
