/**
 * Passes the requests of the browser on to the API.
 *
 * It sits between the browser and FastAPI, in development and in the built app. Thanks
 * to it the browser only knows one address, so the API needs no permission for other
 * addresses (CORS), and its own address never reaches the browser.
 */

import type { ServerResponse } from 'node:http'
import path from 'node:path'

import { loadEnv, type ProxyOptions } from 'vite'

import { API_UNREACHABLE_HEADER } from '../src/api/unreachableHeader.ts'

const PROJECT_FOLDER = path.resolve(import.meta.dirname, '../..')
const ADDRESS_VARIABLE = 'VEILLE_API_URL'
const DEFAULT_API_ADDRESS = 'http://127.0.0.1:8000'
const BAD_GATEWAY = 502

/** Return the proxy settings: everything under `/api` goes to the API. */
export function createApiProxy(mode: string): Record<string, ProxyOptions> {
  return {
    '/api': {
      target: readApiAddress(mode),
      changeOrigin: true,
      configure: (proxy) => {
        proxy.on('error', (_error, _request, response) => {
          // For a web socket Vite gives a socket here. The API has none.
          if ('writeHead' in response) answerApiUnreachable(response)
        })
      },
    },
  }
}

/**
 * Read the address of the API from the environment, or from `.env` in the project folder.
 *
 * That file also holds a secret, so we take this one variable and nothing else.
 */
function readApiAddress(mode: string): string {
  const variables = loadEnv(mode, PROJECT_FOLDER, ADDRESS_VARIABLE)
  const address = variables[ADDRESS_VARIABLE] || DEFAULT_API_ADDRESS
  // On Windows, "localhost" is first tried as an IPv6 address. The API does not listen
  // there, and Windows waits 2 seconds before trying IPv4.
  return address.replace('//localhost', '//127.0.0.1')
}

/**
 * Tell the browser that nobody answered behind the proxy.
 *
 * Without the header, the page could not tell "the API is stopped" from "the API
 * crashed", and the user needs different advice for each.
 */
function answerApiUnreachable(response: ServerResponse): void {
  if (response.headersSent) return
  response.writeHead(BAD_GATEWAY, { [API_UNREACHABLE_HEADER]: 'yes' })
  response.end()
}
