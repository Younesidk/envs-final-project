/**
 * Alerts: a human confirms or rejects what the app has noticed.
 *
 * Course: step 5, *diffuser l'information*, and the way back to step 1.
 */

import { useAlerts, useRefinements } from '../../api/queries'
import { useLanguage } from '../../language/LanguageProvider'
import { PageHeader } from '../../layout/PageHeader'
import { QueryBoundary } from '../../ui/QueryBoundary'
import { AlertDesk } from './AlertDesk'
import { AlertsSkeleton } from './AlertsSkeleton'
import { RefinementSection } from './RefinementSection'

/** Draw the page. */
export function AlertsPage() {
  const alerts = useAlerts()
  const refinements = useRefinements()

  return (
    <>
      <AlertsHeader />
      <QueryBoundary queries={[alerts, refinements]} loading={<AlertsSkeleton />}>
        {([alertList, suggestions]) => (
          <div className="space-y-16">
            <AlertDesk alerts={alertList} />
            <RefinementSection refinements={suggestions} />
          </div>
        )}
      </QueryBoundary>
    </>
  )
}

function AlertsHeader() {
  const { say } = useLanguage()
  return (
    <PageHeader
      title={say('Alertes', 'Alerts')}
      introduction={say(
        "L'application signale, l'analyste décide. Lisez les publications qui justifient " +
          "l'alerte, puis confirmez-la ou rejetez-la.",
        'The app raises alerts, and an analyst decides. Read the publications behind each ' +
          'alert, then confirm or reject it.',
      )}
    />
  )
}
