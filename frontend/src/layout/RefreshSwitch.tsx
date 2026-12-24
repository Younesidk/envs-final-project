/** Turns the automatic refresh on or off, and says when the data arrived. */

import { useDataFreshness } from '../api/useDataFreshness'
import { useFormatting } from '../language/useFormatting'
import { useLanguage } from '../language/LanguageProvider'
import { REFRESH_EVERY_SECONDS, useAutomaticRefresh } from '../settings/AutomaticRefreshProvider'
import { Switch } from '../ui/Switch'

/**
 * Draw the switch, for the header of a page that uses `isLive: true`.
 *
 * When a refresh fails, `PageHeader` says that the data is old.
 */
export function RefreshSwitch() {
  const { say } = useLanguage()
  const { formatTime } = useFormatting()
  const { isRefreshOn, turnRefresh } = useAutomaticRefresh()
  const { updatedAt } = useDataFreshness()

  const rhythm = isRefreshOn
    ? say(`Toutes les ${REFRESH_EVERY_SECONDS} s`, `Every ${REFRESH_EVERY_SECONDS} s`)
    : say('En pause', 'Paused')
  const time = updatedAt && formatTime(updatedAt)

  return (
    <Switch
      label={say('Actualisation automatique', 'Auto-refresh')}
      isOn={isRefreshOn}
      onChange={turnRefresh}
    >
      <p>{rhythm}</p>
      {time && <p className="tabular-nums">{say(`Dernière à ${time}`, `Updated at ${time}`)}</p>}
    </Switch>
  )
}
