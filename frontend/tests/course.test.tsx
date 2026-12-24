/** Tests of the page "Le cours dans l'application": the steps, the clover and the ethics. */

import { describe, expect, test } from 'bun:test'
import { screen, within } from '@testing-library/react'

import { CoursePage } from '../src/pages/course/CoursePage'
import { answerUnreachable } from './fakeApi'
import { renderComponent, renderPage } from './renderPage'

const COURSE_ROUTE = '/cours'

describe('course page', () => {
  test('it asks nothing to the API, so it works when the API is stopped', async () => {
    // Alone, because the menu around it counts the alerts.
    const { requests } = renderComponent(<CoursePage />, answerUnreachable)
    expect(await screen.findByRole('table')).toBeTruthy()
    expect(screen.queryByRole('alert')).toBeNull()
    expect(requests).toEqual([])
  })

  test('the table shows what each step gives, in the order of the course', async () => {
    renderPage(COURSE_ROUTE)
    const table = within(await screen.findByRole('table'))
    const columns = table.getAllByRole('columnheader').map((header) => header.textContent)
    expect(columns).toEqual(['Étape', 'On obtient', 'Notions du cours', "Dans l'application"])

    const rows = table.getAllByRole('row').slice(1)
    const results = rows.map((row) => within(row).getAllByRole('cell')[1].textContent)
    expect(results).toEqual([
      'Une question',
      'Des données',
      'Des informations',
      'Des connaissances',
      'Des résultats',
      'Une mémoire',
    ])
    expect(table.getByRole('row', { name: /^1 Définir les besoins/ })).toBeTruthy()
  })

  test('the process goes back to the first step', async () => {
    renderPage(COURSE_ROUTE)
    expect(await screen.findByText("Puis retour à l'étape 1.")).toBeTruthy()
    expect(screen.getByText(/modèle de Thiétart \(1984\)/)).toBeTruthy()
  })

  test('the clover is described, and its tools are also a list', async () => {
    renderPage(COURSE_ROUTE)
    const drawing = await screen.findByRole('img', { name: /Cette application est au centre/ })
    expect(drawing.querySelectorAll('circle')).toHaveLength(3)
    expect(drawing.querySelector('mark')?.textContent).toBe('cette application')

    const centre = screen.getByText('Collecte, analyse et diffusion')
    expect(centre.nextElementSibling?.textContent).toContain('Progiciel de veille')
    expect(screen.getByText("D'après Duale (2010).")).toBeTruthy()
  })

  test('the four commitments about the law and the people are there', async () => {
    renderPage(COURSE_ROUTE)
    const title = 'Une veille légale et respectueuse'
    const ethics = within(await screen.findByRole('region', { name: title }))
    expect(ethics.getAllByRole('listitem')).toHaveLength(4)
    expect(ethics.getByText(/loi algérienne 18-07/)).toBeTruthy()
  })

  test('in English, the course terms stay in French and are marked as such', async () => {
    localStorage.setItem('veille.language', 'en')
    const { container } = renderPage(COURSE_ROUTE)
    const table = await screen.findByRole('table')
    const term = within(table).getByText('signaux faibles')
    expect(term.lang).toBe('fr')
    expect(container.querySelector('main')?.textContent).not.toContain('*')
    expect(screen.getByRole('heading', { level: 1, name: 'Course concepts' })).toBeTruthy()
    expect(screen.getByText('Then back to step 1.')).toBeTruthy()
    expect(screen.getByRole('img', { name: /This app is at the centre/ })).toBeTruthy()
  })
})
