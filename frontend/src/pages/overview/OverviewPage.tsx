/**
 * Overview: the question of the veille and its main indicators.
 *
 * Course: step 1, *définir les besoins* (the question and the decision-maker), then the
 * measures of *e-réputation* (mentions, *part de voix*, tone).
 */

import { useWatchSheet } from '../../api/queries'
import { useLanguage } from '../../language/LanguageProvider'
import { PageHeader } from '../../layout/PageHeader'
import { PeriodSelector } from '../../layout/PeriodSelector'
import { RefreshSwitch } from '../../layout/RefreshSwitch'
import { Indicators } from './Indicators'
import { ResearchPlan } from './ResearchPlan'

/** Draw the page. */
export function OverviewPage() {
  const { say } = useLanguage()
  const { data: watchSheet } = useWatchSheet()

  return (
    <>
      <PageHeader
        title={say("Vue d'ensemble", 'Overview')}
        controls={
          <>
            <PeriodSelector />
            <RefreshSwitch />
          </>
        }
      />
      <div className="space-y-12">
        <ResearchPlan />
        {/* The indicators wait for the question: they only make sense next to it, and an
            API that is stopped is then explained once. */}
        {watchSheet && <Indicators />}
      </div>
    </>
  )
}
