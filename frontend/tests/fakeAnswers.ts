/**
 * Two sets of answers of a fake API: one with data, one with nothing.
 *
 * Every page must survive both. TypeScript checks that they have the shapes of
 * `src/api/types.ts`. `renderPage.tsx` gives them to the app.
 */

import type {
  AlertView,
  BrandToneView,
  BriefView,
  DailyIndicatorView,
  ItemPageView,
  ItemView,
  OverviewView,
  RefinementView,
  ReplyGraphView,
  ShareOfVoiceView,
  SourceCredibilityView,
  TermTrendView,
  TimelinePoint,
  WatchSheetView,
  WatchTypeCountView,
} from '../src/api/types'

/** What each route answers, without the `/api` in front. */
export interface FakeAnswers {
  '/watch-sheet': WatchSheetView
  '/mentions/overview': OverviewView
  '/mentions/timeline': TimelinePoint[]
  '/mentions/share-of-voice': ShareOfVoiceView[]
  '/mentions/tone': BrandToneView[]
  '/mentions/watch-types': WatchTypeCountView[]
  '/mentions/history': DailyIndicatorView[]
  '/items': ItemPageView
  '/sources/credibility': SourceCredibilityView[]
  '/trends': TermTrendView[]
  '/graph': ReplyGraphView
  '/alerts': AlertView[]
  '/refinements': RefinementView[]
  '/briefs': BriefView[]
}

const MILLISECONDS_PER_HOUR = 3_600_000
const NOW = new Date().toISOString()
const ONE_HOUR_AGO = new Date(Date.now() - MILLISECONDS_PER_HOUR).toISOString()
const TODAY = NOW.slice(0, 10)

export const WATCH_SHEET: WatchSheetView = {
  title: 'Veille sur les assistants IA',
  decision_maker: 'Direction produit',
  question: 'Quels assistants gagnent la confiance du public ?',
  budget: '0 €',
  scope: 'Données publiques',
  english: {
    title: 'AI assistant monitoring',
    decision_maker: 'Product leadership',
    question: 'Which assistants are gaining public trust?',
    budget: '€0',
    scope: 'Public data',
  },
  brands: ['ChatGPT', 'Claude'],
  watch_types: ['technologique', 'sociétale'],
  sources: [{ name: 'Bluesky', source_type: 'informal', reliability: 2, reputation: 2 }],
}

/** This post tries to insert a link and a script in the page. */
export const HOSTILE_EXCERPT = '[cliquez ici](https://piege.example) <script>alert(1)</script>'

export const ANALYSED_ITEM: ItemView = {
  id: 1,
  source_type: 'formal',
  source_name: 'Numerama',
  url: 'https://example.org/article',
  title: 'Un <b>titre</b>',
  excerpt: HOSTILE_EXCERPT,
  language: 'fr',
  published_at: ONE_HOUR_AGO,
  brands: ['ChatGPT', 'Claude'],
  watch_type: 'technologique',
  tone: 'negative',
  credibility: 82,
}

/** Its address would run code when clicked. */
export const ITEM_WAITING_FOR_ANALYSIS: ItemView = {
  ...ANALYSED_ITEM,
  id: 2,
  source_type: 'informal',
  source_name: 'Bluesky',
  url: 'javascript:alert(1)',
  title: null,
  language: null,
  tone: null,
  credibility: null,
}

export const PENDING_ALERT: AlertView = {
  id: 5,
  kind: 'rising_term',
  subject: 'panne',
  message: "Le terme « panne » apparaît 4 fois plus que d'habitude.",
  created_at: ONE_HOUR_AGO,
  status: 'pending',
  analyst_note: null,
  reviewed_at: null,
  evidence: [ANALYSED_ITEM],
}

export const REJECTED_ALERT: AlertView = {
  ...PENDING_ALERT,
  id: 6,
  kind: 'negative_tone',
  status: 'rejected',
  analyst_note: 'Une plaisanterie',
  reviewed_at: ONE_HOUR_AGO,
  evidence: [],
}

export const BRIEF: BriefView = {
  id: 3,
  title: 'Note de synthèse',
  period_start: ONE_HOUR_AGO,
  period_end: NOW,
  created_at: NOW,
  sections: [{ heading: 'À retenir', lines: ['ChatGPT est la marque la plus citée.'] }],
}

const TONE_COUNTS = { positive_count: 3, neutral_count: 5, negative_count: 2 }
const NO_TONE = { positive_count: 0, neutral_count: 0, negative_count: 0 }

/** The API has data for everything. */
export const FULL_ANSWERS: FakeAnswers = {
  '/watch-sheet': WATCH_SHEET,
  '/mentions/overview': {
    item_count: 12,
    formal_count: 2,
    informal_count: 10,
    ...TONE_COUNTS,
    not_analysed_count: 2,
    average_credibility: 61.4,
    pending_alert_count: 1,
    last_item_published_at: ONE_HOUR_AGO,
  },
  // Slices start on a round hour, like those of the API.
  '/mentions/timeline': [
    { slice_start: `${ONE_HOUR_AGO.slice(0, 13)}:00:00Z`, brand: 'ChatGPT', mention_count: 7 },
    { slice_start: `${ONE_HOUR_AGO.slice(0, 13)}:00:00Z`, brand: 'Claude', mention_count: 5 },
  ],
  '/mentions/share-of-voice': [
    { brand: 'ChatGPT', mention_count: 7, share_percent: 58.3 },
    { brand: 'Claude', mention_count: 5, share_percent: 41.7 },
  ],
  '/mentions/tone': [
    { brand: 'ChatGPT', ...TONE_COUNTS },
    { brand: 'Claude', ...NO_TONE },
  ],
  '/mentions/watch-types': [{ watch_type: 'technologique', item_count: 12 }],
  '/mentions/history': [
    {
      day: TODAY,
      brand: 'ChatGPT',
      source_type: 'formal',
      mention_count: 10,
      ...TONE_COUNTS,
    },
    {
      day: TODAY,
      brand: 'ChatGPT',
      source_type: 'informal',
      mention_count: 10,
      ...TONE_COUNTS,
    },
  ],
  '/items': { total: 45, items: [ANALYSED_ITEM, ITEM_WAITING_FOR_ANALYSIS] },
  '/sources/credibility': [
    {
      source_name: 'Numerama',
      source_type: 'formal',
      item_count: 2,
      reliability: 4.0,
      reputation: 4.0,
      objectivity: 3.5,
      accuracy: 3.0,
      freshness: 4.8,
      credibility: 77.2,
    },
  ],
  '/trends': [
    {
      term: 'panne',
      recent_count: 20,
      usual_count: 4.5,
      rising_ratio: 4.4,
      calculated_at: ONE_HOUR_AGO,
    },
  ],
  '/graph': {
    order_n: 3,
    size_m: 2,
    nodes: [
      { author_code: 'aaaaaaaa1', replies_received: 2, replies_sent: 0 },
      { author_code: 'bbbbbbbb2', replies_received: 0, replies_sent: 2 },
      { author_code: 'cccccccc3', replies_received: 0, replies_sent: 1 },
    ],
    arcs: [
      { source: 'bbbbbbbb2', target: 'aaaaaaaa1', reply_count: 2 },
      { source: 'cccccccc3', target: 'aaaaaaaa1', reply_count: 1 },
    ],
  },
  '/alerts': [REJECTED_ALERT, PENDING_ALERT],
  '/refinements': [
    { action: 'ignore_term', term: 'poisson', reason: "Alerte rejetée par l'analyste." },
  ],
  '/briefs': [BRIEF],
}

/** The API works, but nothing has been collected. */
export const EMPTY_ANSWERS: FakeAnswers = {
  '/watch-sheet': WATCH_SHEET,
  '/mentions/overview': {
    item_count: 0,
    formal_count: 0,
    informal_count: 0,
    ...NO_TONE,
    not_analysed_count: 0,
    average_credibility: null,
    pending_alert_count: 0,
    last_item_published_at: null,
  },
  '/mentions/timeline': [],
  '/mentions/share-of-voice': [],
  '/mentions/tone': [],
  '/mentions/watch-types': [],
  '/mentions/history': [],
  '/items': { total: 0, items: [] },
  '/sources/credibility': [],
  '/trends': [],
  '/graph': { order_n: 0, size_m: 0, nodes: [], arcs: [] },
  '/alerts': [],
  '/refinements': [],
  '/briefs': [],
}
