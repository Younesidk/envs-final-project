/** The publications sorted by *type de veille* (Chapter 1 of the course). */

import type { WatchTypeCountView } from '../../api/types'
import { ChartFrame } from '../../charts/ChartFrame'
import { HorizontalBars } from '../../charts/HorizontalBars'
import { labelOfWatchType } from '../../language/labels'
import { useFormatting } from '../../language/useFormatting'
import { useLanguage } from '../../language/LanguageProvider'

/** Draw one bar per type, in the order of the API: the most frequent first. */
export function WatchTypesChart({ watchTypes }: { watchTypes: readonly WatchTypeCountView[] }) {
  const { say } = useLanguage()
  const { formatNumber } = useFormatting()

  return (
    <ChartFrame
      title={say(
        'Nombre de publications par type de veille',
        'Publications by monitoring type',
      )}
      explanation={say(
        "Classement automatique d'après les mots de la fiche de veille. Sans aucun mot " +
          'reconnu, une publication va dans le type par défaut de la fiche.',
        'Sorted automatically using keywords from the monitoring plan. Publications with no ' +
          "matching keyword go to the plan's default type.",
      )}
      table={{
        fileName: say('types-de-veille', 'monitoring-types'),
        rows: watchTypes,
        columns: [
          {
            header: say('Type de veille', 'Monitoring type'),
            type: 'text',
            readValue: (row) => labelOfWatchType(row.watch_type, say),
          },
          { header: 'Publications', type: 'number', readValue: (row) => row.item_count },
        ],
      }}
    >
      <HorizontalBars
        rows={watchTypes.map((row) => ({
          name: labelOfWatchType(row.watch_type, say),
          value: row.item_count,
          label: formatNumber(row.item_count),
        }))}
      />
    </ChartFrame>
  )
}
