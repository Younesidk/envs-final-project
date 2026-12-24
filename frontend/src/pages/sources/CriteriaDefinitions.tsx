/**
 * What the five criteria mean, and who gives each mark.
 *
 * Course: *critères de l'information* (Chapter 3, §1.2).
 */

import {
  CREDIBILITY_CRITERIA,
  CREDIBILITY_CRITERIA_LABELS,
  type CredibilityCriterion,
} from '../../language/labels'
import { type BilingualText, useLanguage } from '../../language/LanguageProvider'
import { Disclosure } from '../../ui/Disclosure'

const DEFINITIONS: Record<CredibilityCriterion, BilingualText> = {
  reliability: [
    "Peut-on faire confiance à la source ? Note fixée par l'équipe.",
    'Can the source be trusted? Rating set by the team.',
  ],
  reputation: [
    "Est-elle reconnue ? Note fixée par l'équipe.",
    'Is it well known and respected? Rating set by the team.',
  ],
  objectivity: [
    "Le style est-il calme ? Un ton très marqué, des points d'exclamation ou des mots en " +
      'capitales font baisser la note.',
    'Is the style calm? Strong sentiment, exclamation marks or words in capitals lower the ' +
      'rating.',
  ],
  accuracy: [
    "Combien de sources de presse confirment l'information ?",
    'How many press sources confirm the information?',
  ],
  freshness: [
    'La publication était-elle récente au moment de la collecte ?',
    'Was the publication recent when it was collected?',
  ],
}

/** Draw the definitions, closed at first. */
export function CriteriaDefinitions() {
  const { say } = useLanguage()

  return (
    <Disclosure
      summary={say('Que veulent dire les cinq critères ?', 'What do the five criteria mean?')}
    >
      {/* The names stay in the margin, under the arrow of the button. */}
      <dl className="mt-2 grid gap-x-8 pl-6 sm:grid-cols-[auto_minmax(0,34rem)] sm:gap-y-3">
        {CREDIBILITY_CRITERIA.map((criterion) => (
          <div key={criterion} className="mb-3 sm:contents">
            <dt className="font-medium">{say(...CREDIBILITY_CRITERIA_LABELS[criterion])}</dt>
            <dd className="text-ink-secondary">{say(...DEFINITIONS[criterion])}</dd>
          </div>
        ))}
      </dl>
    </Disclosure>
  )
}
