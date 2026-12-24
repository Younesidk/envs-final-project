/** The tone of the publications about each brand. Course: *e-réputation*. */

import type { BrandToneView } from '../../api/types'
import { ChartFrame } from '../../charts/ChartFrame'
import { ToneBars } from '../../charts/ToneBars'
import { buildToneColumns } from '../../charts/toneColumns'
import { useLanguage } from '../../language/LanguageProvider'

/** Draw the shares of the three tones, and give their counts in the table. */
export function ToneChart({ brandTones }: { brandTones: readonly BrandToneView[] }) {
  const { say } = useLanguage()

  return (
    <ChartFrame
      title={say('Tonalité des publications par marque', 'Publication sentiment by brand')}
      explanation={say(
        'E-réputation, estimée par un modèle de langue. Entre parenthèses : nombre de ' +
          'publications analysées.',
        'Online reputation, estimated by a language model. The number of publications ' +
          'analysed is in brackets.',
      )}
      table={{
        fileName: say('tonalite-par-marque', 'sentiment-by-brand'),
        rows: brandTones,
        columns: buildToneColumns(say),
      }}
    >
      <ToneBars brandTones={brandTones} />
    </ChartFrame>
  )
}
