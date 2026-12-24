/**
 * Automatic refresh: the live pages ask for new data every few seconds.
 *
 * This is what makes the *veille* visible in real time. It can be turned off, for
 * example to comment a chart calmly during a presentation.
 */

import { createContext, type ReactNode, useContext } from 'react'

import { useStoredChoice } from './useStoredChoice'

export const REFRESH_EVERY_SECONDS = 30

interface AutomaticRefreshChoice {
  isRefreshOn: boolean
  turnRefresh: (isOn: boolean) => void
}

const REFRESH_KEY = 'veille.refresh'

const AutomaticRefreshContext = createContext<AutomaticRefreshChoice | null>(null)

/** Tell every component inside whether the refresh is on. */
export function AutomaticRefreshProvider({ children }: { children: ReactNode }) {
  const [choice, saveChoice] = useStoredChoice({
    storage: 'session',
    key: REFRESH_KEY,
    choices: ['on', 'off'],
    defaultChoice: 'on',
  })

  return (
    <AutomaticRefreshContext
      value={{
        isRefreshOn: choice === 'on',
        turnRefresh: (isOn) => saveChoice(isOn ? 'on' : 'off'),
      }}
    >
      {children}
    </AutomaticRefreshContext>
  )
}

/** Return whether the refresh is on, and the function that turns it on or off. */
export function useAutomaticRefresh(): AutomaticRefreshChoice {
  const choice = useContext(AutomaticRefreshContext)
  if (choice === null) {
    throw new Error('useAutomaticRefresh needs an <AutomaticRefreshProvider> around it')
  }
  return choice
}
