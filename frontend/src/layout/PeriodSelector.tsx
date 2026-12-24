/** The choice of the observed period, in the header of the pages that depend on it. */

import { useLanguage } from '../language/LanguageProvider'
import { PERIODS, usePeriod } from '../settings/PeriodProvider'
import { Select } from '../ui/Select'

/** Draw the list of periods. The choice is kept when the user goes to another page. */
export function PeriodSelector() {
  const { say } = useLanguage()
  const { period, choosePeriod } = usePeriod()

  return (
    <Select
      label={say('Période observée', 'Time period')}
      options={PERIODS.map(({ id, label }) => ({ value: id, label: say(...label) }))}
      value={period.id}
      onChange={choosePeriod}
      // On a phone, it shares the line with the control beside it.
      className="min-w-36 flex-1 sm:w-48 sm:flex-none"
    />
  )
}
