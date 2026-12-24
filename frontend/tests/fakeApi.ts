/** Answers in place of the network, and remembers the requests of the app. */

import { API_UNREACHABLE_HEADER } from '../src/api/unreachableHeader'
import { ANALYSED_ITEM, BRIEF, type FakeAnswers, PENDING_ALERT } from './fakeAnswers'

export interface SentRequest {
  method: string
  /** The route without `/api`: "/items". */
  route: string
  parameters: Record<string, string>
  /** The decoded JSON of a POST or a PATCH. */
  body: unknown
}

/** Returns the answer to one request. */
export type AnswerRequest = (request: SentRequest) => Response | Promise<Response>

/** Replace `fetch` for this test. Return the list where the requests will appear. */
export function installFakeFetch(answer: AnswerRequest): SentRequest[] {
  const requests: SentRequest[] = []

  const fakeFetch = async (address: string, options: RequestInit = {}) => {
    const url = new URL(address, 'http://127.0.0.1:5173')
    const request: SentRequest = {
      method: options.method ?? 'GET',
      route: url.pathname.replace('/api', ''),
      parameters: Object.fromEntries(url.searchParams),
      body: options.body ? JSON.parse(String(options.body)) : undefined,
    }
    requests.push(request)
    return answer(request)
  }
  globalThis.fetch = fakeFetch as typeof fetch
  return requests
}

/** An API that works, with the given answers. */
export function answerFrom(answers: FakeAnswers): AnswerRequest {
  return ({ method, route }) => {
    if (route.endsWith('/pdf')) return new Response('%PDF-1.4')
    if (method === 'POST') return Response.json(BRIEF, { status: 201 })
    if (method === 'PATCH') return Response.json({ ...PENDING_ALERT, evidence: [ANALYSED_ITEM] })
    return Response.json(answers[route as keyof FakeAnswers])
  }
}

/** Behave as if nobody had started the API: the proxy answers in its place. */
export function answerUnreachable(): Response {
  return new Response(null, { status: 502, headers: { [API_UNREACHABLE_HEADER]: 'yes' } })
}

/** An API that answers with an error code and its explanation in French. */
export function answerWithError(statusCode: number, detail: string): AnswerRequest {
  return () => Response.json({ detail }, { status: statusCode })
}
