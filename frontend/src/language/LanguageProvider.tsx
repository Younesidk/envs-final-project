/**
 * The language of the app: French (by default) or English, chosen in the menu.
 *
 * Every sentence shown on screen is written in both languages, side by side:
 *
 *     const { say } = useLanguage()
 *     <h1>{say('Alertes', 'Alerts')}</h1>
 *
 * So a reader sees the two versions together, and none can be forgotten.
 *
 * The API writes French. `backendText/` says its known sentences in English (alerts,
 * briefs, suggestions), and the watch sheet can carry its own English texts. When it has
 * none, `FrenchContentNotice` tells it to an English reader.
 *
 * Only these keep their language: posts, the notes of the analyst, and a sentence of the
 * API that `backendText/` does not know.
 */

import { createContext, type ReactNode, useContext, useEffect } from 'react'

import { useStoredChoice } from '../settings/useStoredChoice'
import { preventBadLineBreaks } from './formatting'

export type Language = 'fr' | 'en'

/** Returns the text in the language of the user. French comes first. */
export type Say = (french: string, english: string) => string

/** A text in both languages, for the lists written at the top of a file. */
export type BilingualText = readonly [french: string, english: string]

interface LanguageChoice {
  language: Language
  chooseLanguage: (language: Language) => void
  say: Say
}

const LANGUAGES: readonly Language[] = ['fr', 'en']
// The small script of `index.html` reads the same key before the app starts.
const LANGUAGE_KEY = 'veille.language'

const LanguageContext = createContext<LanguageChoice | null>(null)

/** Give the language to every component inside. */
export function LanguageProvider({ children }: { children: ReactNode }) {
  const [language, chooseLanguage] = useStoredChoice({
    storage: 'local',
    key: LANGUAGE_KEY,
    choices: LANGUAGES,
    defaultChoice: 'fr',
  })

  // Screen readers choose their voice, and browsers their dictionary, with this.
  useEffect(() => {
    document.documentElement.lang = language
  }, [language])

  const say: Say = (french, english) =>
    language === 'fr' ? preventBadLineBreaks(french) : english

  return <LanguageContext value={{ language, chooseLanguage, say }}>{children}</LanguageContext>
}

/** Return the language, the function that changes it, and `say`. */
export function useLanguage(): LanguageChoice {
  const choice = useContext(LanguageContext)
  if (choice === null) throw new Error('useLanguage needs a <LanguageProvider> around it')
  return choice
}
