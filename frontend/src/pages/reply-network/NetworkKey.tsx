/** What each mark of the network means. */

import type { ReactNode } from 'react'

import { useLanguage } from '../../language/LanguageProvider'

/** Draw the key, under the drawing. */
export function NetworkKey() {
  const { say } = useLanguage()

  return (
    <ul
      aria-label={say('Légende', 'Legend')}
      className="flex flex-wrap gap-x-6 gap-y-1 text-caption text-ink-secondary"
    >
      <KeyEntry mark={<circle cx={12} cy={8} r={6} className="fill-highlight stroke-ink" />}>
        {say('Les cinq auteurs les plus sollicités', 'The five authors with the most replies')}
      </KeyEntry>
      <KeyEntry mark={<circle cx={12} cy={8} r={5} className="fill-ink" />}>
        {say('A reçu au moins une réponse', 'Received at least one reply')}
      </KeyEntry>
      <KeyEntry mark={<circle cx={12} cy={8} r={4} className="fill-canvas stroke-ink-muted" />}>
        {say("N'a reçu aucune réponse", 'Received no replies')}
      </KeyEntry>
      <KeyEntry mark={<ArrowMark />}>
        {say("Réponse, de A vers B : A a répondu à B", 'Reply from A to B: A replied to B')}
      </KeyEntry>
    </ul>
  )
}

function KeyEntry({ mark, children }: { mark: ReactNode; children: ReactNode }) {
  return (
    <li className="flex items-center gap-2">
      <svg aria-hidden width={24} height={16} strokeWidth={1.5} className="shrink-0">
        {mark}
      </svg>
      {children}
    </li>
  )
}

function ArrowMark() {
  return (
    <>
      <path d="M1 8H16" className="stroke-line-strong" />
      <path d="M23 8 15 4.5V11.5Z" className="fill-ink-muted" />
    </>
  )
}
