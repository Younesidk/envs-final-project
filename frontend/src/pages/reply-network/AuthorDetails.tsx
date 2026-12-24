/**
 * The numbers of the observed author, above the drawing.
 *
 * They stay at the same place, so they never cover the neighbours of the author. When the
 * reader scrolls down in a tall drawing, they stay at the top of the screen.
 */

import type { GraphNodeView, ReplyGraphView } from '../../api/types'
import { useFormatting } from '../../language/useFormatting'
import { useLanguage } from '../../language/LanguageProvider'
import { joinClasses } from '../../ui/joinClasses'
import { countHiddenReplies, shortenCode } from './replyGraph'

interface AuthorDetailsProps {
  graph: ReplyGraphView
  /** `undefined` when the reader looks at nobody. */
  author: GraphNodeView | undefined
}

/** Draw one or two lines. The height does not change, so the drawing does not move. */
export function AuthorDetails({ graph, author }: AuthorDetailsProps) {
  const { say } = useLanguage()

  return (
    <div
      className={joinClasses(
        'sticky top-14 z-1 flex min-h-24 items-center border-b border-line bg-canvas py-2',
        'sm:min-h-16 lg:top-0 xl:min-h-12',
      )}
    >
      {author ? (
        <ObservedAuthor author={author} hiddenReplyCount={countHiddenReplies(graph, author)} />
      ) : (
        <p className="text-ink-muted">
          {say(
            'Choisissez un point, ou parcourez-les avec les flèches du clavier, pour voir les ' +
              "échanges d'un auteur.",
            'Choose a point, or move between points with the arrow keys, to see the replies ' +
              'to and from an author.',
          )}
        </p>
      )}
    </div>
  )
}

interface ObservedAuthorProps {
  author: GraphNodeView
  hiddenReplyCount: number
}

function ObservedAuthor({ author, hiddenReplyCount }: ObservedAuthorProps) {
  const { say } = useLanguage()
  const { formatNumber } = useFormatting()
  const count = formatNumber(hiddenReplyCount)

  return (
    <p className="flex flex-wrap items-baseline gap-x-5 tabular-nums">
      <span className="font-semibold">
        {say('Auteur ', 'Author ')}
        <span className="font-mono">{shortenCode(author.author_code)}</span>
      </span>
      <span>
        {say('Réponses reçues : ', 'Replies received: ')}
        <span className="font-semibold">{formatNumber(author.replies_received)}</span>
      </span>
      <span>
        {say('Réponses envoyées : ', 'Replies sent: ')}
        <span className="font-semibold">{formatNumber(author.replies_sent)}</span>
      </span>
      {/* Without this, a reader who counts the arrows would think that we made a mistake. */}
      {hiddenReplyCount > 0 && (
        <span className="text-caption text-ink-muted">
          {say(
            `dont ${count} avec des auteurs non dessinés`,
            `including ${count} with authors not displayed`,
          )}
        </span>
      )}
    </p>
  )
}
