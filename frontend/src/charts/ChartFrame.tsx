/**
 * The common frame of every chart: title, explanation, drawing, and its numbers.
 *
 * Each chart comes with a table of the same values. It helps people who cannot see the
 * colours, and anyone who wants an exact number.
 */

import { ChartNoAxesColumn, Table2 } from 'lucide-react'
import { type ReactNode, useId, useState } from 'react'

import { useLanguage } from '../language/LanguageProvider'
import { Button } from '../ui/Button'
import { DataTable, type TableContent } from '../ui/DataTable'

interface ChartFrameProps<Row> {
  /** Says what is measured. It must be different for each chart of a page. */
  title: string
  /** One line: how to read the chart. */
  explanation: ReactNode
  /** The same numbers as the drawing: see `ui/DataTable.tsx`. */
  table: TableContent<Row>
  /** 3 for a chart inside a `Section`. */
  headingLevel?: 2 | 3
  /** The drawing. */
  children: ReactNode
}

/**
 * Draw the frame. A button puts the table in the place of the drawing, and back.
 *
 * The button is beside the explanation, or under it when the column is narrow. `@container`
 * looks at the width of the chart and not of the screen: two charts can share one line.
 */
export function ChartFrame<Row>({
  title,
  explanation,
  table,
  headingLevel = 2,
  children,
}: ChartFrameProps<Row>) {
  const { say } = useLanguage()
  const [isTableShown, setIsTableShown] = useState(false)
  const headingId = useId()
  const Heading = `h${headingLevel}` as const
  const Icon = isTableShown ? ChartNoAxesColumn : Table2

  return (
    <section aria-labelledby={headingId}>
      <div className="@container mb-5">
        <Heading id={headingId} className="text-section">
          {title}
        </Heading>
        <div className="mt-1 gap-x-6 @lg:flex @lg:items-start @lg:justify-between">
          <div className="max-w-prose text-pretty text-ink-secondary">{explanation}</div>
          <Button
            variant="quiet"
            // The empty side of the button goes over the edge: its icon, or its text on the
            // right, is on the edge.
            className="-ml-3 shrink-0 @lg:-my-2 @lg:-mr-3 @lg:ml-0"
            icon={<Icon size={18} strokeWidth={1.5} aria-hidden />}
            onClick={() => setIsTableShown(!isTableShown)}
          >
            {isTableShown
              ? say('Voir le graphique', 'View chart')
              : say('Voir les chiffres', 'View data')}
          </Button>
        </div>
      </div>
      {isTableShown ? <DataTable {...table} caption={title} /> : children}
    </section>
  )
}
