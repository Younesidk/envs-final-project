/**
 * The data of the API as React hooks: one per read, and two actions.
 *
 * Give the result of a read to `ui/QueryBoundary.tsx`, which handles the waiting and the
 * errors:
 *
 *     const overview = useOverview(period.hours, { isLive: true })
 *     <QueryBoundary queries={[overview]}>{([figures]) => ...}</QueryBoundary>
 */

import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'

import { REFRESH_EVERY_SECONDS, useAutomaticRefresh } from '../settings/AutomaticRefreshProvider'
import * as client from './client'
import type { ItemFilters } from './client'
import type { AlertVerdict } from './types'

/** `isLive`: ask again every 30 seconds, as long as the user leaves the switch on. */
interface LiveOptions {
  isLive?: boolean
}

// ── Step 1: the watch sheet ──────────────────────────────────────────────────

/** Read the watch sheet. The API reads it once at its start, so we ask only once. */
export function useWatchSheet() {
  return useQuery({
    queryKey: ['watch-sheet'],
    queryFn: client.getWatchSheet,
    staleTime: Infinity,
  })
}

// ── Steps 2 and 3: the collected items ───────────────────────────────────────

/** Read one page of publications. */
export function useItems(filters: ItemFilters) {
  return useQuery({ queryKey: ['items', filters], queryFn: () => client.getItems(filters) })
}

// ── Step 4: the analysis ─────────────────────────────────────────────────────

/** Read the key figures of the period. */
export function useOverview(hours: number, options: LiveOptions = {}) {
  return useQuery({
    queryKey: ['overview', hours],
    queryFn: () => client.getOverview(hours),
    refetchInterval: useRefreshInterval(options),
  })
}

/** Read the mentions of each brand per slice of time. */
export function useTimeline(hours: number, sliceMinutes: number, options: LiveOptions = {}) {
  return useQuery({
    queryKey: ['timeline', hours, sliceMinutes],
    queryFn: () => client.getTimeline(hours, sliceMinutes),
    refetchInterval: useRefreshInterval(options),
  })
}

/** Read the *part de voix* of each brand. */
export function useShareOfVoice(hours: number, options: LiveOptions = {}) {
  return useQuery({
    queryKey: ['share-of-voice', hours],
    queryFn: () => client.getShareOfVoice(hours),
    refetchInterval: useRefreshInterval(options),
  })
}

/** Read the tone of the publications about each brand. */
export function useToneByBrand(hours: number, options: LiveOptions = {}) {
  return useQuery({
    queryKey: ['tone', hours],
    queryFn: () => client.getToneByBrand(hours),
    refetchInterval: useRefreshInterval(options),
  })
}

/** Read the number of publications per *type de veille*. */
export function useWatchTypes(hours: number, options: LiveOptions = {}) {
  return useQuery({
    queryKey: ['watch-types', hours],
    queryFn: () => client.getWatchTypes(hours),
    refetchInterval: useRefreshInterval(options),
  })
}

/** Read the marks of each source. */
export function useSourceCredibility(hours: number) {
  return useQuery({
    queryKey: ['source-credibility', hours],
    queryFn: () => client.getSourceCredibility(hours),
  })
}

/** Read the rising terms. */
export function useTrends(options: LiveOptions = {}) {
  return useQuery({
    queryKey: ['trends'],
    queryFn: () => client.getTrends(),
    refetchInterval: useRefreshInterval(options),
  })
}

/** Read who replies to whom. */
export function useReplyGraph(hours: number, maximumNodes: number) {
  return useQuery({
    queryKey: ['reply-graph', hours, maximumNodes],
    queryFn: () => client.getReplyGraph(hours, maximumNodes),
  })
}

// ── Step 5: alerts and briefs ────────────────────────────────────────────────

/** Read all the alerts. */
export function useAlerts() {
  return useQuery({ queryKey: ['alerts'], queryFn: client.getAlerts })
}

/** Read the briefs already written. */
export function useBriefs() {
  return useQuery({ queryKey: ['briefs'], queryFn: client.getBriefs })
}

/**
 * Save the decision of the analyst.
 *
 * It stays pending until the lists are up to date, so the alert does not remain for a
 * moment under the wrong status.
 */
export function useSendVerdict() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ alertId, verdict }: { alertId: number; verdict: AlertVerdict }) =>
      client.sendAlertVerdict(alertId, verdict),
    onSuccess: () =>
      Promise.all([
        queryClient.invalidateQueries({ queryKey: ['alerts'] }),
        // A verdict teaches something to the watch sheet...
        queryClient.invalidateQueries({ queryKey: ['refinements'] }),
        // ...and changes the number of alerts still to check.
        queryClient.invalidateQueries({ queryKey: ['overview'] }),
      ]),
  })
}

/** Write a new brief about the last `hours` hours. It becomes the first of the list. */
export function useCreateBrief() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (hours: number) => client.createBrief(hours),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['briefs'] }),
  })
}

// ── Step 6: memory, and the way back to step 1 ───────────────────────────────

/** Read the archived totals of the last days. */
export function useHistory(days: number) {
  return useQuery({ queryKey: ['history', days], queryFn: () => client.getHistory(days) })
}

/** Read the suggestions to improve the watch sheet. */
export function useRefinements() {
  return useQuery({ queryKey: ['refinements'], queryFn: client.getRefinements })
}

// ── How often to ask again ───────────────────────────────────────────────────

/** Return the time between two requests, or `false` to ask only once. */
function useRefreshInterval({ isLive = false }: LiveOptions): number | false {
  const { isRefreshOn } = useAutomaticRefresh()
  return isLive && isRefreshOn ? REFRESH_EVERY_SECONDS * 1000 : false
}
