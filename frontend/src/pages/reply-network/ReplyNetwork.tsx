/**
 * The drawing of the reply graph, and the author that the reader looks at.
 *
 * Course: Chapter 3, §4.4, *graphe orienté*. A point is an author (*sommet*), an arrow
 * from A to B means "A replied to B" (*arc*).
 *
 * `networkLayout.ts` chooses the places, `useObservedAuthor.ts` follows the reader.
 */

import { useMemo } from 'react'

import type { GraphArcView, ReplyGraphView } from '../../api/types'
import { useElementWidth } from '../../charts/useElementWidth'
import { useLanguage } from '../../language/LanguageProvider'
import { AuthorDetails } from './AuthorDetails'
import { AuthorName, AuthorPoint } from './AuthorPoint'
import { placeNames } from './namePlacement'
import { NetworkKey } from './NetworkKey'
import { type NetworkLayout, placeAuthors } from './networkLayout'
import { ReplyArc } from './ReplyArc'
import { findNeighbourhood, findNamedAuthors, sortMostAnsweredFirst } from './replyGraph'
import { useObservedAuthor } from './useObservedAuthor'

/** Draw the details of the observed author, the graph, and what each mark means. */
export function ReplyNetwork({ graph }: { graph: ReplyGraphView }) {
  const [areaRef, width] = useElementWidth()
  const layout = useMemo(() => placeAuthors(graph, width), [graph, width])
  // The Tab key enters at the most answered author. The arrows follow the same order.
  const authors = useMemo(() => sortMostAnsweredFirst(graph.nodes), [graph])
  const { observedAuthor, eventsOf } = useObservedAuthor(authors.map((node) => node.author_code))

  return (
    <div ref={areaRef} className="space-y-3">
      <AuthorDetails
        graph={graph}
        author={authors.find((node) => node.author_code === observedAuthor)}
      />
      <NetworkDrawing
        graph={graph}
        layout={layout}
        authorCodes={authors.map((node) => node.author_code)}
        observedAuthor={observedAuthor}
        eventsOf={eventsOf}
      />
      <NetworkKey />
    </div>
  )
}

interface NetworkDrawingProps extends Pick<ReturnType<typeof useObservedAuthor>, 'eventsOf'> {
  graph: ReplyGraphView
  layout: NetworkLayout
  /** The order of the arrow keys. */
  authorCodes: readonly string[]
  observedAuthor: string | null
}

/** The arcs, then the points over them, then the names over everything. */
function NetworkDrawing(props: NetworkDrawingProps) {
  const { graph, layout, authorCodes, observedAuthor, eventsOf } = props
  const { say } = useLanguage()
  const namedAuthors = useMemo(() => findNamedAuthors(graph.nodes), [graph])
  const names = useMemo(() => placeNames(layout, namedAuthors), [layout, namedAuthors])
  // Without an observed author, everything is visible.
  const neighbourhood = observedAuthor === null ? null : findNeighbourhood(graph, observedAuthor)
  const isFaded = (code: string) => neighbourhood !== null && !neighbourhood.has(code)

  return (
    <svg width={layout.width} height={layout.height} className="block">
      <Arcs graph={graph} layout={layout} observedAuthor={observedAuthor} />
      <g role="listbox" aria-label={say('Auteurs du réseau', 'Authors in the network')}>
        {authorCodes.map((code, position) => (
          <AuthorPoint
            key={code}
            author={layout.authorOf.get(code)!}
            isNamed={namedAuthors.has(code)}
            isObserved={code === observedAuthor}
            isFaded={isFaded(code)}
            // One stop for the Tab key: the observed author, or the first one.
            isTabStop={observedAuthor === null ? position === 0 : code === observedAuthor}
            events={eventsOf(code)}
          />
        ))}
      </g>
      {names.map((name) => (
        <AuthorName key={name.code} name={name} isFaded={isFaded(name.code)} />
      ))}
    </svg>
  )
}

type ArcsProps = Pick<NetworkDrawingProps, 'graph' | 'layout' | 'observedAuthor'>

function Arcs({ graph, layout, observedAuthor }: ArcsProps) {
  const drawnArcs = new Set(graph.arcs.map(nameArc))

  return graph.arcs.map((arc) => {
    const source = layout.authorOf.get(arc.source)
    const target = layout.authorOf.get(arc.target)
    if (!source || !target) return null

    const isObserved = arc.source === observedAuthor || arc.target === observedAuthor
    return (
      <ReplyArc
        key={nameArc(arc)}
        source={source}
        target={target}
        isMutual={drawnArcs.has(nameArc({ source: arc.target, target: arc.source }))}
        isObserved={isObserved}
        isFaded={observedAuthor !== null && !isObserved}
      />
    )
  })
}

function nameArc({ source, target }: Pick<GraphArcView, 'source' | 'target'>): string {
  return `${source} ${target}`
}
