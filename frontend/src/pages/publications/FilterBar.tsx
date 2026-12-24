/**
 * The filters above the list of publications.
 *
 * They are the groups made in step 3: brand, source type, tone and *type de veille*.
 */

import { type ReactNode, useId, useState } from 'react'

import type { WatchSheetView } from '../../api/types'
import { labelOfWatchType, SOURCE_TYPE_LABELS, TONE_LABELS } from '../../language/labels'
import { useFormatting } from '../../language/useFormatting'
import { type BilingualText, useLanguage } from '../../language/LanguageProvider'
import { Button } from '../../ui/Button'
import { joinClasses } from '../../ui/joinClasses'
import { Select } from '../../ui/Select'
import { type PublicationFilters, SOURCE_TYPES, TONES } from './publicationAddress'
import { SearchField } from './SearchField'

// "No filter". In French the word agrees with its label: "Marque : Toutes".
const ALL_FEMININE: BilingualText = ['Toutes', 'All']
const ALL_MASCULINE: BilingualText = ['Tous', 'All']

/** The columns of the bar, also used by its skeleton. The longest words get more room. */
export const FILTER_BAR_COLUMNS =
  'grid gap-4 md:grid-cols-4 xl:grid-cols-[1.5fr_0.9fr_1.5fr_0.9fr_1.15fr]'

interface FilterBarProps {
  watchSheet: WatchSheetView
  filters: PublicationFilters
  onChange: (changes: Partial<PublicationFilters>, options?: { replace?: boolean }) => void
}

/**
 * Draw the search and the four lists.
 *
 * On a phone the lists are behind a button. Otherwise they would fill the screen, and the
 * first publication would be far below.
 */
export function FilterBar({ watchSheet, filters, onChange }: FilterBarProps) {
  const [areListsOpen, setAreListsOpen] = useState(false)
  const listsId = useId()
  const { search, ...chosenInLists } = filters

  return (
    <div className={FILTER_BAR_COLUMNS}>
      <div className="flex items-end gap-3 md:col-span-4 xl:col-span-1">
        <SearchField
          search={search}
          // Each pause of the typing is not a step to go back to.
          onSearch={(newSearch) => onChange({ search: newSearch }, { replace: true })}
          className="min-w-0 flex-1"
        />
        <PhoneListsButton
          chosenCount={Object.values(chosenInLists).filter((value) => value !== null).length}
          isOpen={areListsOpen}
          listsId={listsId}
          onClick={() => setAreListsOpen(!areListsOpen)}
        />
      </div>
      {/* `contents`: from a tablet on, the lists are columns of the bar itself. */}
      <div
        id={listsId}
        className={joinClasses('gap-4 md:contents', areListsOpen ? 'grid' : 'hidden')}
      >
        <FilterLists watchSheet={watchSheet} filters={filters} onChange={onChange} />
      </div>
    </div>
  )
}

interface PhoneListsButtonProps {
  chosenCount: number
  isOpen: boolean
  listsId: string
  onClick: () => void
}

/** "Filtres (2)": the closed lists still say that they are used. */
function PhoneListsButton({ chosenCount, isOpen, listsId, onClick }: PhoneListsButtonProps) {
  const { say } = useLanguage()
  const { formatNumber } = useFormatting()
  const label = say('Filtres', 'Filters')

  return (
    <Button aria-expanded={isOpen} aria-controls={listsId} onClick={onClick} className="md:hidden">
      {chosenCount === 0 ? label : `${label} (${formatNumber(chosenCount)})`}
    </Button>
  )
}

function FilterLists({ watchSheet, filters, onChange }: FilterBarProps) {
  const { say } = useLanguage()

  return (
    <>
      <FilterList
        label={say('Marque', 'Brand')}
        allLabel={say(...ALL_FEMININE)}
        values={watchSheet.brands}
        chosenValue={filters.brand}
        onChoose={(brand) => onChange({ brand })}
        labelOf={(brand) => brand}
      />
      <FilterList
        label={say('Type de source', 'Source type')}
        allLabel={say(...ALL_MASCULINE)}
        values={SOURCE_TYPES}
        chosenValue={filters.sourceType}
        onChoose={(sourceType) => onChange({ sourceType })}
        labelOf={(sourceType) => say(...SOURCE_TYPE_LABELS[sourceType])}
      />
      <FilterList
        label={say('Tonalité', 'Sentiment')}
        allLabel={say(...ALL_FEMININE)}
        values={TONES}
        chosenValue={filters.tone}
        onChoose={(tone) => onChange({ tone })}
        labelOf={(tone) => say(...TONE_LABELS[tone])}
      />
      <FilterList
        label={say('Type de veille', 'Monitoring type')}
        allLabel={say(...ALL_MASCULINE)}
        values={watchSheet.watch_types}
        chosenValue={filters.watchType}
        onChoose={(watchType) => onChange({ watchType })}
        labelOf={(watchType) => labelOfWatchType(watchType, say)}
      />
    </>
  )
}

interface FilterListProps<Value extends string> {
  label: string
  allLabel: string
  values: readonly Value[]
  chosenValue: Value | null
  onChoose: (value: Value | null) => void
  labelOf: (value: Value) => string
}

/** One list. Its first line removes the filter. */
function FilterList<Value extends string>({
  label,
  allLabel,
  values,
  chosenValue,
  onChoose,
  labelOf,
}: FilterListProps<Value>): ReactNode {
  const options: { value: Value | ''; label: string }[] = [
    { value: '', label: allLabel },
    ...values.map((value) => ({ value, label: labelOf(value) })),
  ]

  return (
    <Select
      label={label}
      options={options}
      value={chosenValue ?? ''}
      onChange={(value) => onChoose(value === '' ? null : value)}
    />
  )
}
