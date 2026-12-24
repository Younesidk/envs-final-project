/**
 * The mentions of each brand over time: one stacked bar per slice of time.
 *
 * Course: *chronologie* (Chapter 3, §3.2), putting facts in order of time to reveal a
 * tendency. Used by the overview (live) and by the memory page (one bar per day).
 *
 * The shapes are in `TimelineDrawing.tsx`, the mouse and the keyboard in
 * `useObservedSlice.ts`.
 */

import { useState } from 'react'

import type { TimelinePoint } from '../../api/types'
import { useFormatting } from '../../language/useFormatting'
import { useLanguage } from '../../language/LanguageProvider'
import { joinClasses } from '../../ui/joinClasses'
import { Legend } from '../Legend'
import { Tooltip } from '../Tooltip'
import { useBrandColours } from '../useBrandColours'
import { useElementWidth } from '../useElementWidth'
import { SliceDetails } from './SliceDetails'
import { TimelineDrawing } from './TimelineDrawing'
import { measureTimeline } from './timelineMeasures'
import {
  buildTimelineSlices,
  countMentions,
  type TimelinePeriod,
  type TimelineSlice,
} from './timelineSlices'
import { hasOnlyDayMarks, MINUTES_PER_DAY } from './timeMarks'
import { useObservedSlice } from './useObservedSlice'
import { useSliceName } from './useSliceName'

interface MentionsTimelineProps extends TimelinePeriod {
  /** The answer of `useTimeline`. For daily totals: `slice_start: `${day}T00:00:00Z``. */
  points: readonly TimelinePoint[]
}

/**
 * Draw the timeline. The whole period is visible, even the hours without any mention.
 *
 * The brands follow the order of the watch sheet, so that the stack never changes order.
 * Slices of a whole day (1440 minutes) are named by their date, without an hour.
 */
export function MentionsTimeline({ points, ...period }: MentionsTimelineProps) {
  const { say } = useLanguage()
  const { brands, colourOf } = useBrandColours()
  const [hiddenBrands, setHiddenBrands] = useState<ReadonlySet<string>>(new Set())

  const slices = buildTimelineSlices(points, period)
  const isDaily = period.sliceMinutes >= MINUTES_PER_DAY

  function toggleBrand(brand: string): void {
    const newHiddenBrands = new Set(hiddenBrands)
    if (!newHiddenBrands.delete(brand)) newHiddenBrands.add(brand)
    setHiddenBrands(newHiddenBrands)
  }

  return (
    <div>
      <Legend
        entries={brands.map((brand) => ({ name: brand, colour: colourOf(brand) }))}
        hiddenNames={hiddenBrands}
        onToggle={toggleBrand}
      />
      <p className="mt-3 mb-1 text-caption text-ink-muted">
        {say('Nombre de mentions', 'Number of mentions')}
      </p>
      <InteractiveDrawing
        slices={slices}
        sliceMinutes={period.sliceMinutes}
        // Only the visible brands: the vertical axis adapts to what is shown.
        brands={brands.filter((brand) => !hiddenBrands.has(brand))}
      />
      {/* Days take one line under the bars, hours take two: go up into the empty one. */}
      <p
        className={joinClasses(
          'text-right text-caption text-ink-muted',
          hasOnlyDayMarks(period.sliceMinutes) ? '-mt-4' : 'mt-1',
        )}
      >
        {isDaily ? say('Jour', 'Day') : say('Date et heure (Alger)', 'Date and time (Algiers)')}
      </p>
    </div>
  )
}

interface InteractiveDrawingProps {
  slices: readonly TimelineSlice[]
  sliceMinutes: number
  brands: readonly string[]
}

/**
 * The drawing, and the slice that the reader is looking at.
 *
 * It is a "slider" for the browser: one place for the Tab key, the arrows move from slice
 * to slice, and a screen reader says the numbers of each one (`aria-valuetext`).
 */
function InteractiveDrawing({ slices, sliceMinutes, brands }: InteractiveDrawingProps) {
  const { say } = useLanguage()
  const describeSlice = useSliceDescription(brands, sliceMinutes)
  const [areaRef, areaWidth] = useElementWidth()
  const largestTotal = Math.max(0, ...slices.map((slice) => countMentions(slice, brands)))
  const measures = measureTimeline(areaWidth, slices.length, largestTotal)
  const lastPosition = slices.length - 1
  const { position, ...events } = useObservedSlice(lastPosition, measures)

  return (
    <div
      ref={areaRef}
      role="slider"
      tabIndex={0}
      aria-label={say('Mentions par tranche de temps', 'Mentions over time')}
      aria-valuemin={0}
      aria-valuemax={lastPosition}
      aria-valuenow={position ?? lastPosition}
      aria-valuetext={describeSlice(slices[position ?? lastPosition])}
      {...events}
      className="relative touch-pan-y"
    >
      <TimelineDrawing
        slices={slices}
        sliceMinutes={sliceMinutes}
        brands={brands}
        measures={measures}
        observedPosition={position}
      />
      {position !== null && (
        <Tooltip x={measures.centreOfSlice(position)} y={0} areaWidth={areaWidth}>
          <SliceDetails slice={slices[position]} sliceMinutes={sliceMinutes} brands={brands} />
        </Tooltip>
      )}
    </div>
  )
}

/** Return the function that says a slice in words: "24/12/2026, 17:00 – 18:00 : ChatGPT 7". */
function useSliceDescription(brands: readonly string[], sliceMinutes: number) {
  const { say } = useLanguage()
  const { formatNumber } = useFormatting()
  const nameSlice = useSliceName(sliceMinutes)

  return (slice: TimelineSlice): string => {
    const mentionedBrands = brands.filter((brand) => slice.mentionsOf.has(brand))
    const counts = mentionedBrands.map(
      (brand) => `${brand} ${formatNumber(slice.mentionsOf.get(brand) ?? 0)}`,
    )
    const content = counts.length > 0 ? counts.join(', ') : say('aucune mention', 'no mentions')
    return say(`${nameSlice(slice)} : ${content}`, `${nameSlice(slice)}: ${content}`)
  }
}
