/**
 * One publication: its text, where it comes from and a link to the original.
 *
 * Used by the list of publications, and by the alerts to show their evidence. A *veille*
 * must always cite its sources, so the link is part of every row.
 */

import type { ItemView } from '../api/types'
import { NON_BREAKING_SPACE } from '../language/formatting'
import { SOURCE_TYPE_LABELS, TONE_LABELS, labelOfWatchType } from '../language/labels'
import { useFormatting } from '../language/useFormatting'
import { type Say, useLanguage } from '../language/LanguageProvider'
import { ExternalLink, isSafeLink } from './ExternalLink'
import { HighlightedText } from './HighlightedText'

interface PublicationRowProps {
  item: ItemView
  /** The searched word, highlighted in the title and in the text. */
  search?: string | null
}

/**
 * Draw the row. Put several of them in a list with `divide-y`.
 *
 * Like a press cutting: the origin in the margin, the text beside it. `@container` looks
 * at the width of the list and not of the screen, because the evidence of an alert has
 * less room than the page of publications.
 */
export function PublicationRow({ item, search }: PublicationRowProps) {
  const { say } = useLanguage()

  return (
    <article className="@container py-5">
      <div className="grid gap-x-8 gap-y-2 @2xl:grid-cols-[11rem_minmax(0,1fr)]">
        <Origin item={item} />
        <div className="max-w-[36rem] min-w-0 space-y-2">
          {/* The language of the post: screen readers then use the right voice. */}
          <div lang={item.language ?? undefined} dir="auto" className="wrap-anywhere">
            {item.title && (
              <h3 className="font-semibold">
                <HighlightedText text={item.title} search={search} />
              </h3>
            )}
            <p className="whitespace-pre-line">
              <HighlightedText text={item.excerpt} search={search} />
            </p>
          </div>
          <p className="text-caption text-ink-muted">{describeAnalysis(item, say)}</p>
        </div>
      </div>
    </article>
  )
}

/** Where the text comes from. In one line when the row is narrow. */
function Origin({ item }: { item: ItemView }) {
  const { say } = useLanguage()
  const { formatDateTime } = useFormatting()

  return (
    <div className="flex flex-wrap gap-x-3 text-caption text-ink-muted @2xl:block">
      <p className="font-medium text-ink">{item.source_name}</p>
      <p>{say(...SOURCE_TYPE_LABELS[item.source_type])}</p>
      <p>
        <time dateTime={item.published_at}>{formatDateTime(item.published_at)}</time>
      </p>
      {isSafeLink(item.url) && (
        <p className="@2xl:mt-1">
          <ExternalLink href={item.url}>{say("Voir l'original", 'View original')}</ExternalLink>
        </p>
      )}
    </div>
  )
}

/** Return one line such as "ChatGPT, Claude · Veille sociétale · Tonalité : neutre". */
function describeAnalysis(item: ItemView, say: Say): string {
  const watchType = labelOfWatchType(item.watch_type, say)
  const facts = [
    say(`Veille ${watchType.toLowerCase()}`, `${watchType} monitoring`),
    describeTone(item, say),
    describeCredibility(item, say),
    // A line ends between two facts, never inside "Crédibilité estimée : 45/100".
  ].map((fact) => fact.replaceAll(' ', NON_BREAKING_SPACE))
  return [item.brands.join(', '), ...facts].filter((part) => part !== '').join(' · ')
}

function describeTone(item: ItemView, say: Say): string {
  if (item.tone === null) {
    return say('Tonalité : pas encore analysée', 'Sentiment: not analysed yet')
  }
  const tone = say(...TONE_LABELS[item.tone]).toLowerCase()
  return say(`Tonalité : ${tone}`, `Sentiment: ${tone}`)
}

function describeCredibility(item: ItemView, say: Say): string {
  if (item.credibility === null) {
    return say('Crédibilité : pas encore estimée', 'Credibility: not estimated yet')
  }
  const mark = `${item.credibility}/100`
  return say(`Crédibilité estimée : ${mark}`, `Estimated credibility: ${mark}`)
}
