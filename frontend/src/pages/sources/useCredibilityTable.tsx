/** All the marks of each source, for the table behind "Voir les chiffres". */

import type { SourceCredibilityView } from '../../api/types'
import {
  CREDIBILITY_CRITERIA,
  CREDIBILITY_CRITERIA_LABELS,
  SOURCE_TYPE_LABELS,
} from '../../language/labels'
import { useLanguage } from '../../language/LanguageProvider'
import type { TableColumn, TableContent } from '../../ui/DataTable'

/** Return the table: one row per source, in the order received. */
export function useCredibilityTable(
  sources: readonly SourceCredibilityView[],
): TableContent<SourceCredibilityView> {
  const { say } = useLanguage()

  const markColumns = CREDIBILITY_CRITERIA.map(
    (criterion): TableColumn<SourceCredibilityView> => ({
      header: say(...CREDIBILITY_CRITERIA_LABELS[criterion]),
      type: 'number',
      decimals: 1,
      readValue: (source) => source[criterion],
    }),
  )
  return {
    fileName: say('credibilite-des-sources', 'source-credibility'),
    rows: sources,
    columns: [
      {
        header: say('Source', 'Source'),
        type: 'text',
        readValue: (source) => source.source_name,
      },
      {
        header: say('Type', 'Type'),
        type: 'text',
        readValue: (source) => say(...SOURCE_TYPE_LABELS[source.source_type]),
      },
      {
        header: say('Publications', 'Publications'),
        type: 'number',
        readValue: (source) => source.item_count,
      },
      {
        header: say('Crédibilité', 'Credibility'),
        type: 'number',
        readValue: (source) => source.credibility,
      },
      ...markColumns,
    ],
  }
}
