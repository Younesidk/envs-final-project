/**
 * Weak signals: terms used more often than usual, strongest rise first.
 *
 * Course: step 4, *analyser les informations*, detection of *signaux faibles*. The app
 * only proposes candidates: deciding what they mean is the job of a human.
 */

import { useTrends } from '../../api/queries'
import type { TermTrendView } from '../../api/types'
import { ChartFrame } from '../../charts/ChartFrame'
import { useFormatting } from '../../language/useFormatting'
import { useLanguage } from '../../language/LanguageProvider'
import { PATHS } from '../../layout/menu'
import { PageHeader } from '../../layout/PageHeader'
import { RefreshSwitch } from '../../layout/RefreshSwitch'
import { EmptyMessage } from '../../ui/EmptyMessage'
import { PageLink } from '../../ui/PageLink'
import { QueryBoundary } from '../../ui/QueryBoundary'
import { Skeleton } from '../../ui/Skeleton'
import { RisingTermBars } from './RisingTermBars'
import { useTrendTable } from './useTrendTable'

// More terms would not fit on a projected screen. The table gives them all.
const TERMS_IN_CHART = 10

/** Draw the page. */
export function WeakSignalsPage() {
  const { say } = useLanguage()
  const trends = useTrends({ isLive: true })

  return (
    <>
      <PageHeader
        title={say('Signaux faibles', 'Weak signals')}
        introduction={<Introduction />}
        controls={<RefreshSwitch />}
      />
      <QueryBoundary queries={[trends]} loading={<LoadingTrends />}>
        {([risingTerms]) =>
          risingTerms.length === 0 ? <NoTrend /> : <Trends trends={risingTerms} />
        }
      </QueryBoundary>
    </>
  )
}

/** What a weak signal is. The warning is in ink: nobody may miss it. */
function Introduction() {
  const { say } = useLanguage()

  return (
    <div className="space-y-3">
      <p>
        {say(
          'Un signal faible est un indice encore discret, qui peut annoncer un changement. ' +
            "L'application repère les termes plus fréquents que d'habitude, de la plus forte " +
            'hausse à la plus faible.',
          'A weak signal is an early, subtle clue that may point to a change. The app finds ' +
            'terms used more often than usual, strongest rise first.',
        )}
      </p>
      <p className="text-ink">
        {say('Ce sont des ', 'These are ')}
        <strong className="font-semibold">
          {say('candidats à vérifier par un humain', 'candidates for a human to check')}
        </strong>
        {say(
          " : une hausse peut aussi venir d'une plaisanterie, d'une publicité ou du hasard.",
          ': a rise can also come from a joke, an advert or chance.',
        )}
      </p>
    </div>
  )
}

function Trends({ trends }: { trends: readonly TermTrendView[] }) {
  const { say } = useLanguage()

  return (
    <div className="space-y-8">
      <ChartFrame
        title={say(
          'Termes en hausse : fréquence récente et fréquence habituelle',
          'Rising terms: recent and usual frequency',
        )}
        explanation={<CalculationNote calculatedAt={trends[0].calculated_at} />}
        table={useTrendTable(trends)}
      >
        <RisingTermBars trends={trends.slice(0, TERMS_IN_CHART)} />
      </ChartFrame>
      <AlertsNote />
    </div>
  )
}

/** When and how the numbers were calculated. */
function CalculationNote({ calculatedAt }: { calculatedAt: string }) {
  const { say } = useLanguage()
  const { formatDateTime } = useFormatting()
  const moment = formatDateTime(calculatedAt)

  return say(
    `Calcul du ${moment}. Un auteur compte une seule fois par terme, même s'il le répète. ` +
      'Les durées comparées sont réglées dans la fiche de veille.',
    `Calculated on ${moment}. Each author counts once per term, even if they repeat it. ` +
      'The time spans compared are set in the monitoring plan.',
  )
}

/** Where the analyst goes next. */
function AlertsNote() {
  const { say } = useLanguage()

  return (
    <p className="max-w-prose text-ink-secondary">
      {say(
        'Une hausse importante crée une alerte, à confirmer ou à rejeter dans la ',
        'A large rise creates an alert to confirm or reject. ',
      )}
      <PageLink to={PATHS.alerts}>{say('page Alertes', 'View alerts')}</PageLink>.
    </p>
  )
}

function NoTrend() {
  const { say } = useLanguage()

  return (
    <EmptyMessage title={say('Aucun terme en hausse pour le moment.', 'No rising terms yet')}>
      {say(
        "L'analyse a besoin de quelques heures de collecte pour connaître le niveau habituel " +
          'de chaque terme.',
        'The analysis needs a few hours of collected data to learn the usual level of each term.',
      )}
    </EmptyMessage>
  )
}

/** The title, two lines of explanation, then the ten bars. */
function LoadingTrends() {
  return (
    <div>
      <Skeleton className="h-7 w-full max-w-120" />
      <Skeleton className="mt-3 h-10 w-full max-w-prose" />
      <div className="mt-14 space-y-3">
        {Array.from({ length: TERMS_IN_CHART }, (_, position) => (
          <Skeleton key={position} className="h-6 w-full" />
        ))}
      </div>
    </div>
  )
}
