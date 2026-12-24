/**
 * Tells an English reader that a part of the page has no English version.
 *
 * The overview needs it when the team has not written the English texts of the watch
 * sheet. The French words then stay on screen, and this line says why.
 */

import { useLanguage } from './LanguageProvider'

/** `content` is the English name of that part, for example "Monitoring plan". */
export function FrenchContentNotice({ content }: { content: string }) {
  const { language } = useLanguage()
  if (language === 'fr') return null
  return <p className="text-caption text-ink-muted">{content}: available in French only.</p>
}
