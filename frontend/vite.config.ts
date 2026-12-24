/**
 * How the interface is built and served.
 *
 * `bun run dev` serves the source files, `bun run start` serves the built files. In
 * both cases the browser only talks to http://127.0.0.1:5173, and this server passes
 * the requests that start with `/api` on to the API (see `server/apiProxy.ts`).
 */

import tailwindcss from '@tailwindcss/vite'
import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

import { createApiProxy } from './server/apiProxy.ts'

// This address keeps the app on this computer, closed to the network.
const HOST = '127.0.0.1'
const PORT = 5173

export default defineConfig(({ mode }) => {
  // `strictPort`: if the port is taken, fail instead of silently moving to another one.
  const server = { host: HOST, port: PORT, strictPort: true, proxy: createApiProxy(mode) }

  return {
    plugins: [react(), tailwindcss()],
    server,
    preview: server,
    // Vite can give the content of .env files to the browser. We never want that.
    envDir: false as const,
    // The first versions that understand `light-dark()`, used in `design/tokens.css`.
    build: { target: ['chrome123', 'edge123', 'firefox120', 'safari17.5'] },
  }
})
