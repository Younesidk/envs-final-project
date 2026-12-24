/** The number of alerts that wait for the analyst, beside "Alertes" in the menu. */

import { useEffect } from 'react'
import { useLocation } from 'react-router'

import { useOverview } from '../api/queries'
import { useFormatting } from '../language/useFormatting'
import { useLanguage } from '../language/LanguageProvider'
import { usePeriod } from '../settings/PeriodProvider'
import { Highlight } from '../ui/Highlight'

/** Draw the number, highlighted. Nothing when there is no work to do. */
export function AlertCount() {
  const { say } = useLanguage()
  const { formatNumber } = useFormatting()
  const { pathname } = useLocation()
  const { period } = usePeriod()
  // The same request as the overview page, so the two numbers are always equal. The
  // period does not matter here: the API counts all the alerts to check.
  const { data: overview, refetch } = useOverview(period.hours)

  // The menu never leaves the screen, so nothing would make it ask again.
  useEffect(() => {
    void refetch({ cancelRefetch: false })
  }, [pathname, refetch])

  if (!overview || overview.pending_alert_count === 0) return null
  return (
    <span className="tabular-nums">
      <Highlight>{formatNumber(overview.pending_alert_count)}</Highlight>
      <span className="sr-only"> {say('à vérifier', 'to review')}</span>
    </span>
  )
}
