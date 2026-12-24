/** Several lists in the same place, one shown at a time: "À vérifier (4)", "Confirmées (2)". */

import { type KeyboardEvent, type ReactNode, useId, useRef } from 'react'

import { useFormatting } from '../language/useFormatting'
import { joinClasses } from './joinClasses'

/** One tab. `count` is written in brackets after the label. */
export interface Tab<Id extends string> {
  id: Id
  label: string
  count?: number
}

interface TabsProps<Id extends string> {
  /** What the tabs choose, for screen readers: "Alertes par décision". */
  label: string
  tabs: readonly Tab<Id>[]
  selectedId: Id
  onSelect: (id: Id) => void
  /** The content of the selected tab. */
  children: ReactNode
}

/** Draw the tabs and their panel. The arrow keys, Home and End go through the tabs. */
export function Tabs<Id extends string>({
  label,
  tabs,
  selectedId,
  onSelect,
  children,
}: TabsProps<Id>) {
  const groupId = useId()
  const listRef = useRef<HTMLDivElement>(null)

  function handleKeyDown(event: KeyboardEvent): void {
    const selectedPosition = tabs.findIndex((tab) => tab.id === selectedId)
    const newPosition = findNextPosition(event.key, selectedPosition, tabs.length)
    if (newPosition === null) return

    event.preventDefault()
    onSelect(tabs[newPosition].id)
    listRef.current?.querySelectorAll<HTMLElement>('[role=tab]')[newPosition].focus()
  }

  return (
    <div>
      <div
        ref={listRef}
        role="tablist"
        aria-label={label}
        onKeyDown={handleKeyDown}
        className="flex flex-wrap gap-x-6 border-b border-line"
      >
        {tabs.map((tab) => (
          <TabButton
            key={tab.id}
            tab={tab}
            groupId={groupId}
            isSelected={tab.id === selectedId}
            onSelect={() => onSelect(tab.id)}
          />
        ))}
      </div>
      <div
        role="tabpanel"
        id={`${groupId}-panel`}
        aria-labelledby={`${groupId}-tab-${selectedId}`}
        className="pt-6"
      >
        {children}
      </div>
    </div>
  )
}

interface TabButtonProps {
  tab: Tab<string>
  groupId: string
  isSelected: boolean
  onSelect: () => void
}

function TabButton({ tab, groupId, isSelected, onSelect }: TabButtonProps) {
  const { formatNumber } = useFormatting()
  return (
    <button
      type="button"
      role="tab"
      id={`${groupId}-tab-${tab.id}`}
      aria-selected={isSelected}
      aria-controls={`${groupId}-panel`}
      // The Tab key enters the group once. The arrows move inside it.
      tabIndex={isSelected ? 0 : -1}
      onClick={onSelect}
      className={joinClasses(
        '-mb-px min-h-11 border-b-2 font-medium transition-colors',
        isSelected ? 'border-ink text-ink' : 'border-transparent text-ink-muted hover:text-ink',
      )}
    >
      {tab.count === undefined ? tab.label : `${tab.label} (${formatNumber(tab.count)})`}
    </button>
  )
}

/** Return the tab to go to, or `null` if the key does not move. After the last: the first. */
function findNextPosition(key: string, position: number, tabCount: number): number | null {
  switch (key) {
    case 'ArrowRight':
      return (position + 1) % tabCount
    case 'ArrowLeft':
      return (position - 1 + tabCount) % tabCount
    case 'Home':
      return 0
    case 'End':
      return tabCount - 1
    default:
      return null
  }
}
