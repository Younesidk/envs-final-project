/** The table that goes with `ToneBars`: how many publications of each tone per brand. */

import type { BrandToneView } from '../api/types'
import { TONE_LABELS } from '../language/labels'
import type { Say } from '../language/LanguageProvider'
import type { TableColumn } from '../ui/DataTable'

/** Return the columns, in the order of the bars: negative, neutral, positive. */
export function buildToneColumns(say: Say): TableColumn<BrandToneView>[] {
  return [
    { header: say('Marque', 'Brand'), type: 'text', readValue: (tone) => tone.brand },
    {
      header: say(...TONE_LABELS.negative),
      type: 'number',
      readValue: (tone) => tone.negative_count,
    },
    {
      header: say(...TONE_LABELS.neutral),
      type: 'number',
      readValue: (tone) => tone.neutral_count,
    },
    {
      header: say(...TONE_LABELS.positive),
      type: 'number',
      readValue: (tone) => tone.positive_count,
    },
  ]
}
