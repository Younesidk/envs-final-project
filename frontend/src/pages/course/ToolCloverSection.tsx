/**
 * The functional clover: which functions each watch tool has, and where this app stands.
 *
 * Course: the *trèfle fonctionnel des outils de veille* (Duale, 2010).
 */

import { useLanguage } from '../../language/LanguageProvider'
import { Section } from '../../layout/Section'
import { CourseText } from './CourseText'
import { ALL_FUNCTIONS, CLOVER_ZONES } from './toolClover'
import { ToolCloverDrawing } from './ToolCloverDrawing'

/** Draw the explanation, and the clover beside it when there is room. */
export function ToolCloverSection() {
  const { say } = useLanguage()

  return (
    <Section
      title={say(
        'Le trèfle fonctionnel des outils de veille',
        'The functional clover of monitoring tools',
      )}
    >
      <div className="grid gap-x-12 gap-y-8 xl:grid-cols-[minmax(0,1fr)_43rem]">
        <Explanation />
        <figure className="max-w-[43rem]">
          <ToolCloverDrawing />
          <ToolList />
          <figcaption className="mt-4 text-caption text-ink-muted">
            {say("D'après Duale (2010).", 'Adapted from Duale (2010).')}
          </figcaption>
        </figure>
      </div>
    </Section>
  )
}

function Explanation() {
  const { say } = useLanguage()
  return (
    <p className="max-w-prose text-ink-secondary">
      <CourseText>
        {say(
          'Chaque cercle est une fonction : collecte, analyse ou diffusion. Un outil placé ' +
            'dans une intersection remplit plusieurs fonctions. Cette application remplit les ' +
            "trois : c'est un ",
          'This is the *trèfle fonctionnel* from the course. Each circle is a function: ' +
            'collection, analysis or sharing. A tool in an overlap has several functions. ' +
            'This app has all three: it is a ',
        )}
      </CourseText>
      <strong className="font-semibold text-ink">
        {say('progiciel de veille', 'monitoring suite')}
      </strong>
      <CourseText>{say('.', ' (*progiciel de veille*).')}</CourseText>
    </p>
  )
}

/**
 * The content of the drawing as a list.
 *
 * A phone is too narrow to write every tool in the circles, so the list names them under
 * the drawing. On a wide screen the drawing says it all, and the list is for screen readers.
 */
function ToolList() {
  const { say } = useLanguage()
  const { functions, softwareName, appName } = ALL_FUNCTIONS

  return (
    <dl className="mt-6 divide-y divide-line border-y border-line md:sr-only">
      {CLOVER_ZONES.map((zone) => (
        <ZoneLine
          key={zone.functions[0]}
          functions={say(...zone.functions)}
          tools={zone.tools.map((tool) => say(...tool)).join(', ')}
        />
      ))}
      <ZoneLine
        functions={say(...functions)}
        tools={`${say(...softwareName)} ${say(...appName)}`}
      />
    </dl>
  )
}

function ZoneLine({ functions, tools }: { functions: string; tools: string }) {
  return (
    <div className="py-3">
      <dt className="text-caption text-ink-muted">{functions}</dt>
      <dd>{tools}</dd>
    </div>
  )
}
