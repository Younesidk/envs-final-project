/**
 * A table of data: sorted by a click on a column, and downloaded as a CSV file.
 *
 * Each chart shows its numbers with it (see `charts/ChartFrame.tsx`), for the people who
 * cannot see the colours and for anyone who wants an exact number.
 */

import { ArrowDown, ArrowUp, Download } from 'lucide-react'
import { type ReactNode, useState } from 'react'

import { useFormatting } from '../language/useFormatting'
import { useLanguage } from '../language/LanguageProvider'
import { Button } from './Button'
import { joinClasses } from './joinClasses'
import { saveFile } from './saveFile'
import { buildCsv } from './tableFile'

// A year of archives has thousands of rows. Drawing them all would freeze the page.
const ROWS_ADDED_AT_ONCE = 100

export type CellValue = string | number | null

/** One column: what it is called, how to read it in a row, and how to write it. */
export interface TableColumn<Row> {
  header: string
  /**
   * Chooses the format and the side. Numbers and percentages are on the right. `date` and
   * `date-time` read a `UtcMoment`, `day` reads a `Day`.
   */
  type: 'text' | 'number' | 'percent' | 'date' | 'date-time' | 'day'
  /** The raw value: the table sorts it, writes it and exports it. `null` shows a dash. */
  readValue: (row: Row) => CellValue
  /** For a `number`: how many digits after the comma. 0 if absent. */
  decimals?: number
  /** Draws something other than the text of the value, for example an `ExternalLink`. */
  show?: (row: Row) => ReactNode
}

/** What `DataTable` needs. `ChartFrame` takes the same object. */
export interface TableContent<Row> {
  columns: readonly TableColumn<Row>[]
  rows: readonly Row[]
  /** The name of the CSV file, without ".csv": "part-de-voix". */
  fileName: string
}

interface Sort {
  columnPosition: number
  isDescending: boolean
}

interface DataTableProps<Row> extends TableContent<Row> {
  /** What the table contains, for screen readers. */
  caption: string
}

/** Draw the table. The rows keep the order of `rows` until the user sorts a column. */
export function DataTable<Row>({ columns, rows, fileName, caption }: DataTableProps<Row>) {
  const { language, say } = useLanguage()
  const [sort, setSort] = useState<Sort | null>(null)
  const [visibleRowCount, setVisibleRowCount] = useState(ROWS_ADDED_AT_ONCE)

  const sortedRows = sortRows(rows, columns, sort, language)

  function downloadCsv(): void {
    const csv = buildCsv(columns, sortedRows, language)
    saveFile(new Blob([csv], { type: 'text/csv;charset=utf-8' }), `${fileName}.csv`)
  }

  return (
    <div className="space-y-3">
      <div
        // The table scrolls inside itself, so the page never moves sideways. With
        // `tabIndex`, the arrow keys can scroll it too.
        role="region"
        aria-label={caption}
        tabIndex={0}
        className="max-h-120 overflow-auto border-y border-line"
      >
        <table className="w-full border-separate border-spacing-0">
          <caption className="sr-only">{caption}</caption>
          <TableHeader columns={columns} sort={sort} onSort={setSort} />
          <tbody>
            {sortedRows.slice(0, visibleRowCount).map((row, position) => (
              <TableRow key={position} row={row} columns={columns} />
            ))}
          </tbody>
        </table>
      </div>
      <div className="flex flex-wrap gap-2">
        <Button
          onClick={downloadCsv}
          icon={<Download size={18} strokeWidth={1.5} aria-hidden />}
        >
          {say('Télécharger en CSV', 'Download CSV')}
        </Button>
        <ShowMoreRows
          hiddenRowCount={rows.length - visibleRowCount}
          onClick={() => setVisibleRowCount(visibleRowCount + ROWS_ADDED_AT_ONCE)}
        />
      </div>
    </div>
  )
}

interface ShowMoreRowsProps {
  hiddenRowCount: number
  onClick: () => void
}

/** The button under a long table. The CSV file always has all the rows. */
function ShowMoreRows({ hiddenRowCount, onClick }: ShowMoreRowsProps) {
  const { say } = useLanguage()
  const { formatNumber } = useFormatting()
  if (hiddenRowCount <= 0) return null

  const count = formatNumber(hiddenRowCount)
  return (
    <Button variant="quiet" onClick={onClick}>
      {say(`Afficher plus de lignes (${count} restantes)`, `Show more rows (${count} left)`)}
    </Button>
  )
}

interface TableHeaderProps<Row> {
  columns: readonly TableColumn<Row>[]
  sort: Sort | null
  onSort: (sort: Sort) => void
}

/** The names of the columns. Each one is a button that sorts the table. */
function TableHeader<Row>({ columns, sort, onSort }: TableHeaderProps<Row>) {
  function sortBy(columnPosition: number): void {
    const isAlreadySorted = sort?.columnPosition === columnPosition
    // The first click shows what people look for: the largest number, or the letter A.
    const isDescending = isAlreadySorted
      ? !sort.isDescending
      : isNumeric(columns[columnPosition])
    onSort({ columnPosition, isDescending })
  }

  return (
    <thead>
      <tr>
        {columns.map((column, position) => (
          <th
            key={column.header}
            scope="col"
            aria-sort={describeSort(sort, position)}
            className="sticky top-0 border-b border-line-strong bg-canvas p-0 font-medium"
          >
            <button
              type="button"
              onClick={() => sortBy(position)}
              className={joinClasses(
                'flex min-h-10 w-full items-center gap-1 px-3 text-caption font-medium',
                'whitespace-nowrap text-ink-secondary transition-colors hover:text-ink',
                '-outline-offset-2',
                isNumeric(column) && 'justify-end',
              )}
            >
              {column.header}
              <SortArrow sort={sort?.columnPosition === position ? sort : null} />
            </button>
          </th>
        ))}
      </tr>
    </thead>
  )
}

function SortArrow({ sort }: { sort: Sort | null }) {
  const Icon = sort?.isDescending ? ArrowDown : ArrowUp
  // Always takes its place, so the columns do not move when the sort changes.
  return (
    <Icon size={16} strokeWidth={1.5} aria-hidden className={sort ? undefined : 'invisible'} />
  )
}

function describeSort(sort: Sort | null, position: number) {
  if (sort?.columnPosition !== position) return 'none'
  return sort.isDescending ? 'descending' : 'ascending'
}

function TableRow<Row>({ row, columns }: { row: Row; columns: readonly TableColumn<Row>[] }) {
  const writeValue = useCellFormat()
  return (
    <tr className="transition-colors hover:bg-raised">
      {columns.map((column) => (
        <td
          key={column.header}
          className={joinClasses(
            'border-b border-line px-3 py-2',
            // Room for the sort arrow of the header, so numbers end under its text.
            isNumeric(column) && 'pr-8 text-right whitespace-nowrap',
            isDate(column) && 'whitespace-nowrap',
            // A column is never narrower than its longest word: the table scrolls instead.
            column.type === 'text' && 'min-w-28 wrap-break-word',
          )}
        >
          {column.show ? column.show(row) : writeValue(column, column.readValue(row))}
        </td>
      ))}
    </tr>
  )
}

/** Return the function that writes a value in the format of its column. */
function useCellFormat() {
  const { formatNumber, formatPercent, formatDay, formatDate, formatShortDateTime } =
    useFormatting()

  return function writeValue<Row>(column: TableColumn<Row>, value: CellValue): string {
    if (value === null) return '–'
    if (typeof value === 'number') {
      return column.type === 'percent'
        ? formatPercent(value)
        : formatNumber(value, column.decimals)
    }
    if (column.type === 'day') return formatDay(value)
    if (column.type === 'date') return formatDate(value)
    if (column.type === 'date-time') return formatShortDateTime(value)
    return value
  }
}

function isNumeric<Row>(column: TableColumn<Row>): boolean {
  return column.type === 'number' || column.type === 'percent'
}

function isDate<Row>(column: TableColumn<Row>): boolean {
  return column.type === 'day' || column.type === 'date' || column.type === 'date-time'
}

/** Return the rows in the order chosen by the user. The list received is not changed. */
function sortRows<Row>(
  rows: readonly Row[],
  columns: readonly TableColumn<Row>[],
  sort: Sort | null,
  language: string,
): readonly Row[] {
  if (sort === null) return rows
  const { readValue } = columns[sort.columnPosition]
  const direction = sort.isDescending ? -1 : 1

  return rows.toSorted((first, second) => {
    const firstValue = readValue(first)
    const secondValue = readValue(second)
    // An unknown value is neither small nor large: it stays at the end.
    if (firstValue === null || secondValue === null) {
      return Number(firstValue === null) - Number(secondValue === null)
    }
    return direction * compareValues(firstValue, secondValue, language)
  })
}

function compareValues(first: string | number, second: string | number, language: string) {
  if (typeof first === 'number' && typeof second === 'number') return first - second
  return String(first).localeCompare(String(second), language)
}
