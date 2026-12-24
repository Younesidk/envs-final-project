/**
 * Reply network: who replies to whom, as a directed graph.
 *
 * Course: Chapter 3, §4.4, *graphe orienté* G = (V, E), with its *ordre* n = |V| and its
 * *taille* m = |E|.
 */

import { useReplyGraph } from '../../api/queries'
import type { ReplyGraphView } from '../../api/types'
import { ChartFrame } from '../../charts/ChartFrame'
import { useFormatting } from '../../language/useFormatting'
import { useLanguage } from '../../language/LanguageProvider'
import { PageHeader } from '../../layout/PageHeader'
import { PeriodSelector } from '../../layout/PeriodSelector'
import { usePeriod } from '../../settings/PeriodProvider'
import { EmptyMessage } from '../../ui/EmptyMessage'
import { QueryBoundary } from '../../ui/QueryBoundary'
import { Skeleton } from '../../ui/Skeleton'
import { Slider } from '../../ui/Slider'
import { GraphMeasures } from './GraphMeasures'
import { ReplyNetwork } from './ReplyNetwork'
import { useAuthorTable } from './useAuthorTable'
import {
  AUTHORS_PER_STEP,
  FEWEST_AUTHORS,
  MOST_AUTHORS,
  useMaximumAuthors,
} from './useMaximumAuthors'

/** Draw the page. */
export function ReplyNetworkPage() {
  const { say } = useLanguage()
  const { period } = usePeriod()
  const { shownCount, requestedCount, changeCount } = useMaximumAuthors()
  const replyGraph = useReplyGraph(period.hours, requestedCount)

  return (
    <>
      <PageHeader
        title={say('Réseau des réponses', 'Reply network')}
        introduction={<DirectedGraphExplanation />}
        controls={
          <>
            <PeriodSelector />
            <Slider
              label={say(
                "Nombre maximal d'auteurs dessinés",
                'Maximum number of authors displayed',
              )}
              value={shownCount}
              onChange={changeCount}
              minimum={FEWEST_AUTHORS}
              maximum={MOST_AUTHORS}
              step={AUTHORS_PER_STEP}
              className="w-full sm:w-72"
            />
          </>
        }
      />
      <QueryBoundary queries={[replyGraph]} loading={<LoadingNetwork />}>
        {([graph]) => (graph.arcs.length === 0 ? <NoReply /> : <Replies graph={graph} />)}
      </QueryBoundary>
    </>
  )
}

function DirectedGraphExplanation() {
  const { say } = useLanguage()

  return (
    <p>
      {say('Un ', 'A ')}
      <strong className="font-semibold text-ink">{say('graphe orienté', 'directed graph')}</strong>
      {say(
        ' G = (V, E) relie des sommets par des flèches, appelées arcs. Ici, chaque sommet est ' +
          'un auteur, et un arc de A vers B signifie « A a répondu à B ». Le sens compte : ' +
          "répondre à quelqu'un n'implique pas de recevoir sa réponse.",
        ' G = (V, E) links vertices with arrows, called arcs. Here, each vertex is an author, ' +
          'and an arc from A to B means "A replied to B". Direction matters: replying to ' +
          "someone doesn't mean getting a reply back.",
      )}
    </p>
  )
}

function Replies({ graph }: { graph: ReplyGraphView }) {
  const { say } = useLanguage()

  return (
    <div className="space-y-10">
      <GraphMeasures graph={graph} />
      <ChartFrame
        title={say('Réponses entre auteurs', 'Replies between authors')}
        explanation={<ReadingHelp graph={graph} />}
        table={useAuthorTable(graph.nodes)}
      >
        <ReplyNetwork graph={graph} />
      </ChartFrame>
      <p className="max-w-prose text-ink-secondary">
        {say(
          "Les auteurs sont désignés par un code, jamais par leur nom : l'objectif est " +
            "d'observer la conversation, pas de surveiller des personnes.",
          'Authors are identified by a code, never by name: the aim is to observe the ' +
            'conversation, not to monitor individuals.',
        )}
      </p>
    </div>
  )
}

/** How many authors are drawn, and what a point means. */
function ReadingHelp({ graph }: { graph: ReplyGraphView }) {
  const { say } = useLanguage()
  const { formatNumber } = useFormatting()
  const drawnCount = formatNumber(graph.nodes.length)
  const authorCount = formatNumber(graph.order_n)
  const isPartial = graph.nodes.length < graph.order_n

  return (
    <>
      {say(
        `${drawnCount} auteurs dessinés sur ${authorCount}`,
        `${drawnCount} of ${authorCount} authors displayed`,
      )}
      {isPartial &&
        say(', ceux des plus grandes conversations', ', from the largest conversations')}
      {say(
        ". Plus un point est gros, plus l'auteur reçoit de réponses. Les cinq auteurs les plus " +
          'sollicités portent le début de leur code.',
        '. The larger the point, the more replies the author received. The five authors with ' +
          'the most replies are labelled with the start of their code.',
      )}
    </>
  )
}

function NoReply() {
  const { say } = useLanguage()

  return (
    <EmptyMessage title={say('Aucune donnée pour cette période.', 'No data in this period')}>
      {say(
        "Aucune réponse entre auteurs n'a été collectée. Choisissez une période plus longue en " +
          'haut de la page.',
        'No replies between authors were collected. Choose a longer period at the top of the ' +
          'page.',
      )}
    </EmptyMessage>
  )
}

/** The three measures, the title, then the drawing. */
function LoadingNetwork() {
  return (
    <div className="space-y-10">
      <Skeleton className="h-24 w-full" />
      <div>
        <Skeleton className="h-7 w-60" />
        <Skeleton className="mt-3 h-10 w-full max-w-prose" />
        <Skeleton className="mt-6 h-140 w-full" />
      </div>
    </div>
  )
}
