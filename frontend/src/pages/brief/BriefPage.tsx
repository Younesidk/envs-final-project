/**
 * Summary brief: one page for the decision-maker.
 *
 * The brief is a sheet of paper. What acts on it (create, choose, download) stands beside
 * it on a wide screen, above it on a smaller one, and disappears when the page is printed.
 *
 * Course: step 5, *diffuser l'information*, on screen and on paper.
 */

import { useBriefs } from '../../api/queries'
import type { BriefView } from '../../api/types'
import { useLanguage } from '../../language/LanguageProvider'
import { PageHeader } from '../../layout/PageHeader'
import { PeriodSelector } from '../../layout/PeriodSelector'
import { EmptyMessage } from '../../ui/EmptyMessage'
import { joinClasses } from '../../ui/joinClasses'
import { QueryBoundary } from '../../ui/QueryBoundary'
import { BriefCreation } from './BriefCreation'
import { BriefSheet } from './BriefSheet'
import { BRIEF_COLUMNS, BriefSkeleton } from './BriefSkeleton'
import { PdfDownload } from './PdfDownload'
import { SavedBriefs } from './SavedBriefs'
import { useChosenBrief } from './useChosenBrief'

/** Draw the page. */
export function BriefPage() {
  const briefs = useBriefs()

  return (
    <>
      <div className="print:hidden">
        <BriefPageHeader />
      </div>
      <QueryBoundary queries={[briefs]} loading={<BriefSkeleton />}>
        {([savedBriefs]) =>
          savedBriefs.length === 0 ? <NoBrief /> : <BriefDesk briefs={savedBriefs} />
        }
      </QueryBoundary>
    </>
  )
}

function BriefPageHeader() {
  const { say } = useLanguage()
  return (
    <PageHeader
      title={say('Note de synthèse', 'Summary brief')}
      introduction={say(
        'Une page qui résume la période pour le décideur : la forme électronique se lit ' +
          'ici, la forme papier se télécharge en PDF.',
        'A one-page summary of the period for the decision-maker: read the electronic ' +
          'version here, or download the paper version as a PDF.',
      )}
      controls={<PeriodSelector />}
    />
  )
}

function NoBrief() {
  const { say } = useLanguage()
  return (
    <div className="max-w-prose space-y-8">
      <BriefCreation />
      <EmptyMessage title={say('Aucune note pour le moment.', 'No briefs yet')}>
        {say(
          'Créez la première avec le bouton ci-dessus.',
          'Use the button above to create the first one.',
        )}
      </EmptyMessage>
    </div>
  )
}

/** The chosen brief, and everything that acts on it. `briefs` is never empty. */
function BriefDesk({ briefs }: { briefs: readonly BriefView[] }) {
  const { say } = useLanguage()
  const { chosenBrief, isUnknownBrief } = useChosenBrief(briefs)

  return (
    <div className={joinClasses(BRIEF_COLUMNS, 'print:block')}>
      {/* Written first, so that a phone and a keyboard meet the actions before the text. */}
      <div
        className={joinClasses(
          'grid gap-x-12 gap-y-8 md:grid-cols-2 md:grid-rows-[auto_1fr] print:hidden',
          'xl:sticky xl:top-10 xl:col-start-2 xl:grid-cols-1 xl:grid-rows-none',
        )}
      >
        <BriefCreation />
        <SavedBriefs
          briefs={briefs}
          chosenBrief={chosenBrief}
          className="md:max-xl:col-start-2 md:max-xl:row-span-2 md:max-xl:row-start-1"
        />
        {/* With `key`, the error of one brief does not stay under the next one. */}
        <PdfDownload key={chosenBrief.id} briefId={chosenBrief.id} />
      </div>
      <div className="space-y-4 xl:col-start-1 xl:row-start-1">
        {isUnknownBrief && (
          <p role="status" className="print:hidden">
            {say(
              "La note demandée n'existe pas. Voici la plus récente.",
              "The requested brief doesn't exist. Here is the latest one.",
            )}
          </p>
        )}
        <BriefSheet brief={chosenBrief} />
      </div>
    </div>
  )
}
