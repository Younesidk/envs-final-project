/** Shown when a page itself fails: a mistake in its code, or a file that did not load. */

import { useRouteError } from 'react-router'

import { useLanguage } from '../../language/LanguageProvider'
import { PageHeader } from '../../layout/PageHeader'
import { Button } from '../../ui/Button'
import { TechnicalDetail } from './TechnicalDetail'

/** Say it plainly, with the technical message for the person who will correct it. */
export function PageProblem() {
  const { say } = useLanguage()
  const error = useRouteError()

  return (
    <>
      <PageHeader
        title={say("Cette page n'a pas pu s'afficher", "Couldn't display this page")}
        introduction={say(
          'Rechargez la page. Si le problème revient, transmettez le message ci-dessous.',
          'Reload the page. If the problem comes back, share the message below.',
        )}
      />
      <TechnicalDetail label={say('Message technique', 'Error message')}>
        {error instanceof Error ? error.message : String(error)}
      </TechnicalDetail>
      <Button variant="main" onClick={() => window.location.reload()}>
        {say('Recharger la page', 'Reload page')}
      </Button>
    </>
  )
}
