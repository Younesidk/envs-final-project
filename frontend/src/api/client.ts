/**
 * Asks the API for data: one small function per route.
 *
 * This is the only file of the frontend that uses the network. The pages do not call it
 * directly: they use the hooks of `queries.ts`, which remember the answers. The shape of
 * each answer is in `types.ts`.
 *
 * When something goes wrong, these functions throw one of the two errors of `errors.ts`.
 * They never return invented data (rule number 3 in AGENTS.md).
 */

import { ApiRefusedRequestError, ApiUnavailableError } from './errors'
import type {
  AlertVerdict,
  AlertView,
  BrandToneView,
  BriefRequest,
  BriefView,
  DailyIndicatorView,
  ErrorAnswer,
  ItemPageView,
  OverviewView,
  RefinementView,
  ReplyGraphView,
  ShareOfVoiceView,
  SourceCredibilityView,
  SourceType,
  TermTrendView,
  TimelinePoint,
  Tone,
  WatchSheetView,
  WatchTypeCountView,
} from './types'
import { API_UNREACHABLE_HEADER } from './unreachableHeader'

const ANSWER_TIMEOUT_MILLISECONDS = 10_000
// Writing a brief reads many items, so it may take longer than the other requests.
const BRIEF_TIMEOUT_MILLISECONDS = 60_000

// ── Step 1: the watch sheet ──────────────────────────────────────────────────

/** Return the research plan: question, brands, sources. */
export function getWatchSheet(): Promise<WatchSheetView> {
  return getJson('/watch-sheet')
}

// ── Steps 2 and 3: the collected items ───────────────────────────────────────

/** What to look for in the items. A filter that is absent or `null` is not applied. */
export interface ItemFilters {
  hours: number
  brand?: string | null
  sourceType?: SourceType | null
  tone?: Tone | null
  watchType?: string | null
  search?: string | null
  /** The number of items in one page: 50 if absent, at most 200. */
  limit?: number
  /** The number of items to skip. */
  offset?: number
}

/** Return one page of items, newest first. */
export function getItems(filters: ItemFilters): Promise<ItemPageView> {
  return getJson('/items', {
    hours: filters.hours,
    brand: filters.brand,
    source_type: filters.sourceType,
    tone: filters.tone,
    watch_type: filters.watchType,
    search: filters.search,
    limit: filters.limit,
    offset: filters.offset,
  })
}

// ── Step 4: the analysis ─────────────────────────────────────────────────────

/** Return the key figures of the first page. */
export function getOverview(hours: number): Promise<OverviewView> {
  return getJson('/mentions/overview', { hours })
}

/** Return the mentions of each brand per slice of time. */
export function getTimeline(hours: number, sliceMinutes: number): Promise<TimelinePoint[]> {
  return getJson('/mentions/timeline', { hours, slice_minutes: sliceMinutes })
}

/** Return the *part de voix* of each brand, largest first. */
export function getShareOfVoice(hours: number): Promise<ShareOfVoiceView[]> {
  return getJson('/mentions/share-of-voice', { hours })
}

/** Return the tone of the items about each brand. */
export function getToneByBrand(hours: number): Promise<BrandToneView[]> {
  return getJson('/mentions/tone', { hours })
}

/** Return the number of items per *type de veille*, largest first. */
export function getWatchTypes(hours: number): Promise<WatchTypeCountView[]> {
  return getJson('/mentions/watch-types', { hours })
}

/** Return the marks of each source, most credible first. */
export function getSourceCredibility(hours: number): Promise<SourceCredibilityView[]> {
  return getJson('/sources/credibility', { hours })
}

/** Return the rising terms, strongest rise first. */
export function getTrends(limit = 30): Promise<TermTrendView[]> {
  return getJson('/trends', { limit })
}

/** Return who replies to whom. */
export function getReplyGraph(hours: number, maximumNodes: number): Promise<ReplyGraphView> {
  return getJson('/graph', { hours, maximum_nodes: maximumNodes })
}

// ── Step 5: alerts and briefs ────────────────────────────────────────────────

/** Return all alerts, newest first. */
export function getAlerts(): Promise<AlertView[]> {
  return getJson('/alerts')
}

/** Save the decision of the analyst, and return the alert as it is now. */
export async function sendAlertVerdict(
  alertId: number,
  verdict: AlertVerdict,
): Promise<AlertView> {
  const response = await sendRequest('PATCH', `/alerts/${alertId}`, { body: verdict })
  return response.json()
}

/** Ask for a new *note de synthèse* about the last `hours` hours. */
export async function createBrief(hours: number): Promise<BriefView> {
  const request: BriefRequest = { hours }
  const response = await sendRequest('POST', '/briefs', {
    body: request,
    timeout: BRIEF_TIMEOUT_MILLISECONDS,
  })
  return response.json()
}

/** Return the briefs already written, newest first. */
export function getBriefs(): Promise<BriefView[]> {
  return getJson('/briefs')
}

/** Return the PDF file of one brief. Give it to `saveFile` to download it. */
export async function getBriefPdf(briefId: number): Promise<Blob> {
  const response = await sendRequest('GET', `/briefs/${briefId}/pdf`)
  return response.blob()
}

// ── Step 6: memory, and the way back to step 1 ───────────────────────────────

/** Return the archived totals per day, brand and source type, oldest first. */
export function getHistory(days: number): Promise<DailyIndicatorView[]> {
  return getJson('/mentions/history', { days })
}

/** Return the suggestions to improve the watch sheet. */
export function getRefinements(): Promise<RefinementView[]> {
  return getJson('/refinements')
}

// ── How a request is sent ────────────────────────────────────────────────────

type Parameters = Record<string, string | number | null | undefined>

interface RequestOptions {
  body?: AlertVerdict | BriefRequest
  timeout?: number
}

/** Send a GET request, without the empty parameters, and return the decoded JSON. */
async function getJson<Answer>(route: string, parameters: Parameters = {}): Promise<Answer> {
  const givenParameters = new URLSearchParams()
  for (const [name, value] of Object.entries(parameters)) {
    if (value !== null && value !== undefined) givenParameters.set(name, String(value))
  }

  const address = givenParameters.size > 0 ? `${route}?${givenParameters}` : route
  const response = await sendRequest('GET', address)
  return response.json()
}

/** Send one request, and turn every failure into one of our two errors. */
async function sendRequest(
  method: 'GET' | 'POST' | 'PATCH',
  address: string,
  { body, timeout = ANSWER_TIMEOUT_MILLISECONDS }: RequestOptions = {},
): Promise<Response> {
  let response: Response
  try {
    response = await fetch(`/api${address}`, {
      method,
      headers: body && { 'Content-Type': 'application/json' },
      body: body && JSON.stringify(body),
      signal: AbortSignal.timeout(timeout),
    })
  } catch (error) {
    // No connection at all, or no answer before the time limit.
    throw new ApiUnavailableError({ cause: error })
  }

  if (response.headers.has(API_UNREACHABLE_HEADER)) throw new ApiUnavailableError()
  if (!response.ok) {
    throw new ApiRefusedRequestError(response.status, await readErrorMessage(response))
  }
  return response
}

/** Return the `detail` of an error answer, `{"detail": "one French sentence"}`. */
async function readErrorMessage(response: Response): Promise<string | null> {
  try {
    const answer: ErrorAnswer = await response.json()
    return answer.detail ?? null
  } catch {
    return null // Not the usual shape: probably a crash of the API.
  }
}
