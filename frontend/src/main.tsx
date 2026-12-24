/** Where the browser starts: loads the styles and draws the app in `index.html`. */

import './design/base.css'

import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { createBrowserRouter } from 'react-router'

import { createQueryClient } from './api/queryClient'
import { App } from './App'
import { routes } from './routes'

const root = document.getElementById('root')
if (root === null) throw new Error('index.html must contain <div id="root">')

createRoot(root).render(
  <StrictMode>
    <App router={createBrowserRouter(routes)} queryClient={createQueryClient()} />
  </StrictMode>,
)
