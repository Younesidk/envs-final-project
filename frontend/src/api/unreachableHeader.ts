/**
 * The sign that the proxy adds to its answer when the API is stopped.
 *
 * It has its own file because two programs read it: the proxy (`server/apiProxy.ts`),
 * which writes it, and the browser (`client.ts`), which looks for it.
 */

export const API_UNREACHABLE_HEADER = 'x-veille-api-unreachable'
