/**
 * One row per source: its overall credibility, then the five marks that explain it.
 *
 * Course: *critères de l'information* (Chapter 3, §1.2), step 4.
 */

import type { SourceCredibilityView } from '../../api/types'
import {
  CREDIBILITY_CRITERIA,
  CREDIBILITY_CRITERIA_LABELS,
  SOURCE_TYPE_LABELS,
} from '../../language/labels'
import { useFormatting } from '../../language/useFormatting'
import { useLanguage } from '../../language/LanguageProvider'
import { joinClasses } from '../../ui/joinClasses'
import { tintOfMark } from './markTint'

/**
 * Draw the sources in the order received.
 *
 * The mark is written in each cell, so the tint is only a help for the eye. On a narrow
 * screen the table scrolls inside itself, and the name of the source stays in place.
 */
export function CredibilityMatrix({ sources }: { sources: readonly SourceCredibilityView[] }) {
  const { say } = useLanguage()
  const caption = say(
    'Crédibilité globale et notes de chaque source',
    'Overall credibility and ratings for each source',
  )

  return (
    // The negative margin puts the text on the edge of the page: the space between the cells
    // also exists around the table.
    <div role="region" aria-label={caption} tabIndex={0} className="-mx-1 overflow-x-auto">
      <table className="w-full min-w-156 border-separate border-spacing-1">
        <caption className="sr-only">{caption}</caption>
        <MatrixHeader />
        <tbody>
          {sources.map((source) => (
            <SourceRow key={source.source_name} source={source} />
          ))}
        </tbody>
      </table>
    </div>
  )
}

/** Two lines: what is measured and on which scale, then the five criteria. */
function MatrixHeader() {
  const { say } = useLanguage()

  return (
    <thead className="text-left text-caption text-ink-secondary">
      <tr className="align-bottom">
        <th scope="col" rowSpan={2} className={joinClasses(STICKY_CLASSES, 'font-normal')}>
          <span className="block pb-1">{say('Source', 'Source')}</span>
        </th>
        <th
          scope="col"
          rowSpan={2}
          className="pr-3 pb-1 font-normal text-balance sm:min-w-40 sm:pr-8"
        >
          {say(
            'Crédibilité globale estimée, de 0 à 100',
            'Estimated overall credibility, 0 to 100',
          )}
        </th>
        <th scope="colgroup" colSpan={CREDIBILITY_CRITERIA.length} className="font-normal">
          {say('Note de chaque critère, de 1 à 5', 'Rating for each criterion, 1 to 5')}
        </th>
      </tr>
      <tr>
        {CREDIBILITY_CRITERIA.map((criterion) => (
          <th
            key={criterion}
            scope="col"
            className="w-20 pb-1 text-center font-medium text-ink"
          >
            {say(...CREDIBILITY_CRITERIA_LABELS[criterion])}
          </th>
        ))}
      </tr>
    </thead>
  )
}

// While the marks scroll under it, the name needs the background of the page.
const STICKY_CLASSES = 'sticky left-0 z-1 bg-canvas pr-3 sm:pr-4'

function SourceRow({ source }: { source: SourceCredibilityView }) {
  const { say } = useLanguage()
  const { formatCount } = useFormatting()

  return (
    <tr>
      <th scope="row" className={joinClasses(STICKY_CLASSES, 'py-1 text-left font-medium')}>
        <span className="block">{source.source_name}</span>
        <span className="block text-caption font-normal text-ink-muted">
          {say(...SOURCE_TYPE_LABELS[source.source_type])}
          {', '}
          <span className="whitespace-nowrap">
            {formatCount(source.item_count, 'publication', 'publications')}
          </span>
        </span>
      </th>
      <CredibilityCell credibility={source.credibility} />
      {CREDIBILITY_CRITERIA.map((criterion) => (
        <MarkCell key={criterion} mark={source[criterion]} />
      ))}
    </tr>
  )
}

/** The result of the row, as a number and as a bar from 0 to 100. */
function CredibilityCell({ credibility }: { credibility: number }) {
  const { formatNumber } = useFormatting()

  return (
    <td className="pr-3 sm:pr-8">
      <span className="flex items-center gap-2 sm:gap-3">
        <span className="w-8 text-right text-section">{formatNumber(credibility)}</span>
        <span aria-hidden className="h-3 min-w-10 flex-1 bg-raised">
          <span className="block h-full bg-ink" style={{ width: `${credibility}%` }} />
        </span>
      </span>
    </td>
  )
}

function MarkCell({ mark }: { mark: number }) {
  const { formatNumber } = useFormatting()

  return (
    <td className="h-13 text-center" style={{ backgroundColor: tintOfMark(mark) }}>
      {formatNumber(mark, 1)}
    </td>
  )
}
