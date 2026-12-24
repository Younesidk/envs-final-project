/**
 * What the app does to respect the law and the people who write.
 *
 * Course: Chapter 1, §7 (law and ethics of the *veille*).
 */

import { type BilingualText, useLanguage } from '../../language/LanguageProvider'
import { Section } from '../../layout/Section'
import { CourseText } from './CourseText'

const COMMITMENTS: readonly BilingualText[] = [
  [
    "Uniquement des données publiques : c'est de l'information blanche, pas de l'espionnage.",
    'Public data only: this is open information (*information blanche*), not spying.',
  ],
  [
    'Aucun profil de personne : chaque auteur est remplacé par un code (loi algérienne ' +
      '18-07 sur les données personnelles).',
    'No personal profiles: each author is replaced by a code (Algerian Law 18-07 on ' +
      'personal data).',
  ],
  [
    "Des extraits courts, toujours avec un lien vers l'original.",
    'Short excerpts, always with a link to the original.',
  ],
  [
    'Une publication supprimée par son auteur est aussi supprimée ici, si ' +
      "l'application fonctionne à ce moment-là. Sinon, elle disparaît à son expiration.",
    'A publication deleted by its author is also deleted here, if the app is running at ' +
      'the time. Otherwise, it disappears when it expires.',
  ],
]

/** Draw the list of commitments. */
export function EthicsSection() {
  const { say } = useLanguage()

  return (
    <Section title={say('Une veille légale et respectueuse', 'Legal and respectful monitoring')}>
      <ul className="max-w-prose list-disc space-y-3 pl-5 marker:text-ink-muted">
        {COMMITMENTS.map((commitment) => (
          <li key={commitment[0]}>
            <CourseText>{say(...commitment)}</CourseText>
          </li>
        ))}
      </ul>
    </Section>
  )
}
