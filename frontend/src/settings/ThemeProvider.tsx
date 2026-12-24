/**
 * The theme: light, dark, or the one of the computer (by default).
 *
 * The choice becomes `<html data-theme="dark">`. The colours follow in
 * `design/tokens.css`, without drawing any component again.
 */

import { createContext, type ReactNode, useContext, useLayoutEffect } from 'react'

import { useStoredChoice } from './useStoredChoice'

export type Theme = 'system' | 'light' | 'dark'

interface ThemeChoice {
  theme: Theme
  chooseTheme: (theme: Theme) => void
}

const THEMES: readonly Theme[] = ['system', 'light', 'dark']
// The small script of `index.html` reads the same key before the first paint.
const THEME_KEY = 'veille.theme'

const ThemeContext = createContext<ThemeChoice | null>(null)

/** Apply the theme to the page, and let the components inside change it. */
export function ThemeProvider({ children }: { children: ReactNode }) {
  const [theme, chooseTheme] = useStoredChoice({
    storage: 'local',
    key: THEME_KEY,
    choices: THEMES,
    defaultChoice: 'system',
  })

  useLayoutEffect(() => {
    if (theme === 'system') delete document.documentElement.dataset.theme
    else document.documentElement.dataset.theme = theme
  }, [theme])

  return <ThemeContext value={{ theme, chooseTheme }}>{children}</ThemeContext>
}

/** Return the chosen theme, and the function that changes it. */
export function useTheme(): ThemeChoice {
  const choice = useContext(ThemeContext)
  if (choice === null) throw new Error('useTheme needs a <ThemeProvider> around it')
  return choice
}
