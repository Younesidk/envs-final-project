/**
 * What the decisions of the analyst teach to the watch sheet.
 *
 * Course: the *processus de veille* is a cycle. After step 6, it goes back to step 1.
 */

import type { RefinementView } from '../../api/types'
import { Section } from '../../layout/Section'
import { useBackendText } from '../../language/backendText/useBackendText'
import { type BilingualText, useLanguage } from '../../language/LanguageProvider'
import { EmptyMessage } from '../../ui/EmptyMessage'

const REFINEMENT_ACTIONS: Record<RefinementView['action'], BilingualText> = {
  add_keyword: ['Mot-clé à ajouter', 'Keyword to add'],
  ignore_term: ['Terme ignoré', 'Ignored term'],
}

/** Draw the suggestions, or say how to get some. */
export function RefinementSection({ refinements }: { refinements: RefinementView[] }) {
  const { say } = useLanguage()

  return (
    <Section
      title={say(
        "Retour à l'étape 1 : affiner la fiche de veille",
        'Back to step 1: refine the monitoring plan',
      )}
      explanation={say(
        "Les décisions de l'analyste améliorent la veille suivante. C'est ce qui fait du " +
          'processus un cycle.',
        "The analyst's decisions improve the next round of monitoring. That's what makes the " +
          'process a cycle.',
      )}
    >
      {refinements.length === 0 ? (
        <EmptyMessage title={say('Aucune suggestion pour le moment.', 'No suggestions yet')}>
          {say(
            "Confirmez ou rejetez d'abord des alertes.",
            'Confirm or reject some alerts first.',
          )}
        </EmptyMessage>
      ) : (
        <ul className="divide-y divide-line border-y border-line">
          {refinements.map((refinement) => (
            <RefinementLine
              key={`${refinement.action} ${refinement.term}`}
              refinement={refinement}
            />
          ))}
        </ul>
      )}
    </Section>
  )
}

/** One line: what to do, with which term, and why. */
function RefinementLine({ refinement }: { refinement: RefinementView }) {
  const { say } = useLanguage()
  const readBackendText = useBackendText()
  const { action, term } = refinement
  const reason = readBackendText(refinement.reason)

  return (
    <li className="grid gap-x-8 gap-y-1 py-3 md:grid-cols-[9rem_12rem_minmax(0,1fr)]">
      <p className="text-ink-secondary">{say(...REFINEMENT_ACTIONS[action])}</p>
      <p className="font-semibold wrap-anywhere">{say(`« ${term} »`, `"${term}"`)}</p>
      <p lang={reason.language} className="max-w-prose">
        {reason.text}
      </p>
    </li>
  )
}
