/** Says which colour is which. A click on a name can hide its bars, then show them again. */

import { useLanguage } from '../language/LanguageProvider'
import { joinClasses } from '../ui/joinClasses'

export interface LegendEntry {
  name: string
  /** A CSS colour, such as `var(--color-negative)`. */
  colour: string
}

interface LegendProps {
  entries: readonly LegendEntry[]
  hiddenNames?: ReadonlySet<string>
  /** Without it, the legend is a simple list. */
  onToggle?: (name: string) => void
}

/** Draw the legend, in the order of `entries`. */
export function Legend({ entries, hiddenNames = new Set(), onToggle }: LegendProps) {
  const { say } = useLanguage()

  return (
    <ul
      aria-label={say('Légende', 'Legend')}
      className={joinClasses('flex flex-wrap text-caption', onToggle ? '-mx-2' : 'gap-x-5 gap-y-1')}
    >
      {entries.map((entry) => {
        const isHidden = hiddenNames.has(entry.name)
        const content = <LegendContent entry={entry} isHidden={isHidden} />
        if (!onToggle) return <li key={entry.name}>{content}</li>

        return (
          <li key={entry.name}>
            <button
              type="button"
              aria-pressed={!isHidden}
              title={
                isHidden
                  ? say(`Afficher ${entry.name}`, `Show ${entry.name}`)
                  : say(`Masquer ${entry.name}`, `Hide ${entry.name}`)
              }
              onClick={() => onToggle(entry.name)}
              className={joinClasses(
                'flex min-h-10 items-center rounded-control px-2 transition-colors',
                'hover:bg-raised lg:min-h-8',
              )}
            >
              {content}
            </button>
          </li>
        )
      })}
    </ul>
  )
}

function LegendContent({ entry, isHidden }: { entry: LegendEntry; isHidden: boolean }) {
  return (
    <span className="flex items-center gap-2">
      <ColourSquare colour={entry.colour} isHidden={isHidden} />
      <span className={isHidden ? 'text-ink-muted line-through' : undefined}>{entry.name}</span>
    </span>
  )
}

/** The small square of a colour, also used in the tooltips. Empty when hidden. */
export function ColourSquare({ colour, isHidden }: { colour: string; isHidden?: boolean }) {
  return (
    <span
      aria-hidden
      className="size-3 shrink-0 rounded-[2px] border"
      style={{ borderColor: colour, backgroundColor: isHidden ? 'transparent' : colour }}
    />
  )
}
