/** The numbers of all the rising terms, for the table behind "Voir les chiffres". */

import type { TermTrendView } from '../../api/types'
import { useFormatting } from '../../language/useFormatting'
import { useLanguage } from '../../language/LanguageProvider'
import type { TableContent } from '../../ui/DataTable'

/** Return the table: one row per term, in the order received. */
export function useTrendTable(trends: readonly TermTrendView[]): TableContent<TermTrendView> {
  const { say } = useLanguage()
  const { formatNumber } = useFormatting()

  return {
    fileName: say('termes-en-hausse', 'rising-terms'),
    rows: trends,
    columns: [
      {
        header: say('Terme', 'Term'),
        type: 'text',
        readValue: (trend) => trend.term,
      },
      {
        header: say('Maintenant', 'Now'),
        type: 'number',
        readValue: (trend) => trend.recent_count,
      },
      {
        header: say("D'habitude", 'Usual'),
        type: 'number',
        // The usual level is an average, so it is not a whole number.
        decimals: 1,
        readValue: (trend) => trend.usual_count,
      },
      {
        header: say('Hausse', 'Rise'),
        type: 'number',
        decimals: 1,
        readValue: (trend) => trend.rising_ratio,
        show: (trend) => `× ${formatNumber(trend.rising_ratio, 1)}`,
      },
    ],
  }
}
