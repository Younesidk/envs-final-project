/**
 * The pages of the app, grouped by step of the course (Chapter 2, §3).
 *
 * The menu follows the *processus de veille*, so the audience always sees where we are in
 * it. `routes.tsx` links each address to its page.
 */

import type { BilingualText } from '../language/LanguageProvider'

/** The addresses. They are the same in both languages, so a link always works. */
export const PATHS = {
  overview: '/',
  publications: '/publications',
  weakSignals: '/signaux-faibles',
  sources: '/sources',
  replyNetwork: '/reseau',
  alerts: '/alertes',
  brief: '/note-de-synthese',
  memory: '/memoire',
  course: '/cours',
} as const

export interface MenuPage {
  name: BilingualText
  path: string
}

export interface MenuGroup {
  /** What stands on the line of the process: "1", or "2–3" for two steps together. */
  stepNumber: string
  /** Said before the name by screen readers: "Étape 1 :". */
  stepPrefix: BilingualText
  name: BilingualText
  pages: readonly MenuPage[]
}

/** The six steps of the process. After the last one, it starts again at the first. */
export const PROCESS_STEPS: readonly MenuGroup[] = [
  {
    stepNumber: '1',
    stepPrefix: ['Étape 1 :', 'Step 1:'],
    name: ['définir les besoins', 'define needs'],
    pages: [{ name: ["Vue d'ensemble", 'Overview'], path: PATHS.overview }],
  },
  {
    stepNumber: '2–3',
    stepPrefix: ['Étapes 2 et 3 :', 'Steps 2 and 3:'],
    name: ['collecter, regrouper', 'collect, organise'],
    pages: [{ name: ['Publications', 'Publications'], path: PATHS.publications }],
  },
  {
    stepNumber: '4',
    stepPrefix: ['Étape 4 :', 'Step 4:'],
    name: ['analyser', 'analyse'],
    pages: [
      { name: ['Signaux faibles', 'Weak signals'], path: PATHS.weakSignals },
      { name: ['Sources', 'Source credibility'], path: PATHS.sources },
      { name: ['Réseau', 'Reply network'], path: PATHS.replyNetwork },
    ],
  },
  {
    stepNumber: '5',
    stepPrefix: ['Étape 5 :', 'Step 5:'],
    name: ['diffuser', 'share'],
    pages: [
      { name: ['Alertes', 'Alerts'], path: PATHS.alerts },
      { name: ['Note de synthèse', 'Summary brief'], path: PATHS.brief },
    ],
  },
  {
    stepNumber: '6',
    stepPrefix: ['Étape 6 :', 'Step 6:'],
    name: ['stocker', 'store'],
    pages: [{ name: ['Mémoire', 'Archive'], path: PATHS.memory }],
  },
]

/** The page about the process itself. It is not one of its steps. */
export const COURSE_PAGE: MenuPage = {
  name: ["Le cours dans l'application", 'Course concepts'],
  path: PATHS.course,
}
