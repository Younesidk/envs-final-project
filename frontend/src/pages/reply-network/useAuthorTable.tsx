/** The numbers of the drawn authors, for the table behind "Voir les chiffres". */

import type { GraphNodeView } from '../../api/types'
import { useLanguage } from '../../language/LanguageProvider'
import type { TableContent } from '../../ui/DataTable'
import { shortenCode, sortMostAnsweredFirst } from './replyGraph'

/** Return the table: one row per author, the most answered first. */
export function useAuthorTable(nodes: readonly GraphNodeView[]): TableContent<GraphNodeView> {
  const { say } = useLanguage()

  return {
    fileName: say('reponses-entre-auteurs', 'replies-between-authors'),
    rows: sortMostAnsweredFirst(nodes),
    columns: [
      {
        header: say('Auteur', 'Author'),
        type: 'text',
        readValue: (node) => shortenCode(node.author_code),
        show: (node) => <span className="font-mono">{shortenCode(node.author_code)}</span>,
      },
      {
        header: say('Réponses reçues', 'Replies received'),
        type: 'number',
        readValue: (node) => node.replies_received,
      },
      {
        header: say('Réponses envoyées', 'Replies sent'),
        type: 'number',
        readValue: (node) => node.replies_sent,
      },
    ],
  }
}
