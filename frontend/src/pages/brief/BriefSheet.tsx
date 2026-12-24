/** One brief, drawn as a sheet of paper: its title, its period and its sections. */

import type { BriefSection, BriefView } from '../../api/types'
import { useBackendText } from '../../language/backendText/useBackendText'
import { useLanguage } from '../../language/LanguageProvider'
import { useFormatting } from '../../language/useFormatting'
import { joinClasses } from '../../ui/joinClasses'

/**
 * Draw the sheet.
 *
 * The backend writes a brief in French, and `useBackendText` says the sentences it knows in
 * English. So a line that stayed French can stand among English ones: each text has its own
 * `lang`. A brief also quotes posts written by strangers: every line is shown as plain text.
 *
 * On paper the sheet of the screen disappears, since the paper is the sheet.
 */
export function BriefSheet({ brief }: { brief: BriefView }) {
  const { say } = useLanguage()
  const { formatDateTime } = useFormatting()
  const readBackendText = useBackendText()
  const title = readBackendText(brief.title)
  const start = formatDateTime(brief.period_start)
  const end = formatDateTime(brief.period_end)

  return (
    <article
      className={joinClasses(
        '@container rounded-surface border border-line bg-surface p-5 text-ink md:p-10',
        'lg:p-12 print:border-0 print:p-0',
      )}
    >
      <header className="space-y-3">
        <h2 lang={title.language} className="max-w-[36rem] text-title wrap-anywhere">
          {title.text}
        </h2>
        <p className="text-ink-secondary tabular-nums">
          {say(`Du ${start} au ${end}`, `From ${start} to ${end}`)}
        </p>
      </header>
      <div className="mt-10 space-y-8">
        {brief.sections.map((section, position) => (
          <SheetSection key={position} section={section} />
        ))}
      </div>
    </article>
  )
}

/** One part of the brief: its heading in the margin when there is room, its lines beside. */
function SheetSection({ section }: { section: BriefSection }) {
  const readBackendText = useBackendText()
  const heading = readBackendText(section.heading)
  const lines = section.lines.map(readBackendText)

  return (
    <section
      className={joinClasses(
        'grid gap-x-8 gap-y-3 border-t border-line pt-5 print:break-inside-avoid',
        '@xl:grid-cols-[10rem_minmax(0,1fr)]',
      )}
    >
      <h3 lang={heading.language} className="text-section wrap-anywhere">
        {heading.text}
      </h3>
      <ul className="max-w-prose space-y-2 wrap-anywhere @xl:pt-0.5">
        {lines.map((line, position) => (
          <li key={position} lang={line.language}>
            {line.text}
          </li>
        ))}
      </ul>
    </section>
  )
}
