/**
 * Gives the texts of the backend in the language of the user.
 *
 * Example:
 *
 *     const readBackendText = useBackendText()
 *     const message = readBackendText(alert.message)
 *     <p lang={message.language}>{message.text}</p>
 */

import { useWatchSheet } from '../../api/queries'
import { preventBadLineBreaks } from '../formatting'
import { type Language, useLanguage } from '../LanguageProvider'
import { translateBackendText } from './translateBackendText'

export interface TextInItsLanguage {
  text: string
  /** Goes in the `lang` attribute: screen readers choose their voice with it. */
  language: Language
}

/** Return the function that reads one sentence of the backend. */
export function useBackendText() {
  const { language } = useLanguage()
  const { data: watchSheet } = useWatchSheet()

  return function readBackendText(frenchText: string): TextInItsLanguage {
    const english = language === 'en' ? translateBackendText(frenchText, watchSheet) : null
    if (english !== null) return { text: english, language: 'en' }
    return { text: preventBadLineBreaks(frenchText), language: 'fr' }
  }
}
