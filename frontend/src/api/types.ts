/**
 * The shapes of the JSON answers of the API, one type per schema.
 *
 * This file is the contract with the backend. Each type has the same name as the
 * class it copies in `backend/schemas/`: when one changes, change the other.
 *
 * Two types say what the API really sends as text:
 * - `UtcMoment`, a date and time in UTC, for example "2026-12-24T17:05:00Z";
 * - `Day`, a date alone, for example "2026-12-24".
 */

export type UtcMoment = string
export type Day = string

export type SourceType = 'formal' | 'informal'
export type Tone = 'positive' | 'neutral' | 'negative'
export type AlertKind = 'rising_term' | 'negative_tone'
export type AlertStatus = 'pending' | 'confirmed' | 'rejected'
/** What an analyst can answer. An alert never goes back to "pending". */
export type Verdict = Exclude<AlertStatus, 'pending'>

// ── Step 1: the watch sheet (backend/schemas/watch_sheet.py) ─────────────────

export interface SourceView {
  name: string
  source_type: SourceType
  reliability: number
  reputation: number
}

/** The texts of the research plan, in one language. */
export interface ResearchPlanTexts {
  title: string
  decision_maker: string
  question: string
  budget: string
  scope: string
}

/** The texts at the first level are the French ones. */
export interface WatchSheetView extends ResearchPlanTexts {
  /** Null when the team did not write the English texts in the watch sheet. */
  english: ResearchPlanTexts | null
  /** The order matters: a brand takes its colour from its position. */
  brands: string[]
  watch_types: string[]
  sources: SourceView[]
}

// ── Steps 2 and 3: the collected items (backend/schemas/items.py) ────────────

export interface ItemView {
  id: number
  source_type: SourceType
  source_name: string
  /** Written by strangers: check it with `isSafeLink` before making a link. */
  url: string
  title: string | null
  excerpt: string
  language: string | null
  published_at: UtcMoment
  brands: string[]
  watch_type: string
  /** `null` while step 4 has not read the item yet. */
  tone: Tone | null
  credibility: number | null
}

export interface ItemPageView {
  total: number
  items: ItemView[]
}

/** Average marks from 1 to 5, and the overall credibility from 0 to 100. */
export interface SourceCredibilityView {
  source_name: string
  source_type: SourceType
  item_count: number
  reliability: number
  reputation: number
  objectivity: number
  accuracy: number
  freshness: number
  credibility: number
}

// ── Step 4: the analysis (backend/schemas/mentions.py and analysis.py) ───────

export interface ToneCounts {
  positive_count: number
  neutral_count: number
  negative_count: number
}

export interface OverviewView extends ToneCounts {
  item_count: number
  formal_count: number
  informal_count: number
  not_analysed_count: number
  average_credibility: number | null
  pending_alert_count: number
  last_item_published_at: UtcMoment | null
}

/** Slices of time without any mention are not sent. */
export interface TimelinePoint {
  slice_start: UtcMoment
  brand: string
  mention_count: number
}

export interface ShareOfVoiceView {
  brand: string
  mention_count: number
  share_percent: number
}

export interface BrandToneView extends ToneCounts {
  brand: string
}

export interface WatchTypeCountView {
  watch_type: string
  item_count: number
}

export interface DailyIndicatorView extends ToneCounts {
  day: Day
  brand: string
  source_type: SourceType
  mention_count: number
}

export interface TermTrendView {
  /** Written by strangers: always shown as plain text. */
  term: string
  recent_count: number
  usual_count: number
  rising_ratio: number
  calculated_at: UtcMoment
}

export interface GraphNodeView {
  author_code: string
  replies_received: number
  replies_sent: number
}

/** `source` replied to `target`. */
export interface GraphArcView {
  source: string
  target: string
  reply_count: number
}

export interface ReplyGraphView {
  /** Measured on the whole graph, even when only a part of it is sent. */
  order_n: number
  size_m: number
  nodes: GraphNodeView[]
  arcs: GraphArcView[]
}

// ── Step 5: alerts and briefs (backend/schemas/alerts.py and briefs.py) ──────

export interface AlertView {
  id: number
  kind: AlertKind
  subject: string
  message: string
  created_at: UtcMoment
  status: AlertStatus
  analyst_note: string | null
  reviewed_at: UtcMoment | null
  /** Empty when the items have expired or were deleted by their authors. */
  evidence: ItemView[]
}

export interface AlertVerdict {
  status: Verdict
  analyst_note: string | null
}

export interface BriefRequest {
  hours: number
}

export interface BriefSection {
  heading: string
  lines: string[]
}

export interface BriefView {
  id: number
  title: string
  period_start: UtcMoment
  period_end: UtcMoment
  created_at: UtcMoment
  sections: BriefSection[]
}

// ── Step 6: the way back to step 1 (backend/schemas/alerts.py) ───────────────

export interface RefinementView {
  action: 'add_keyword' | 'ignore_term'
  term: string
  reason: string
}

// ── Errors (backend/controllers/errors.py) ───────────────────────────────────

/** Every error answer has this shape: one sentence in French, for the user. */
export interface ErrorAnswer {
  detail: string
}
