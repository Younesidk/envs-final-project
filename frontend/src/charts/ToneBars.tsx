/**
 * The share of negative, neutral and positive publications of each brand.
 *
 * Course: *e-réputation*. Shares, not counts: a small brand can then be compared with a
 * large one. The number of analysed publications is written next to the brand, because
 * 50 % of 4 publications does not mean much.
 */

import { useState } from 'react'

import type { BrandToneView, Tone } from '../api/types'
import { shareInPercent } from '../language/formatting'
import { TONE_LABELS } from '../language/labels'
import { useFormatting } from '../language/useFormatting'
import { useLanguage } from '../language/LanguageProvider'
import { joinClasses } from '../ui/joinClasses'
import { ColourSquare, Legend } from './Legend'
import { Tooltip } from './Tooltip'
import { useElementWidth } from './useElementWidth'

// From left to right. The grey segment is pale, so its label is in ink.
const TONES: readonly { tone: Tone; colour: string; labelClass: string }[] = [
  { tone: 'negative', colour: 'var(--color-negative)', labelClass: 'text-on-tone' },
  { tone: 'neutral', colour: 'var(--color-neutral-tone)', labelClass: 'text-ink' },
  { tone: 'positive', colour: 'var(--color-positive)', labelClass: 'text-on-tone' },
]

// "22,8 %" needs 45 pixels, and some air on both sides. A narrower segment is drawn without
// its percentage: the details and the table still give it.
const NARROWEST_SEGMENT_WITH_LABEL = 56

/**
 * Draw one bar per brand, in the order received.
 *
 * In a narrow column, the brand goes above its bar: the bar then has the whole width, and
 * its percentages stay readable.
 */
export function ToneBars({ brandTones }: { brandTones: readonly BrandToneView[] }) {
  const { say } = useLanguage()

  return (
    <div className="@container space-y-4">
      <Legend
        entries={TONES.map(({ tone, colour }) => ({ name: say(...TONE_LABELS[tone]), colour }))}
      />
      <ul className="grid gap-x-4 gap-y-3 @md:grid-cols-[fit-content(40%)_minmax(0,1fr)]">
        {brandTones.map((brandTone) => (
          <BrandRow key={brandTone.brand} brandTone={brandTone} />
        ))}
      </ul>
    </div>
  )
}

/** The three tones of a brand, with the count and the share of each. */
interface ToneShare {
  tone: Tone
  colour: string
  labelClass: string
  count: number
  percent: number
}

function BrandRow({ brandTone }: { brandTone: BrandToneView }) {
  const { say } = useLanguage()
  const { formatNumber } = useFormatting()
  const total = brandTone.negative_count + brandTone.neutral_count + brandTone.positive_count
  const shares = TONES.map((style) => {
    const count = brandTone[`${style.tone}_count`]
    return { ...style, count, percent: shareInPercent(count, total) }
  })

  return (
    <li className="grid items-center gap-y-1 @md:col-span-2 @md:grid-cols-subgrid">
      <span>
        {brandTone.brand}{' '}
        <span className="text-ink-muted tabular-nums">({formatNumber(total)})</span>
      </span>
      {total === 0 ? (
        <span className="text-ink-muted">{say('Non analysée', 'Not analysed')}</span>
      ) : (
        <ToneBar brand={brandTone.brand} shares={shares} />
      )}
    </li>
  )
}

/** One bar. The mouse and the keyboard both open the exact numbers. */
function ToneBar({ brand, shares }: { brand: string; shares: readonly ToneShare[] }) {
  const { say } = useLanguage()
  const { formatPercent } = useFormatting()
  const [barRef, barWidth] = useElementWidth()
  const [isOpen, setIsOpen] = useState(false)

  const description = shares
    .map(({ tone, percent }) => `${say(...TONE_LABELS[tone])} ${formatPercent(percent)}`)
    .join(', ')

  return (
    <div
      ref={barRef}
      role="img"
      aria-label={say(`${brand} : ${description}`, `${brand}: ${description}`)}
      tabIndex={0}
      onPointerEnter={() => setIsOpen(true)}
      onPointerLeave={() => setIsOpen(false)}
      onFocus={() => setIsOpen(true)}
      onBlur={() => setIsOpen(false)}
      className="relative flex h-7 gap-px"
    >
      {shares.map((share) => (
        <ToneSegment key={share.tone} share={share} barWidth={barWidth} />
      ))}
      {isOpen && (
        <Tooltip x={barWidth / 2} y={34} areaWidth={barWidth}>
          <ToneDetails shares={shares} />
        </Tooltip>
      )}
    </div>
  )
}

/** One coloured part of the bar, with its percentage when there is room for it. */
function ToneSegment({ share, barWidth }: { share: ToneShare; barWidth: number }) {
  const { formatPercent } = useFormatting()
  const segmentWidth = (share.percent / 100) * barWidth

  return (
    <span
      className={joinClasses(
        'flex items-center justify-center overflow-hidden text-caption font-medium',
        'whitespace-nowrap tabular-nums',
        share.labelClass,
      )}
      style={{ width: `${share.percent}%`, backgroundColor: share.colour }}
    >
      {segmentWidth >= NARROWEST_SEGMENT_WITH_LABEL && formatPercent(share.percent)}
    </span>
  )
}

function ToneDetails({ shares }: { shares: readonly ToneShare[] }) {
  const { say } = useLanguage()
  const { formatPercent, formatCount } = useFormatting()

  return (
    <ul className="space-y-1 whitespace-nowrap">
      {shares.map(({ tone, colour, count, percent }) => (
        <li key={tone} className="flex items-center gap-2 tabular-nums">
          <ColourSquare colour={colour} />
          {say(...TONE_LABELS[tone])} {formatPercent(percent)}
          <span className="ml-auto pl-3 text-ink-muted">
            {formatCount(count, 'publication', 'publications')}
          </span>
        </li>
      ))}
    </ul>
  )
}
