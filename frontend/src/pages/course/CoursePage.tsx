/**
 * The course in the app: where each course concept is applied.
 *
 * This page asks nothing to the API, so it also works when the API is stopped.
 *
 * Course: Chapter 1 §7 (law and ethics), Chapter 2 §3 (the six steps), Chapter 3 §1.1
 * (from *donnée* to *connaissance*) and the *trèfle fonctionnel* of the tools.
 */

import { useLanguage } from '../../language/LanguageProvider'
import { PageHeader } from '../../layout/PageHeader'
import { EthicsSection } from './EthicsSection'
import { StepsSection } from './StepsSection'
import { ToolCloverSection } from './ToolCloverSection'

/** Draw the page. */
export function CoursePage() {
  const { say } = useLanguage()

  return (
    <>
      <PageHeader title={say("Le cours dans l'application", 'Course concepts')} />
      <div className="space-y-16">
        <StepsSection />
        <ToolCloverSection />
        <EthicsSection />
      </div>
    </>
  )
}
