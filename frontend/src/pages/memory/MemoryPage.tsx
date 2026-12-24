/**
 * Memory: the daily indicators kept for the long term.
 *
 * Course: step 6, *stockage de l'information*. The texts expire, the indicators stay, so
 * that a future veille can compare itself with the past.
 */

import { useHistory, useWatchSheet } from '../../api/queries'
import { useLanguage } from '../../language/LanguageProvider'
import { PageHeader } from '../../layout/PageHeader'
import { useStoredChoice } from '../../settings/useStoredChoice'
import { EmptyMessage } from '../../ui/EmptyMessage'
import { QueryBoundary } from '../../ui/QueryBoundary'
import { SegmentedControl } from '../../ui/SegmentedControl'
import { Skeleton } from '../../ui/Skeleton'
import { ArchivedToneChart } from './ArchivedToneChart'
import { DailyMentionsChart } from './DailyMentionsChart'
import { DEFAULT_HISTORY_ID, HISTORY_LENGTHS, readHistoryDays } from './historyLengths'

/** Draw the page. */
export function MemoryPage() {
  const { say } = useLanguage()
  const [historyId, chooseHistory] = useStoredChoice({
    storage: 'session',
    key: 'veille.history',
    choices: HISTORY_LENGTHS.map((length) => length.id),
    defaultChoice: DEFAULT_HISTORY_ID,
  })

  return (
    <>
      <PageHeader
        title={say('Mémoire de la veille', 'Archive')}
        introduction={say(
          'Les textes des publications expirent après la durée fixée dans la fiche de ' +
            'veille. Seuls les totaux par jour sont gardés longtemps : ils servent de point ' +
            'de comparaison pour une prochaine veille.',
          'Publication texts expire after the time set in the monitoring plan. Only daily ' +
            'totals are kept long term, as a point of comparison for future monitoring.',
        )}
        controls={
          <SegmentedControl
            label={say('Historique', 'History')}
            options={HISTORY_LENGTHS.map(({ id, label }) => ({ value: id, label: say(...label) }))}
            value={historyId}
            onChange={chooseHistory}
          />
        }
      />
      <Archive days={readHistoryDays(historyId)} />
    </>
  )
}

/** The two charts, or the reason why there is nothing to draw. */
function Archive({ days }: { days: number }) {
  const { say } = useLanguage()
  const history = useHistory(days)
  // The charts take the colours of the brands from the watch sheet.
  const watchSheet = useWatchSheet()

  return (
    <QueryBoundary queries={[history, watchSheet]} loading={<ArchiveSkeleton />}>
      {([indicators]) => {
        if (indicators.length === 0) {
          return (
            <EmptyMessage
              title={say(
                "Aucune donnée pour cette période : aucun jour n'est encore archivé.",
                'No data in this period: no days have been archived yet',
              )}
            >
              {say(
                "L'archivage est fait par l'étape 6 du traitement.",
                'Archiving is done by step 6 of the pipeline.',
              )}
            </EmptyMessage>
          )
        }
        return (
          <div className="space-y-16">
            <DailyMentionsChart indicators={indicators} days={days} />
            {/* Narrower than the timeline, which is the main drawing of the page. */}
            <div className="max-w-[48rem]">
              <ArchivedToneChart indicators={indicators} />
            </div>
          </div>
        )
      }}
    </QueryBoundary>
  )
}

function ArchiveSkeleton() {
  return (
    <div className="space-y-16">
      <Skeleton className="h-120 w-full" />
      <Skeleton className="h-80 w-full max-w-[48rem]" />
    </div>
  )
}
