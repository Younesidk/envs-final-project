/**
 * The five key figures of the period, on one line.
 *
 * Course: the measures of *e-réputation*, and *vérifier les sources* for the credibility.
 */

import type { ReactNode } from 'react'

import type { OverviewView } from '../../api/types'
import { shareInPercent } from '../../language/formatting'
import { useFormatting } from '../../language/useFormatting'
import { useLanguage } from '../../language/LanguageProvider'
import { PATHS } from '../../layout/menu'
import { Highlight } from '../../ui/Highlight'
import { joinClasses } from '../../ui/joinClasses'
import { PageLink } from '../../ui/PageLink'

/** Draw the strip. On a phone it becomes a list, with the values on the right. */
export function KeyFigures({ overview }: { overview: OverviewView }) {
  return (
    <dl
      className={joinClasses(
        'grid divide-y border-y md:grid-rows-[auto_auto_auto] md:gap-x-5 md:gap-y-1',
        'md:divide-y-0 md:py-6 xl:gap-x-8',
        // On a tablet, the last column is as wide as its value: "il y a 29 min" stays whole.
        'md:grid-cols-[1.2fr_1fr_1fr_1fr_auto] xl:grid-cols-[1.4fr_1fr_1fr_1fr_1fr]',
      )}
    >
      <CollectedPublications overview={overview} />
      <NegativeTone overview={overview} />
      <AverageCredibility credibility={overview.average_credibility} />
      <AlertsToCheck count={overview.pending_alert_count} />
      <LatestPublication publishedAt={overview.last_item_published_at} />
    </dl>
  )
}

function CollectedPublications({ overview }: { overview: OverviewView }) {
  const { say } = useLanguage()
  const { formatNumber, formatCount } = useFormatting()
  const waiting = formatCount(overview.not_analysed_count, 'publication', 'publications')

  return (
    <Figure
      label={say('Publications collectées', 'Publications collected')}
      value={formatNumber(overview.item_count)}
      isLeading
      note={
        overview.not_analysed_count > 0 &&
        say(`En attente d'analyse : ${waiting}.`, `Awaiting analysis: ${waiting}.`)
      }
    />
  )
}

function NegativeTone({ overview }: { overview: OverviewView }) {
  const { say } = useLanguage()
  const { formatPercent } = useFormatting()
  const analysedCount = overview.item_count - overview.not_analysed_count
  const negativeShare = shareInPercent(overview.negative_count, analysedCount)

  return (
    <Figure
      label={say('Tonalité négative', 'Negative sentiment')}
      // Without any analysis, "0 %" would be a false good news.
      value={
        analysedCount > 0 ? formatPercent(negativeShare) : say('Non analysée', 'Not analysed')
      }
      note={say(
        'Part des publications analysées dont le ton est négatif.',
        'Share of analysed publications with negative sentiment.',
      )}
    />
  )
}

function AverageCredibility({ credibility }: { credibility: number | null }) {
  const { say } = useLanguage()
  const { formatNumber } = useFormatting()

  return (
    <Figure
      label={say('Crédibilité moyenne', 'Average credibility')}
      value={
        credibility === null
          ? say('Non estimée', 'Not estimated')
          : `${formatNumber(credibility)}/100`
      }
      note={
        <>
          <p>{say('Estimation par des règles simples.', 'Estimated using simple rules.')}</p>
          <PageLink to={PATHS.sources}>
            {say('Voir la page Sources', 'View source credibility')}
          </PageLink>
        </>
      }
    />
  )
}

function AlertsToCheck({ count }: { count: number }) {
  const { say } = useLanguage()
  const { formatNumber } = useFormatting()
  const number = formatNumber(count)

  return (
    <Figure
      label={say('Alertes à vérifier', 'Alerts to review')}
      value={count > 0 ? <Highlight>{number}</Highlight> : number}
      note={
        <PageLink to={PATHS.alerts}>{say('Voir la page Alertes', 'View alerts')}</PageLink>
      }
    />
  )
}

function LatestPublication({ publishedAt }: { publishedAt: string | null }) {
  const { say } = useLanguage()
  const { formatElapsedTime, formatDateTime } = useFormatting()

  return (
    <Figure
      label={say('Dernière publication', 'Latest publication')}
      value={publishedAt === null ? say('Aucune', 'None') : formatElapsedTime(publishedAt)}
      note={publishedAt !== null && formatDateTime(publishedAt)}
    />
  )
}

interface FigureProps {
  label: string
  value: ReactNode
  /** How to read the value, or where to go next. */
  note?: ReactNode
  /** The first figure is larger: the four others describe these publications. */
  isLeading?: boolean
}

/**
 * One figure: its label, its value and its note.
 *
 * On a large screen, the three rows are those of the whole strip (`subgrid`). So the
 * values stand on the same line, even when a label takes two lines.
 */
function Figure({ label, value, note, isLeading = false }: FigureProps) {
  return (
    <div
      className={joinClasses(
        'grid grid-cols-[minmax(0,1fr)_auto] items-baseline gap-x-4 py-3',
        'md:row-span-3 md:grid-cols-1 md:grid-rows-subgrid md:py-0',
      )}
    >
      <dt className="md:self-end md:text-caption md:text-ink-secondary">{label}</dt>
      <dd
        className={joinClasses(
          'font-medium whitespace-nowrap tabular-nums',
          isLeading ? 'text-figure' : 'text-section',
        )}
      >
        {value}
      </dd>
      {note && <dd className="col-span-full text-caption text-ink-muted">{note}</dd>}
    </div>
  )
}
