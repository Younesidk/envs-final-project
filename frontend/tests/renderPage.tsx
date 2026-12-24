/** Opens the app, or a single component, as a user would see it. */

import { render } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import type { ReactNode } from 'react'
import { createMemoryRouter, type RouteObject } from 'react-router'

import { createQueryClient } from '../src/api/queryClient'
import { App } from '../src/App'
import { routes } from '../src/routes'
import { FULL_ANSWERS, type FakeAnswers } from './fakeAnswers'
import { answerFrom, type AnswerRequest, installFakeFetch } from './fakeApi'

/**
 * Open the whole app at an address, with a fake API behind it.
 *
 * Example:
 *
 *     const { user, requests } = renderPage('/alertes', EMPTY_ANSWERS)
 *     expect(await screen.findByText(/Aucune alerte/)).toBeTruthy()
 *
 * French writes a non-breaking space before ":" or "%". `getByText` accepts a normal space
 * in its place, but the `name` of `getByRole` does not: write `\u00a0`, or a pattern.
 *
 * Instead of the answers, you can give a function that answers each request, such as
 * `answerUnreachable`.
 */
export function renderPage(route: string, answers: FakeAnswers | AnswerRequest = FULL_ANSWERS) {
  return openApp(routes, route, answers)
}

/** Draw one component alone, with everything that surrounds it in the app. */
export function renderComponent(
  component: ReactNode,
  answers: FakeAnswers | AnswerRequest = FULL_ANSWERS,
) {
  return openApp([{ path: '*', element: component }], '/', answers)
}

function openApp(
  appRoutes: RouteObject[],
  route: string,
  answers: FakeAnswers | AnswerRequest,
) {
  const requests = installFakeFetch(typeof answers === 'function' ? answers : answerFrom(answers))
  const router = createMemoryRouter(appRoutes, { initialEntries: [route] })

  // A second try would make each test of an error wait for one second.
  const queryClient = createQueryClient()
  const { queries, ...otherOptions } = queryClient.getDefaultOptions()
  queryClient.setDefaultOptions({ ...otherOptions, queries: { ...queries, retry: false } })

  const view = render(<App router={router} queryClient={queryClient} />)
  return { ...view, user: userEvent.setup(), requests, router, queryClient }
}
