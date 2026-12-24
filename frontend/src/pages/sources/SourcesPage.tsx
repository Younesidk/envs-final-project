/**
 * Sources: how much each source can be trusted.
 *
 * Course: step 4, *critères de l'information* (Chapter 3, §1.2): fiabilité, réputation,
 * objectivité, exactitude, actualité. The rules behind the marks are in the backend,
 * step 4. If they change, update the texts of this page.
 */

import { useSourceCredibility } from '../../api/queries'
import type { SourceCredibilityView } from '../../api/types'
import { ChartFrame } from '../../charts/ChartFrame'
import { useLanguage } from '../../language/LanguageProvider'
import { PageHeader } from '../../layout/PageHeader'
import { PeriodSelector } from '../../layout/PeriodSelector'
import { usePeriod } from '../../settings/PeriodProvider'
import { EmptyPeriodMessage } from '../../ui/EmptyMessage'
import { QueryBoundary } from '../../ui/QueryBoundary'
import { Skeleton } from '../../ui/Skeleton'
import { CriteriaDefinitions } from './CriteriaDefinitions'
import { CredibilityMatrix } from './CredibilityMatrix'
import { useCredibilityTable } from './useCredibilityTable'

// The watch sheet has seven sources.
const ROWS_WHILE_LOADING = 7

/** Draw the page. */
export function SourcesPage() {
  const { say } = useLanguage()
  const { period } = usePeriod()
  const credibility = useSourceCredibility(period.hours)

  return (
    <>
      <PageHeader
        title={say('Crédibilité des sources', 'Source credibility')}
        introduction={<EstimateWarning />}
        controls={<PeriodSelector />}
      />
      <QueryBoundary queries={[credibility]} loading={<LoadingMatrix />}>
        {([sources]) =>
          sources.length === 0 ? <EmptyPeriodMessage /> : <Credibility sources={sources} />
        }
      </QueryBoundary>
    </>
  )
}

/** The first thing to read on this page: nobody may take these marks for facts. */
function EstimateWarning() {
  const { say } = useLanguage()

  return (
    <div className="space-y-3">
      <p className="text-ink">
        {say('Ces notes sont des ', 'These ratings are ')}
        <strong className="font-semibold">{say('estimations', 'estimates')}</strong>
        {say(', pas des faits.', ', not facts.')}
      </p>
      <p>
        {say(
          "La fiabilité et la réputation sont un jugement de l'équipe, écrit dans la fiche de " +
            "veille. L'objectivité, l'exactitude et l'actualité sont calculées par des règles " +
            'simples sur chaque publication.',
          "Reliability and reputation are the team's judgement, set in the monitoring plan. " +
            'Objectivity, accuracy and timeliness are calculated for each publication with ' +
            'simple rules.',
        )}
      </p>
    </div>
  )
}

function Credibility({ sources }: { sources: readonly SourceCredibilityView[] }) {
  const { say } = useLanguage()
  const mostCredibleFirst = sources.toSorted(
    (first, second) => second.credibility - first.credibility,
  )

  return (
    <div className="space-y-8">
      <ChartFrame
        title={say(
          'Note moyenne de chaque source, de 1 à 5, pour les cinq critères du cours',
          'Average source ratings, 1 to 5, for the five course criteria',
        )}
        explanation={say(
          'De la source la plus crédible à la moins crédible. Plus une case se détache du ' +
            'fond, plus la note est haute.',
          'From most to least credible. The more a cell stands out from the background, the ' +
            'higher the rating.',
        )}
        table={useCredibilityTable(mostCredibleFirst)}
      >
        <CredibilityMatrix sources={mostCredibleFirst} />
      </ChartFrame>
      <CriteriaDefinitions />
    </div>
  )
}

/** The title, the explanation, then one line per source. */
function LoadingMatrix() {
  return (
    <div>
      <Skeleton className="h-7 w-full max-w-160" />
      <Skeleton className="mt-3 h-10 w-full max-w-prose" />
      <div className="mt-20 space-y-2">
        {Array.from({ length: ROWS_WHILE_LOADING }, (_, position) => (
          <Skeleton key={position} className="h-12 w-full" />
        ))}
      </div>
    </div>
  )
}
