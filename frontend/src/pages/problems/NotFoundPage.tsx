/** Shown for an address that does not exist, for example after a typing mistake. */

import { useLocation } from 'react-router'

import { useLanguage } from '../../language/LanguageProvider'
import { PATHS } from '../../layout/menu'
import { PageHeader } from '../../layout/PageHeader'
import { PageLink } from '../../ui/PageLink'
import { TechnicalDetail } from './TechnicalDetail'

/** Say which address is wrong, and offer the two most useful pages. */
export function NotFoundPage() {
  const { say } = useLanguage()
  const { pathname } = useLocation()

  return (
    <>
      <PageHeader
        title={say('Page introuvable', 'Page not found')}
        introduction={say(
          "Aucune page de l'application ne porte cette adresse. Vérifiez-la, ou choisissez " +
            'une page dans le menu.',
          'No page in the app has this address. Check it, or choose a page from the menu.',
        )}
      />
      <TechnicalDetail label={say('Adresse demandée', 'Requested address')}>
        {pathname}
      </TechnicalDetail>
      <ul className="flex flex-wrap gap-x-8 gap-y-2">
        <li>
          <PageLink to={PATHS.overview}>
            {say("Voir la vue d'ensemble", 'View overview')}
          </PageLink>
        </li>
        <li>
          <PageLink to={PATHS.publications}>
            {say('Chercher dans les publications', 'Search publications')}
          </PageLink>
        </li>
      </ul>
    </>
  )
}
