/**
 * One horizontal bar per row, with its value written at the end: *part de voix*, types of
 * watch, rising terms.
 */

import type { ReactNode } from 'react'

import { joinClasses } from '../ui/joinClasses'

export interface BarRow {
  /** The name of the row. It must be different for each row. */
  name: string
  value: number
  /** The value as the reader sees it: "38,2 %". */
  label: string
  /** A smaller precision after the value: "1 234 mentions". */
  detail?: string
  /** For a brand, `colourOf(brand)`. Without it, the bar is in ink. */
  colour?: string
  /** Replaces the name on screen, for example to highlight it. */
  shownName?: ReactNode
}

interface HorizontalBarsProps {
  rows: readonly BarRow[]
  /** The value that fills the whole width. By default, the largest one of the rows. */
  maximum?: number
}

/** Draw the bars in the order of `rows`. They all start at zero. */
export function HorizontalBars({ rows, maximum }: HorizontalBarsProps) {
  const largestValue = maximum ?? Math.max(0, ...rows.map((row) => row.value))

  return (
    // The column of names is as wide as the longest name, but never more than 40 %.
    <ul className="@container grid grid-cols-[fit-content(40%)_minmax(0,1fr)] gap-x-4 gap-y-3">
      {rows.map((row) => (
        <li key={row.name} className="col-span-2 grid grid-cols-subgrid items-center">
          <span className="wrap-anywhere">{row.shownName ?? row.name}</span>
          <Bar row={row} largestValue={largestValue} />
        </li>
      ))}
    </ul>
  )
}

function Bar({ row, largestValue }: { row: BarRow; largestValue: number }) {
  const shareOfWidth = largestValue === 0 ? 0 : row.value / largestValue

  return (
    // `--label-room` keeps a place for the text at the end of the longest bar.
    <span className="flex items-center gap-2 [--label-room:5rem] @md:[--label-room:12rem]">
      <span
        aria-hidden
        // A very small value keeps one pixel, but zero has no bar at all.
        className={joinClasses('h-6 shrink-0 bg-ink', row.value > 0 && 'min-w-px')}
        style={{
          width: `calc((100% - var(--label-room)) * ${shareOfWidth})`,
          backgroundColor: row.colour,
        }}
      />
      <span className="font-medium whitespace-nowrap tabular-nums">{row.label}</span>
      {row.detail && (
        <span
          className={joinClasses(
            'hidden text-caption whitespace-nowrap text-ink-muted tabular-nums @md:inline',
          )}
        >
          {row.detail}
        </span>
      )}
    </span>
  )
}
