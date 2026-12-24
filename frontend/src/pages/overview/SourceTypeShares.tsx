/**
 * How much comes from the press, and how much from social networks.
 *
 * Course: *sources formelles* and *sources informelles*. The two are far from equal, often
 * 0,2 % against 99,8 %. One bar at the true scale shows it better than two figures alone.
 */

import type { OverviewView, SourceType } from '../../api/types'
import { shareInPercent } from '../../language/formatting'
import { SOURCE_TYPE_LABELS } from '../../language/labels'
import { useFormatting } from '../../language/useFormatting'
import { useLanguage } from '../../language/LanguageProvider'
import { Section } from '../../layout/Section'
import { joinClasses } from '../../ui/joinClasses'

/** Draw the two shares: the press on the left, social networks on the right. */
export function SourceTypeShares({ overview }: { overview: OverviewView }) {
  const { say } = useLanguage()

  return (
    <Section
      title={say('Sources formelles et informelles', 'Formal and informal sources')}
      explanation={say(
        'La presse sert à confirmer ou à contredire ce que disent les réseaux sociaux.',
        'Press coverage helps confirm or contradict what people say on social networks.',
      )}
    >
      <dl className="flex justify-between gap-6">
        <ShareOfType sourceType="formal" overview={overview} />
        <ShareOfType sourceType="informal" overview={overview} className="text-right" />
      </dl>
      <ProportionBar
        formalPercent={shareInPercent(overview.formal_count, overview.item_count)}
      />
    </Section>
  )
}

interface ShareOfTypeProps {
  sourceType: SourceType
  overview: OverviewView
  className?: string
}

function ShareOfType({ sourceType, overview, className }: ShareOfTypeProps) {
  const { say } = useLanguage()
  const { formatPercent, formatCount } = useFormatting()
  const count = overview[`${sourceType}_count`]

  return (
    <div className={className}>
      <dt>{say(...SOURCE_TYPE_LABELS[sourceType])}</dt>
      <dd className="text-section font-medium tabular-nums">
        {formatPercent(shareInPercent(count, overview.item_count))}
      </dd>
      <dd className="text-caption text-ink-muted tabular-nums">
        {formatCount(count, 'publication', 'publications')}
      </dd>
    </div>
  )
}

/** The whole width is all the publications. The figures above say the same in words. */
function ProportionBar({ formalPercent }: { formalPercent: number }) {
  return (
    <div aria-hidden className="mt-4 flex h-6 gap-0.5">
      <span
        // Two pixels at least: with 0,2 % the press would vanish, but it is not nothing.
        className={joinClasses('shrink-0 bg-ink', formalPercent > 0 && 'min-w-0.5')}
        style={{ width: `${formalPercent}%` }}
      />
      <span className="flex-1 bg-line-strong" />
    </div>
  )
}
