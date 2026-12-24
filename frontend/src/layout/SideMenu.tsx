/**
 * The content of the menu: the name of the app, the pages, the language and the theme.
 *
 * `AppShell` shows it at the side of the page, `PhoneMenu` in a panel. The pages stand on
 * a closed line, because the *processus de veille* is a cycle: after step 6 it goes back
 * to step 1, with what the analyst has learnt.
 */

import { useLocation } from 'react-router'

import { type Language, useLanguage } from '../language/LanguageProvider'
import { type Theme, useTheme } from '../settings/ThemeProvider'
import { joinClasses } from '../ui/joinClasses'
import { SegmentedControl } from '../ui/SegmentedControl'
import { AlertCount } from './AlertCount'
import { COURSE_PAGE, type MenuGroup, PATHS, PROCESS_STEPS } from './menu'
import { MenuLink } from './MenuLink'

/** The name of the app, in both languages. `index.html` has the same two. */
export const APP_NAME = ['Veille sur les assistants IA', 'AI assistant monitoring'] as const

/**
 * Draw the whole menu. `onNavigate` lets the phone panel close itself.
 *
 * `short:` brings the lines closer on a projector, so that the language and the theme stay
 * visible at the bottom.
 */
export function SideMenu({ onNavigate }: { onNavigate?: () => void }) {
  const { say } = useLanguage()

  return (
    <div className="flex min-h-full flex-col gap-6 px-4 py-6 lg:short:gap-3 lg:short:py-4">
      <p className="max-w-48 pl-2 text-section text-balance">{say(...APP_NAME)}</p>
      <nav aria-label={say('Pages', 'Pages')} className="space-y-5 lg:short:space-y-3">
        <ProcessCycle onNavigate={onNavigate} />
        <section className="pl-9">
          <h2 className="px-2 text-caption text-ink-muted">{say('Comprendre', 'Learn')}</h2>
          <MenuLink page={COURSE_PAGE} onNavigate={onNavigate} />
        </section>
      </nav>
      <div className="mt-auto space-y-3 pt-2 lg:short:space-y-2 lg:short:pt-0">
        <LanguageControl />
        <ThemeControl />
      </div>
    </div>
  )
}

/** The six steps, on a line that comes back to its start. */
function ProcessCycle({ onNavigate }: { onNavigate?: () => void }) {
  const { say } = useLanguage()

  return (
    <div className="relative">
      <CycleLine />
      <ol className="space-y-3 lg:short:space-y-1.5">
        {PROCESS_STEPS.map((step) => (
          <ProcessStep key={step.stepNumber} step={step} onNavigate={onNavigate} />
        ))}
      </ol>
      <p className="mt-3 pl-11 text-caption text-ink-muted lg:short:mt-1.5">
        {say("puis retour à l'étape 1", 'then back to step 1')}
      </p>
    </div>
  )
}

/**
 * The line of the process: down through the numbers, then back up on the left.
 *
 * It goes from the middle of the first line of text to the middle of the last one (a line
 * is 20 px high), and the arrow shows in which direction to read it.
 */
function CycleLine() {
  return (
    <div
      aria-hidden
      className="absolute inset-y-2.5 left-0 w-[20.5px] rounded-control border border-line-strong"
    >
      <svg viewBox="0 0 8 8" className="absolute -top-[4.5px] left-1.5 size-2">
        <path d="M2 0.5 7 4 2 7.5Z" className="fill-ink-muted" />
      </svg>
    </div>
  )
}

function ProcessStep({ step, onNavigate }: { step: MenuGroup; onNavigate?: () => void }) {
  const { say } = useLanguage()
  const { pathname } = useLocation()
  const isCurrentStep = step.pages.some((page) => page.path === pathname)

  return (
    <li className="relative">
      <h2 className="flex text-caption text-ink-muted">
        <span aria-hidden className="mr-2 ml-1 flex w-8 shrink-0 justify-center">
          {/* The background of the menu cuts the line behind the number. */}
          <span
            className={joinClasses('bg-surface px-1', isCurrentStep && 'font-semibold text-ink')}
          >
            {step.stepNumber}
          </span>
        </span>
        <span className="sr-only">{say(...step.stepPrefix)} </span>
        <span className={joinClasses('first-letter:uppercase', isCurrentStep && 'text-ink')}>
          {say(...step.name)}
        </span>
      </h2>
      <ul className="mt-0.5 pl-9">
        {step.pages.map((page) => (
          <li key={page.path}>
            <MenuLink page={page} onNavigate={onNavigate}>
              {page.path === PATHS.alerts && <AlertCount />}
            </MenuLink>
          </li>
        ))}
      </ul>
    </li>
  )
}

function LanguageControl() {
  const { language, chooseLanguage } = useLanguage()
  return (
    <SegmentedControl<Language>
      // Bilingual on purpose: anyone must be able to find it.
      label="Langue / Language"
      isLabelHidden
      options={[
        { value: 'fr', label: 'Français' },
        { value: 'en', label: 'English' },
      ]}
      value={language}
      onChange={chooseLanguage}
    />
  )
}

function ThemeControl() {
  const { say } = useLanguage()
  const { theme, chooseTheme } = useTheme()
  return (
    <SegmentedControl<Theme>
      label={say("Couleurs de l'écran", 'Theme')}
      isLabelHidden
      options={[
        { value: 'system', label: say('Auto', 'Auto') },
        { value: 'light', label: say('Clair', 'Light') },
        { value: 'dark', label: say('Sombre', 'Dark') },
      ]}
      value={theme}
      onChange={chooseTheme}
    />
  )
}
