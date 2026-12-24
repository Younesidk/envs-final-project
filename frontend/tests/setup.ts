/** Runs before all the tests: gives them a browser page (happy-dom) without a browser. */

import { GlobalRegistrator } from '@happy-dom/global-registrator'
import { afterEach } from 'bun:test'

// `renderPage` answers in place of the network, so the real functions of Bun are enough.
const { fetch, Response, Headers, Blob, AbortSignal, AbortController } = globalThis
GlobalRegistrator.register({ url: 'http://127.0.0.1:5173/' })
Object.assign(globalThis, { fetch, Response, Headers, Blob, AbortSignal, AbortController })

// Imported after the line above, because this library looks for the page when it loads.
const { cleanup, configure } = await import('@testing-library/react')

// By default a failed search prints the whole page, hundreds of lines. One is enough.
configure({
  getElementError: (message) => new Error(message?.split('\n')[0]),
  // The first page of a test loads its file: on a busy computer, 1 second is too short.
  asyncUtilTimeout: 5000,
})

// React warns when an answer of the fake API arrives and the test does not wait for it.
// That is normal here: a test about the menu does not care about the numbers of the page.
const reportError = console.error
console.error = (...messages: unknown[]) => {
  if (!String(messages[0]).includes('not wrapped in act')) reportError(...messages)
}

afterEach(() => {
  cleanup()
  localStorage.clear()
  sessionStorage.clear()
  delete document.documentElement.dataset.theme
})
