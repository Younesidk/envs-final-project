/**
 * The app: the choices of the user, the memory of the data, and the current page.
 *
 * The tests open the same component with their own router and their own memory.
 */

import { type QueryClient, QueryClientProvider } from '@tanstack/react-query'
import type { ComponentProps } from 'react'
import { RouterProvider } from 'react-router/dom'

import { LanguageProvider } from './language/LanguageProvider'
import { AutomaticRefreshProvider } from './settings/AutomaticRefreshProvider'
import { PeriodProvider } from './settings/PeriodProvider'
import { ThemeProvider } from './settings/ThemeProvider'
import { ToastProvider } from './ui/Toast'

interface AppProps {
  router: ComponentProps<typeof RouterProvider>['router']
  queryClient: QueryClient
}

/** Put everything together. Each provider gives one thing to all the pages inside. */
export function App({ router, queryClient }: AppProps) {
  return (
    <LanguageProvider>
      <ThemeProvider>
        <PeriodProvider>
          <AutomaticRefreshProvider>
            <QueryClientProvider client={queryClient}>
              <ToastProvider>
                <RouterProvider router={router} />
              </ToastProvider>
            </QueryClientProvider>
          </AutomaticRefreshProvider>
        </PeriodProvider>
      </ThemeProvider>
    </LanguageProvider>
  )
}
