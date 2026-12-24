/**
 * Publications: the collected items, with filters and links to the originals.
 *
 * Course: steps 2 and 3, *collecter* and *regrouper les informations*.
 */

import { useWatchSheet } from '../../api/queries'
import type { WatchSheetView } from '../../api/types'
import { useLanguage } from '../../language/LanguageProvider'
import { PageHeader } from '../../layout/PageHeader'
import { PeriodSelector } from '../../layout/PeriodSelector'
import { QueryBoundary } from '../../ui/QueryBoundary'
import { FilterBar } from './FilterBar'
import { PublicationResults } from './PublicationResults'
import { PublicationsSkeleton } from './PublicationsSkeleton'
import { usePublicationSearch } from './usePublicationSearch'

/** Draw the page. */
export function PublicationsPage() {
  const { say } = useLanguage()
  const watchSheet = useWatchSheet()

  return (
    <>
      <PageHeader
        title={say('Publications', 'Publications')}
        introduction={say(
          'Extraits des publications collectées, de la plus récente à la plus ancienne. ' +
            'Le texte complet reste chez son auteur : suivez le lien pour le lire.',
          'Excerpts from collected publications, newest first. The full text stays at the ' +
            'source: follow the link to read it.',
        )}
        controls={<PeriodSelector />}
      />
      {/* The filters of the address are checked with the watch sheet, so it comes first. */}
      <QueryBoundary queries={[watchSheet]} loading={<PublicationsSkeleton />}>
        {([sheet]) => <SearchablePublications watchSheet={sheet} />}
      </QueryBoundary>
    </>
  )
}

function SearchablePublications({ watchSheet }: { watchSheet: WatchSheetView }) {
  const search = usePublicationSearch(watchSheet)

  return (
    <div className="space-y-8">
      <FilterBar
        watchSheet={watchSheet}
        filters={search.filters}
        onChange={search.changeFilters}
      />
      <PublicationResults search={search} />
    </div>
  )
}
