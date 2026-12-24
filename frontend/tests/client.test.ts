/** Tests of the API client, without a network: a fake `fetch` answers. */

import { describe, expect, test } from 'bun:test'

import * as client from '../src/api/client'
import { ApiRefusedRequestError, ApiUnavailableError } from '../src/api/errors'
import { answerUnreachable, answerWithError, installFakeFetch } from './fakeApi'

/** Run a request that must fail, and return its error. */
async function catchError(request: Promise<unknown>): Promise<unknown> {
  return request.then(
    () => {
      throw new Error('The request should have failed')
    },
    (error: unknown) => error,
  )
}

const answerOne = () => Response.json({ id: 1 })

describe('requests', () => {
  test.each([
    ['/watch-sheet', {}, () => client.getWatchSheet()],
    ['/mentions/overview', { hours: '24' }, () => client.getOverview(24)],
    ['/mentions/timeline', { hours: '6', slice_minutes: '15' }, () => client.getTimeline(6, 15)],
    ['/mentions/share-of-voice', { hours: '24' }, () => client.getShareOfVoice(24)],
    ['/mentions/tone', { hours: '24' }, () => client.getToneByBrand(24)],
    ['/mentions/watch-types', { hours: '24' }, () => client.getWatchTypes(24)],
    ['/mentions/history', { days: '30' }, () => client.getHistory(30)],
    ['/sources/credibility', { hours: '24' }, () => client.getSourceCredibility(24)],
    ['/trends', { limit: '30' }, () => client.getTrends()],
    ['/graph', { hours: '24', maximum_nodes: '60' }, () => client.getReplyGraph(24, 60)],
    ['/alerts', {}, () => client.getAlerts()],
    ['/refinements', {}, () => client.getRefinements()],
    ['/briefs', {}, () => client.getBriefs()],
    ['/briefs/4/pdf', {}, () => client.getBriefPdf(4)],
  ])('each function asks for the route of the contract: %s', async (route, parameters, ask) => {
    const requests = installFakeFetch(answerOne)
    await ask()
    expect(requests).toEqual([{ method: 'GET', route, parameters, body: undefined }])
  })

  test('filters left empty are not sent', async () => {
    const requests = installFakeFetch(answerOne)
    await client.getItems({ hours: 24, brand: 'Claude', tone: null, limit: 20, offset: 40 })
    expect(requests[0].parameters).toEqual({
      hours: '24',
      brand: 'Claude',
      limit: '20',
      offset: '40',
    })
  })

  test('a verdict is sent with its note', async () => {
    const requests = installFakeFetch(answerOne)
    const verdict = { status: 'rejected', analyst_note: 'Publicité' } as const
    await client.sendAlertVerdict(7, verdict)
    expect(requests[0]).toMatchObject({ method: 'PATCH', route: '/alerts/7', body: verdict })
  })

  test('creating a brief sends the period', async () => {
    const requests = installFakeFetch(answerOne)
    await client.createBrief(168)
    expect(requests[0]).toMatchObject({ method: 'POST', route: '/briefs', body: { hours: 168 } })
  })
})

describe('errors', () => {
  test('a stopped API is recognised behind the proxy', async () => {
    installFakeFetch(answerUnreachable)
    expect(await catchError(client.getWatchSheet())).toBeInstanceOf(ApiUnavailableError)
  })

  test('no connection at all is also an unavailable API', async () => {
    installFakeFetch(() => Promise.reject(new TypeError('Failed to fetch')))
    expect(await catchError(client.getWatchSheet())).toBeInstanceOf(ApiUnavailableError)
  })

  test('the explanation of the API is kept for the user', async () => {
    installFakeFetch(answerWithError(404, "Ce brief n'existe pas."))
    const error = await catchError(client.getBriefPdf(99))
    expect(error).toBeInstanceOf(ApiRefusedRequestError)
    expect(error).toMatchObject({ statusCode: 404, frenchMessage: "Ce brief n'existe pas." })
  })

  test('a crash without explanation is still an API error', async () => {
    installFakeFetch(() => new Response('Internal Server Error', { status: 500 }))
    const error = await catchError(client.getWatchSheet())
    expect(error).toMatchObject({ statusCode: 500, frenchMessage: null })
  })
})
