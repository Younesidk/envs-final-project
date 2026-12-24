/**
 * Three numbers that describe the graph.
 *
 * Course: Chapter 3, §4.4. The *ordre* n = |V| counts the vertices, the *taille* m = |E|
 * counts the arcs. The third one is the largest *degré* entrant, counted in replies.
 */

import type { ReactNode } from 'react'

import type { ReplyGraphView } from '../../api/types'
import { useFormatting } from '../../language/useFormatting'
import { useLanguage } from '../../language/LanguageProvider'
import { Highlight } from '../../ui/Highlight'
import { joinClasses } from '../../ui/joinClasses'
import { shortenCode, sortMostAnsweredFirst } from './replyGraph'

/** Draw the strip. The graph has at least one arc, so somebody received a reply. */
export function GraphMeasures({ graph }: { graph: ReplyGraphView }) {
  const { say } = useLanguage()
  const [mostAnswered] = sortMostAnsweredFirst(graph.nodes)

  return (
    // The name of the third measure is longer than the others.
    <dl
      className={joinClasses(
        'grid divide-y divide-line border-y',
        'sm:grid-cols-[1fr_1fr_1.6fr] sm:divide-x sm:divide-y-0',
      )}
    >
      <Measure value={graph.order_n} note={say('auteurs', 'authors')}>
        {say('Ordre : n = |V|', 'Order: n = |V|')}
      </Measure>
      <Measure value={graph.size_m} note={say('arcs', 'arcs')}>
        {say('Taille : m = |E|', 'Size: m = |E|')}
      </Measure>
      <Measure
        value={mostAnswered.replies_received}
        note={say(
          "l'auteur le plus sollicité du dessin",
          'the highest among displayed authors',
        )}
      >
        {say("Réponses reçues par l'auteur ", 'Replies received by author ')}
        <span className="font-mono">
          <Highlight>{shortenCode(mostAnswered.author_code)}</Highlight>
        </span>
      </Measure>
    </dl>
  )
}

interface MeasureProps {
  value: number
  /** What is counted, beside the number. */
  note: string
  /** The name of the measure. */
  children: ReactNode
}

function Measure({ value, note, children }: MeasureProps) {
  const { formatNumber } = useFormatting()

  return (
    // On a phone the number goes to the right of its name, to leave room for the drawing.
    <div
      className={joinClasses(
        'flex items-center justify-between gap-4 py-2',
        'sm:block sm:px-6 sm:py-4 sm:first:pl-0',
      )}
    >
      <dt className="text-caption text-ink-secondary">{children}</dt>
      <dd
        className={joinClasses(
          'flex max-w-36 shrink-0 flex-col items-end text-right',
          'sm:mt-1 sm:max-w-none sm:flex-row sm:flex-wrap sm:items-baseline sm:gap-x-2',
          'sm:text-left',
        )}
      >
        <span className="text-figure tabular-nums">{formatNumber(value)}</span>
        <span className="text-caption text-ink-muted">{note}</span>
      </dd>
    </div>
  )
}
