/** The content of the tooltip of the timeline: the brands of one slice, and their total. */

import { useFormatting } from '../../language/useFormatting'
import { useLanguage } from '../../language/LanguageProvider'
import { ColourSquare } from '../Legend'
import { useBrandColours } from '../useBrandColours'
import { countMentions, type TimelineSlice } from './timelineSlices'
import { useSliceName } from './useSliceName'

interface SliceDetailsProps {
  slice: TimelineSlice
  sliceMinutes: number
  /** The visible brands, in the order of the watch sheet. */
  brands: readonly string[]
}

/** Draw one line per brand. The first brand is at the bottom, like in the bar. */
export function SliceDetails({ slice, sliceMinutes, brands }: SliceDetailsProps) {
  const { say } = useLanguage()
  const { formatNumber } = useFormatting()
  const { colourOf } = useBrandColours()
  const nameSlice = useSliceName(sliceMinutes)
  const mentionedBrands = brands.filter((brand) => slice.mentionsOf.has(brand))

  return (
    <div className="min-w-44 tabular-nums">
      <p className="font-medium">{nameSlice(slice)}</p>
      <ul className="my-1.5">
        {mentionedBrands.toReversed().map((brand) => (
          <li key={brand} className="flex items-center gap-2">
            <ColourSquare colour={colourOf(brand)} />
            {brand}
            <span className="ml-auto pl-4">{formatNumber(slice.mentionsOf.get(brand) ?? 0)}</span>
          </li>
        ))}
      </ul>
      <p className="flex justify-between border-t border-line pt-1.5 font-medium">
        {say('Total', 'Total')}
        <span>{formatNumber(countMentions(slice, brands))}</span>
      </p>
    </div>
  )
}
