/** The *part de voix*: how much of the conversation is about each brand. */

import type { ShareOfVoiceView } from '../../api/types'
import { ChartFrame } from '../../charts/ChartFrame'
import { HorizontalBars } from '../../charts/HorizontalBars'
import { useBrandColours } from '../../charts/useBrandColours'
import { useFormatting } from '../../language/useFormatting'
import { useLanguage } from '../../language/LanguageProvider'

/** Draw one bar per brand, in the order of the API: the largest share first. */
export function ShareOfVoiceChart({ shares }: { shares: readonly ShareOfVoiceView[] }) {
  const { say } = useLanguage()
  const { formatPercent, formatCount } = useFormatting()
  const { colourOf } = useBrandColours()

  return (
    <ChartFrame
      title={say('Part de voix de chaque marque', 'Share of voice by brand')}
      explanation={say(
        'Part de la conversation : mentions de la marque sur le total des mentions.',
        "Each brand's share of the conversation: its mentions out of all mentions.",
      )}
      table={{
        fileName: say('part-de-voix', 'share-of-voice'),
        rows: shares,
        columns: [
          { header: say('Marque', 'Brand'), type: 'text', readValue: (share) => share.brand },
          { header: 'Mentions', type: 'number', readValue: (share) => share.mention_count },
          {
            header: say('Part de voix', 'Share of voice'),
            type: 'percent',
            readValue: (share) => share.share_percent,
          },
        ],
      }}
    >
      <HorizontalBars
        rows={shares.map((share) => ({
          name: share.brand,
          value: share.share_percent,
          label: formatPercent(share.share_percent),
          detail: formatCount(share.mention_count, 'mention', 'mentions'),
          colour: colourOf(share.brand),
        }))}
      />
    </ChartFrame>
  )
}
