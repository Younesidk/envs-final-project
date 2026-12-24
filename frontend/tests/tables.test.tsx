/** Tests of the tables, of their CSV file, and of the numbers of the pages. */

import { describe, expect, mock, test } from 'bun:test'
import { screen, within } from '@testing-library/react'

import { DataTable, type TableColumn } from '../src/ui/DataTable'
import { listPagePlaces, Pagination } from '../src/ui/Pagination'
import { buildCsv } from '../src/ui/tableFile'
import { renderComponent } from './renderPage'

interface Row {
  term: string
  share: number | null
}

const COLUMNS: TableColumn<Row>[] = [
  { header: 'Terme', type: 'text', readValue: (row) => row.term },
  { header: 'Part', type: 'percent', readValue: (row) => row.share },
]
const ROWS: Row[] = [
  { term: 'été', share: 12.5 },
  { term: 'panne', share: 1234 },
  { term: 'bug', share: null },
]

/** Return the first cell of each row, from top to bottom. */
function readTerms(): (string | null)[] {
  const rows = within(screen.getByRole('table')).getAllByRole('row').slice(1)
  return rows.map((row) => within(row).getAllByRole('cell')[0].textContent)
}

describe('CSV file', () => {
  test('French Excel reads the accents, the columns and the decimals', () => {
    expect(buildCsv(COLUMNS, ROWS, 'fr')).toBe(
      '\ufeffTerme;Part (%)\r\nété;12,5\r\npanne;1234\r\nbug;\r\n',
    )
  })

  test('an English file uses commas between columns', () => {
    expect(buildCsv(COLUMNS, ROWS.slice(0, 1), 'en')).toBe('\ufeffTerme,Part (%)\r\nété,12.5\r\n')
  })

  test.each([
    ['=HYPERLINK("https://piege.example")', `"'=HYPERLINK(""https://piege.example"")"`],
    ['+33', "'+33"],
    ['-1+1', "'-1+1"],
    ['@SUM(A1)', "'@SUM(A1)"],
  ])('a term written as a formula stays a text: %s', (term, expectedCell) => {
    const csv = buildCsv(COLUMNS.slice(0, 1), [{ term, share: 1 }], 'fr')
    expect(csv).toBe(`\ufeffTerme\r\n${expectedCell}\r\n`)
  })

  test('a separator or a quotation mark inside a text does not cut the cell', () => {
    const csv = buildCsv(COLUMNS.slice(0, 1), [{ term: 'dit "oui"; puis non', share: 1 }], 'fr')
    expect(csv).toContain('"dit ""oui""; puis non"')
  })
})

describe('table on screen', () => {
  test('a click on a column sorts it, and unknown values stay last', async () => {
    const { user } = renderComponent(
      <DataTable caption="Termes" fileName="termes" columns={COLUMNS} rows={ROWS} />,
    )
    expect(readTerms()).toEqual(['été', 'panne', 'bug'])

    await user.click(screen.getByRole('button', { name: 'Part' }))
    expect(readTerms()).toEqual(['panne', 'été', 'bug'])
    const header = screen.getByRole('columnheader', { name: 'Part' })
    expect(header.getAttribute('aria-sort')).toBe('descending')

    await user.click(screen.getByRole('button', { name: 'Part' }))
    expect(readTerms()).toEqual(['été', 'panne', 'bug'])
  })

  test('values are written in the format of their column', () => {
    renderComponent(<DataTable caption="Termes" fileName="t" columns={COLUMNS} rows={ROWS} />)
    expect(screen.getByRole('cell', { name: '12,5\u00a0%' })).toBeTruthy()
    expect(screen.getByRole('cell', { name: '–' })).toBeTruthy()
  })
})

describe('page numbers', () => {
  test.each([
    [1, 3, [1, 2, 3]],
    [1, 12, [1, 2, 3, 4, 5, 'gap', 12]],
    [4, 12, [1, 2, 3, 4, 5, 'gap', 12]],
    [6, 12, [1, 'gap', 5, 6, 7, 'gap', 12]],
    [9, 12, [1, 'gap', 8, 9, 10, 11, 12]],
    [12, 12, [1, 'gap', 8, 9, 10, 11, 12]],
  ])('page %p of %p shows its neighbours and both ends', (page, pageCount, places) => {
    expect(listPagePlaces(page, pageCount)).toEqual(places as (number | 'gap')[])
  })

  test('the buttons ask for another page', async () => {
    const onChange = mock()
    const { user } = renderComponent(<Pagination page={1} pageCount={3} onChange={onChange} />)
    expect(screen.getByRole('button', { name: 'Page précédente' })).toHaveProperty('disabled', true)
    await user.click(screen.getByRole('button', { name: 'Page suivante' }))
    await user.click(screen.getByRole('button', { name: 'Page 3' }))
    expect(onChange.mock.calls).toEqual([[2], [3]])
  })

  test('a single page needs no numbers', () => {
    renderComponent(<Pagination page={1} pageCount={1} onChange={() => {}} />)
    expect(screen.queryByRole('navigation')).toBeNull()
  })
})
