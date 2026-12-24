/** The list of the saved briefs, newest first: a click shows one of them. */

import { useState } from 'react'
import { Link } from 'react-router'

import type { BriefView } from '../../api/types'
import { useBackendText } from '../../language/backendText/useBackendText'
import { readApiTime } from '../../language/formatting'
import { useLanguage } from '../../language/LanguageProvider'
import { useFormatting } from '../../language/useFormatting'
import { PERIODS } from '../../settings/PeriodProvider'
import { Button } from '../../ui/Button'
import { joinClasses } from '../../ui/joinClasses'
import { addressOfBrief } from './useChosenBrief'

// On a phone the list is above the sheet: a longer one would push the brief out of sight.
const BRIEFS_SHOWN_AT_FIRST = 3
const MILLISECONDS_PER_HOUR = 3_600_000

interface SavedBriefsProps {
  briefs: readonly BriefView[]
  chosenBrief: BriefView
  className?: string
}

/** Draw the list. The older briefs appear with a button. */
export function SavedBriefs({ briefs, chosenBrief, className }: SavedBriefsProps) {
  const { say } = useLanguage()
  const [isShowingAll, setIsShowingAll] = useState(false)

  // The chosen brief is always in the list, even when a link leads to an old one.
  const isChosenBriefOld = briefs.indexOf(chosenBrief) >= BRIEFS_SHOWN_AT_FIRST
  const isShortened =
    briefs.length > BRIEFS_SHOWN_AT_FIRST && !isShowingAll && !isChosenBriefOld
  const visibleBriefs = isShortened ? briefs.slice(0, BRIEFS_SHOWN_AT_FIRST) : briefs

  return (
    <nav aria-labelledby="saved-briefs-title" className={className}>
      <h2 id="saved-briefs-title" className="mb-3 text-section">
        {say('Notes enregistrées', 'Saved briefs')}
      </h2>
      <ul className="space-y-1">
        {visibleBriefs.map((brief) => (
          <li key={brief.id}>
            <SavedBrief brief={brief} isChosen={brief === chosenBrief} />
          </li>
        ))}
      </ul>
      {isShortened && (
        <Button variant="quiet" className="mt-2" onClick={() => setIsShowingAll(true)}>
          {say('Afficher les notes plus anciennes', 'Show older briefs')}
        </Button>
      )}
    </nav>
  )
}

function SavedBrief({ brief, isChosen }: { brief: BriefView; isChosen: boolean }) {
  const { say } = useLanguage()
  const { formatDateTime } = useFormatting()
  const nameDuration = useDurationName()
  const readBackendText = useBackendText()
  const title = readBackendText(brief.title)
  const createdAt = formatDateTime(brief.created_at)
  const duration = nameDuration(brief)

  return (
    <Link
      to={addressOfBrief(brief.id)}
      aria-current={isChosen ? 'true' : undefined}
      className={joinClasses(
        'block rounded-control px-3 py-2 transition-colors hover:bg-raised',
        isChosen && 'bg-raised',
      )}
    >
      <span lang={title.language} className={joinClasses('block', isChosen && 'font-medium')}>
        {title.text}
      </span>
      <span className="block text-caption text-ink-secondary">
        {say(`enregistrée le ${createdAt}`, `saved on ${createdAt}`)}
      </span>
      {/* Two briefs of the same day have the same title: the period tells them apart. */}
      <span className="block text-caption text-ink-secondary">
        {say(`Période couverte : ${duration}`, `Period covered: ${duration}`)}
      </span>
    </Link>
  )
}

/** Return the function that names the length of a brief as the choice of period does. */
function useDurationName() {
  const { say } = useLanguage()
  const { formatCount } = useFormatting()

  return function nameDuration(brief: BriefView): string {
    const start = readApiTime(brief.period_start).getTime()
    const end = readApiTime(brief.period_end).getTime()
    const hours = Math.round((end - start) / MILLISECONDS_PER_HOUR)

    const period = PERIODS.find((candidate) => candidate.hours === hours)
    if (period) return say(...period.label).toLowerCase()
    return formatCount(hours, say('heure', 'hour'), say('heures', 'hours'))
  }
}
