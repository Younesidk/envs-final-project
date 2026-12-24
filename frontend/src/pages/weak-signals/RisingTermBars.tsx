/**
 * The chart of the rising terms: one bar per term, cut at its usual level.
 *
 * Course: *signaux faibles*, step 4 (*analyser les informations*). The grey part is what
 * the watch expected, and the highlighted part is what it noticed.
 */

import type { ReactNode } from 'react'

import type { TermTrendView } from '../../api/types'
import { useFormatting } from '../../language/useFormatting'
import { useLanguage } from '../../language/LanguageProvider'
import { Highlight } from '../../ui/Highlight'
import { joinClasses } from '../../ui/joinClasses'

// `LOWEST_DIVISOR` in `backend/pipelines/step4_analyse/rising_terms.py`: a term never seen
// before has a usual level of 0, and dividing by 0 is impossible.
const SMALLEST_DIVISOR = 1

const USUAL_LEVEL_CLASSES = 'bg-line-strong'
const EXCESS_CLASSES = 'border border-ink bg-highlight'
const MISSING_CLASSES = 'border border-dashed border-line-strong'

/**
 * Draw the terms in the order received, with their numbers in columns.
 *
 * On a phone, the bar goes under the name and the numbers. The rows are a grid and not a
 * `<table>`, because a cell of a table cannot change its line. The roles say the rest.
 */
export function RisingTermBars({ trends }: { trends: readonly TermTrendView[] }) {
  const { say } = useLanguage()
  const largestCount = Math.max(
    0,
    ...trends.flatMap((trend) => [trend.recent_count, trend.usual_count]),
  )

  return (
    <div className="space-y-5">
      <Key
        hasFallingTerm={trends.some(isBelowUsualLevel)}
        hasRareTerm={trends.some((trend) => trend.usual_count < SMALLEST_DIVISOR)}
      />
      <div
        role="table"
        aria-label={say('Termes les plus en hausse', 'Top rising terms')}
        className={joinClasses(
          'grid grid-cols-[minmax(0,1fr)_auto_auto_auto] gap-x-4 gap-y-3 tabular-nums',
          'md:grid-cols-[fit-content(30%)_minmax(0,1fr)_auto_auto_auto] md:gap-x-6',
        )}
      >
        <ColumnNames />
        {trends.map((trend, position) => (
          <TermRow
            key={trend.term}
            trend={trend}
            isStrongestRise={position === 0}
            largestCount={largestCount}
          />
        ))}
      </div>
    </div>
  )
}

interface KeyProps {
  hasFallingTerm: boolean
  hasRareTerm: boolean
}

/** What the parts of a bar mean, and what surprises in the calculation. */
function Key({ hasFallingTerm, hasRareTerm }: KeyProps) {
  const { say } = useLanguage()

  return (
    <div className="space-y-1 text-caption text-ink-secondary">
      <ul className="flex flex-wrap gap-x-6 gap-y-1">
        <KeyEntry swatchClasses={USUAL_LEVEL_CLASSES}>
          {say('Niveau habituel', 'Usual level')}
        </KeyEntry>
        <KeyEntry swatchClasses={EXCESS_CLASSES}>
          {say('Au-dessus du niveau habituel', 'Above usual level')}
        </KeyEntry>
        {hasFallingTerm && (
          <KeyEntry swatchClasses={MISSING_CLASSES}>
            {say('En dessous du niveau habituel', 'Below usual level')}
          </KeyEntry>
        )}
      </ul>
      {/* Without this line, "6 now, 0.2 usually, × 6" would look like a mistake. */}
      {hasRareTerm && (
        <p className="text-pretty">
          {say(
            'Pour calculer la hausse, le niveau habituel compte au moins pour 1.',
            'To calculate the rise, a usual level below 1 counts as 1.',
          )}
        </p>
      )}
    </div>
  )
}

function KeyEntry({ swatchClasses, children }: { swatchClasses: string; children: ReactNode }) {
  return (
    <li className="flex items-center gap-2">
      <span aria-hidden className={joinClasses('h-3 w-6 shrink-0', swatchClasses)} />
      {children}
    </li>
  )
}

/** The first line of the grid. The axis of the bars has its name here too. */
function ColumnNames() {
  const { say } = useLanguage()
  const numberNames = [
    say('Maintenant', 'Now'),
    say("D'habitude", 'Usual'),
    say('Hausse', 'Rise'),
  ]

  return (
    <div
      role="row"
      className={joinClasses(
        'col-span-full grid grid-cols-subgrid items-end gap-y-2 text-caption text-ink-muted',
      )}
    >
      <span role="columnheader">{say('Terme', 'Term')}</span>
      {numberNames.map((name) => (
        <span key={name} role="columnheader" className="text-right">
          {name}
        </span>
      ))}
      <span
        role="columnheader"
        className="col-span-full row-start-2 md:col-span-1 md:col-start-2 md:row-start-1"
      >
        {say(
          "Nombre d'auteurs et d'articles qui emploient le terme",
          'Number of authors and articles using the term',
        )}
      </span>
    </div>
  )
}

interface TermRowProps {
  trend: TermTrendView
  isStrongestRise: boolean
  largestCount: number
}

function TermRow({ trend, isStrongestRise, largestCount }: TermRowProps) {
  const { formatNumber } = useFormatting()

  return (
    <div role="row" className="col-span-full grid grid-cols-subgrid items-center gap-y-1">
      <span role="rowheader" dir="auto" className="wrap-anywhere">
        {isStrongestRise ? <Highlight>{trend.term}</Highlight> : trend.term}
      </span>
      <span role="cell" className="text-right">
        {formatNumber(trend.recent_count)}
      </span>
      {/* The usual level is an average, so it is not a whole number. */}
      <span role="cell" className="text-right text-ink-secondary">
        {formatNumber(trend.usual_count, 1)}
      </span>
      <span role="cell" className="text-right font-semibold whitespace-nowrap">
        × {formatNumber(trend.rising_ratio, 1)}
      </span>
      <TermBar trend={trend} largestCount={largestCount} />
    </div>
  )
}

/** The bar repeats the numbers of its row, so screen readers skip it. */
function TermBar({ trend, largestCount }: { trend: TermTrendView; largestCount: number }) {
  const { recent_count: recentCount, usual_count: usualCount } = trend
  const widthOf = (count: number) => ({ width: `${(100 * count) / largestCount}%` })

  return (
    <span
      aria-hidden
      className="col-span-full row-start-2 flex h-5 md:col-span-1 md:col-start-2 md:row-start-1"
    >
      <span className={USUAL_LEVEL_CLASSES} style={widthOf(Math.min(recentCount, usualCount))} />
      {isBelowUsualLevel(trend) ? (
        <span className={MISSING_CLASSES} style={widthOf(usualCount - recentCount)} />
      ) : (
        <span className={EXCESS_CLASSES} style={widthOf(recentCount - usualCount)} />
      )}
    </span>
  )
}

/** A term can come back to normal between two calculations. */
function isBelowUsualLevel(trend: TermTrendView): boolean {
  return trend.recent_count < trend.usual_count
}
