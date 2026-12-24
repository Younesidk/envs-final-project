/**
 * The six steps of the *processus de veille*, on a line that comes back to its start.
 *
 * What we obtain is written large: a question becomes data, then information, knowledge,
 * results and a memory. A wide screen shows a table, a phone shows a list.
 *
 * Course: Chapter 2, §3, and Chapter 3, §1.1 (from *donnée* to *connaissance*).
 */

import type { ReactNode } from 'react'

import { type BilingualText, useLanguage } from '../../language/LanguageProvider'
import { Section } from '../../layout/Section'
import { joinClasses } from '../../ui/joinClasses'
import { COURSE_STEPS, type CourseStep } from './courseSteps'
import { CourseText } from './CourseText'

const COLUMN_NAMES = {
  step: ['Étape', 'Step'],
  result: ['On obtient', 'Output'],
  concepts: ['Notions du cours', 'Concepts'],
  application: ["Dans l'application", 'In the app'],
} satisfies Record<string, BilingualText>

/** Draw the steps, then the way back to the first one. */
export function StepsSection() {
  const { say } = useLanguage()

  return (
    <Section
      title={say(
        'Les six étapes du processus de veille',
        'The six steps of the monitoring process',
      )}
    >
      <div className="relative hidden md:block">
        {/* From the middle of the first number (under the header row) to the last text. */}
        <CycleLine className="top-[70px]" />
        <StepsTable />
      </div>
      <div className="relative md:hidden">
        <CycleLine className="top-[14px]" />
        <StepsList />
      </div>
      <BackToFirstStep />
    </Section>
  )
}

/**
 * The line of the process, like the one of the menu: down through the numbers, then back
 * up on the left. The arrow shows in which direction to read it.
 *
 * It ends 32 px under the steps, in the middle of the first line of `BackToFirstStep`.
 */
function CycleLine({ className }: { className: string }) {
  return (
    <div
      aria-hidden
      className={joinClasses(
        'absolute -bottom-8 left-0 w-6 rounded-surface border border-line-strong',
        className,
      )}
    >
      <svg viewBox="0 0 8 8" className="absolute -top-[5.5px] left-0.5 size-2.5">
        <path d="M2 0.5 7 4 2 7.5Z" className="fill-ink" />
      </svg>
    </div>
  )
}

/** The number of a step. Its background, the one of the page, cuts the line behind it. */
function StepNumber({ position }: { position: number }) {
  return (
    <span className="relative ml-3 flex w-6 justify-center text-section">
      <span className="self-start bg-canvas px-1">{position + 1}</span>
    </span>
  )
}

function StepsTable() {
  const { say } = useLanguage()
  const columnNames = Object.values(COLUMN_NAMES)

  return (
    // Where there is less room, the browser shares it: long texts need more than short ones.
    <table className="w-full xl:table-fixed">
      <thead>
        <tr className="h-10 text-left text-caption text-ink-secondary">
          <td className="w-14" />
          {columnNames.map((name) => (
            <th
              key={name[0]}
              scope="col"
              className="pr-6 font-medium last:pr-0 xl:nth-2:w-[21%] xl:nth-3:w-[21%]"
            >
              {say(...name)}
            </th>
          ))}
        </tr>
      </thead>
      <tbody>
        {COURSE_STEPS.map((step, position) => (
          <StepRow key={step.name[0]} step={step} position={position} />
        ))}
      </tbody>
    </table>
  )
}

function StepRow({ step, position }: { step: CourseStep; position: number }) {
  const { say } = useLanguage()
  const cellClasses = 'border-t border-line py-4'

  return (
    // The result is larger than the other texts: the baseline keeps them on one line.
    <tr className="align-baseline">
      {/* No hairline here: it would cross the line of the process. */}
      <td className="py-4">
        <StepNumber position={position} />
      </td>
      <th scope="row" className={joinClasses(cellClasses, 'pr-6 text-left font-normal')}>
        {say(...step.name)}
      </th>
      <td className={joinClasses(cellClasses, 'pr-6 text-section whitespace-nowrap')}>
        {say(...step.result)}
      </td>
      <td className={joinClasses(cellClasses, 'pr-6 text-ink-secondary')}>
        <CourseText>{say(...step.concepts)}</CourseText>
      </td>
      <td className={cellClasses}>{say(...step.application)}</td>
    </tr>
  )
}

function StepsList() {
  const { say } = useLanguage()

  return (
    <ol className="space-y-8">
      {COURSE_STEPS.map((step, position) => (
        <li key={step.name[0]} className="flex gap-3">
          <StepNumber position={position} />
          <div className="min-w-0 flex-1 space-y-3">
            <div>
              <p className="text-ink-secondary">{say(...step.name)}</p>
              <p className="text-section">{say(...step.result)}</p>
            </div>
            <Detail name={COLUMN_NAMES.concepts}>
              <CourseText>{say(...step.concepts)}</CourseText>
            </Detail>
            <Detail name={COLUMN_NAMES.application}>{say(...step.application)}</Detail>
          </div>
        </li>
      ))}
    </ol>
  )
}

function Detail({ name, children }: { name: BilingualText; children: ReactNode }) {
  const { say } = useLanguage()
  return (
    <div>
      <p className="text-caption text-ink-muted">{say(...name)}</p>
      <p>{children}</p>
    </div>
  )
}

/** The end of the line: its text starts where the line turns back. */
function BackToFirstStep() {
  const { say } = useLanguage()
  return (
    <p className="mt-5 max-w-[calc(34rem+3.5rem)] pl-12 md:pl-14">
      <strong className="font-semibold">
        {say("Puis retour à l'étape 1.", 'Then back to step 1.')}
      </strong>{' '}
      {say(
        'Les alertes confirmées suggèrent de nouveaux mots-clés, les alertes rejetées font ' +
          'ignorer un terme. Le processus est un cycle, comme dans le modèle de Thiétart ' +
          '(1984), et non une ligne.',
        'Confirmed alerts suggest new keywords; rejected alerts make the app ignore a term. ' +
          "The process is a cycle, as in Thiétart's model (1984), not a line.",
      )}
    </p>
  )
}
