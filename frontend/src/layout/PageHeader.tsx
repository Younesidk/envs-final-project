/** The top of every page: its title, its introduction, and the controls of this page. */

import { type ReactNode, useEffect } from 'react'

import { useDataFreshness } from '../api/useDataFreshness'
import { useFormatting } from '../language/useFormatting'
import { useLanguage } from '../language/LanguageProvider'
import { Button } from '../ui/Button'
import { joinClasses } from '../ui/joinClasses'
import { APP_NAME } from './SideMenu'

interface PageHeaderProps {
  title: string
  introduction?: ReactNode
  /** `<PeriodSelector />`, `<RefreshSwitch />`: only what changes something on this page. */
  controls?: ReactNode
}

/** Draw the header, and write the title in the tab of the browser. */
export function PageHeader({ title, introduction, controls }: PageHeaderProps) {
  const { say } = useLanguage()
  const appName = say(...APP_NAME)

  useEffect(() => {
    document.title = `${title} · ${appName}`
  }, [title, appName])

  return (
    <header className="mb-10 space-y-6">
      <div className="flex flex-wrap items-start justify-between gap-x-10 gap-y-6">
        <div
          className={joinClasses(
            'max-w-[38rem] flex-1 space-y-3',
            // An introduction needs some width. When it lacks, the controls go below it.
            introduction ? 'basis-80' : 'basis-auto',
          )}
        >
          {/* `tabIndex` lets the app put the focus here when the page changes. */}
          <h1 tabIndex={-1} className="text-title outline-none">
            {title}
          </h1>
          {introduction && (
            <div className="text-lead text-pretty text-ink-secondary">{introduction}</div>
          )}
        </div>
        {controls && (
          <div className="flex flex-wrap items-start gap-x-4 gap-y-4 max-sm:w-full sm:gap-x-6">
            {controls}
          </div>
        )}
      </div>
      <OutdatedDataNotice />
    </header>
  )
}

/** Say it plainly when a refresh failed and the old numbers are still on screen. */
function OutdatedDataNotice() {
  const { say } = useLanguage()
  const { formatTime } = useFormatting()
  const { updatedAt, isOutdated, retry } = useDataFreshness()
  if (!isOutdated || updatedAt === null) return null

  const time = formatTime(updatedAt)
  return (
    <div
      role="status"
      className={joinClasses(
        'flex flex-wrap items-center justify-between gap-x-6 gap-y-2 border-y',
        'border-line-strong py-2',
      )}
    >
      <p>
        <strong className="font-semibold">{say('Données anciennes', 'Outdated data')}</strong>
        {say(
          ` : la dernière actualisation a échoué. Les chiffres datent de ${time}.`,
          `: the last refresh failed. These figures are from ${time}.`,
        )}
      </p>
      <Button variant="quiet" onClick={retry}>
        {say('Réessayer', 'Try again')}
      </Button>
    </div>
  )
}
