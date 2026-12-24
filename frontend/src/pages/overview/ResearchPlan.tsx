/**
 * The question of the veille, who asks it, and within which limits.
 *
 * Course: step 1, *définir les besoins*. It comes from the watch sheet, so it stays on
 * screen when the chosen period is empty.
 *
 * The watch sheet may hold these texts in English too. If not, everybody reads the French.
 */

import { useWatchSheet } from '../../api/queries'
import type { ResearchPlanTexts, WatchSheetView } from '../../api/types'
import { FrenchContentNotice } from '../../language/FrenchContentNotice'
import { preventBadLineBreaks } from '../../language/formatting'
import { type Language, useLanguage } from '../../language/LanguageProvider'
import { QueryBoundary } from '../../ui/QueryBoundary'
import { Skeleton } from '../../ui/Skeleton'

/** Draw the question, then the decision-maker, the budget and the scope. */
export function ResearchPlan() {
  const watchSheet = useWatchSheet()

  return (
    <QueryBoundary queries={[watchSheet]} loading={<ResearchPlanSkeleton />}>
      {([sheet]) => <QuestionAndLimits sheet={sheet} />}
    </QueryBoundary>
  )
}

function QuestionAndLimits({ sheet }: { sheet: WatchSheetView }) {
  const { language, say } = useLanguage()
  const { texts, textLanguage } = chooseTexts(sheet, language)

  return (
    <div className="space-y-6">
      {/* As large as the title of the page, but lighter: the two read as one sentence. */}
      <h2 lang={textLanguage} className="max-w-[60rem] text-title font-normal">
        {preventBadLineBreaks(texts.question)}
      </h2>
      <dl className="grid grid-cols-[auto_minmax(0,1fr)] gap-x-6 gap-y-1">
        <Limit
          name={say('Décideur', 'Decision-maker')}
          value={texts.decision_maker}
          valueLanguage={textLanguage}
        />
        <Limit
          name={say('Budget', 'Budget')}
          value={texts.budget}
          valueLanguage={textLanguage}
        />
        <Limit
          name={say('Périmètre', 'Scope')}
          value={texts.scope}
          valueLanguage={textLanguage}
        />
      </dl>
      {!sheet.english && <FrenchContentNotice content="Monitoring plan" />}
    </div>
  )
}

interface ChosenTexts {
  texts: ResearchPlanTexts
  /** Goes in the `lang` attribute: screen readers choose their voice with it. */
  textLanguage: Language
}

/** Return the English texts to an English reader when they exist, otherwise the French ones. */
function chooseTexts(sheet: WatchSheetView, language: Language): ChosenTexts {
  if (language === 'en' && sheet.english) {
    return { texts: sheet.english, textLanguage: 'en' }
  }
  return { texts: sheet, textLanguage: 'fr' }
}

interface LimitProps {
  name: string
  value: string
  valueLanguage: Language
}

function Limit({ name, value, valueLanguage }: LimitProps) {
  return (
    <div className="col-span-2 grid grid-cols-subgrid items-baseline">
      <dt className="text-caption text-ink-muted">{name}</dt>
      <dd lang={valueLanguage} className="text-ink-secondary">
        {preventBadLineBreaks(value)}
      </dd>
    </div>
  )
}

function ResearchPlanSkeleton() {
  return (
    <div className="space-y-6">
      <Skeleton className="h-45 w-full max-w-[60rem] md:h-20" />
      <Skeleton className="h-20 w-full max-w-prose" />
    </div>
  )
}
