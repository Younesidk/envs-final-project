/** The tone of each brand over the whole chosen history. Course: *e-réputation*. */

import type { DailyIndicatorView } from '../../api/types'
import { ChartFrame } from '../../charts/ChartFrame'
import { ToneBars } from '../../charts/ToneBars'
import { buildToneColumns } from '../../charts/toneColumns'
import { useLanguage } from '../../language/LanguageProvider'
import { addUpTones } from './dailyTotals'

/** Draw the shares of the three tones, all days and all types of source together. */
export function ArchivedToneChart({ indicators }: { indicators: readonly DailyIndicatorView[] }) {
  const { say } = useLanguage()
  const brandTones = addUpTones(indicators)

  return (
    <ChartFrame
      title={say('Tonalité archivée par marque', 'Archived sentiment by brand')}
      explanation={say(
        "Sur tout l'historique choisi. Entre parenthèses : nombre de publications analysées.",
        'Entire selected history. In brackets: number of publications analysed.',
      )}
      table={{
        fileName: say('tonalite-archivee', 'archived-sentiment'),
        rows: brandTones,
        columns: buildToneColumns(say),
      }}
    >
      <ToneBars brandTones={brandTones} />
    </ChartFrame>
  )
}
