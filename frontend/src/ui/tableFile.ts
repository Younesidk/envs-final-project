/**
 * Turns the rows of a table into a CSV file that Excel opens correctly.
 *
 * Used by the button "Télécharger en CSV" of `DataTable.tsx`.
 */

import { formatDate, formatDay, formatShortDateTime, readApiTime } from '../language/formatting'
import type { Language } from '../language/LanguageProvider'
import type { CellValue, TableColumn } from './DataTable'

// Without this invisible first character, Excel reads "é" as "Ã©".
const BYTE_ORDER_MARK = '\ufeff'
const LINE_END = '\r\n'

// Excel runs a cell that starts with one of these characters as a formula.
const FORMULA_START = /^[=+\-@\t\r]/

/** Return the whole file as a text, column names included. */
export function buildCsv<Row>(
  columns: readonly TableColumn<Row>[],
  rows: readonly Row[],
  language: Language,
): string {
  // In French the comma is in the numbers, so Excel expects ";" between the columns.
  const separator = language === 'fr' ? ';' : ','

  const headerLine = columns.map((column) => protectText(nameColumn(column)))
  const lines = rows.map((row) =>
    columns.map((column) => writeCell(column, column.readValue(row), language)),
  )
  const content = [headerLine, ...lines].map((cells) => cells.join(separator)).join(LINE_END)
  return BYTE_ORDER_MARK + content + LINE_END
}

/** The cells only hold numbers, so the unit goes in the name of the column. */
function nameColumn<Row>(column: TableColumn<Row>): string {
  return column.type === 'percent' ? `${column.header} (%)` : column.header
}

function writeCell<Row>(
  column: TableColumn<Row>,
  value: CellValue,
  language: Language,
): string {
  if (value === null) return ''
  // A number is written without a space between thousands: Excel would see a text.
  if (typeof value === 'number') {
    return language === 'fr' ? String(value).replace('.', ',') : String(value)
  }
  if (column.type === 'day') return formatDay(value)
  if (column.type === 'date') return formatDate(readApiTime(value))
  if (column.type === 'date-time') return formatShortDateTime(readApiTime(value))
  return protectText(value)
}

/**
 * Make a text harmless in a spreadsheet.
 *
 * Terms come from posts written by strangers. A term such as `=HYPERLINK(...)` would run
 * when somebody opens the file: an apostrophe in front makes it a plain text again.
 */
function protectText(text: string): string {
  const harmlessText = FORMULA_START.test(text) ? `'${text}` : text
  const mustBeQuoted = /[";,\r\n]/.test(harmlessText)
  return mustBeQuoted ? `"${harmlessText.replaceAll('"', '""')}"` : harmlessText
}
