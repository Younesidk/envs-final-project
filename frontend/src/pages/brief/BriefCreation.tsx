/** Asks the API to write a brief about the period chosen in the header, then shows it. */

import { useNavigate } from 'react-router'

import { useCreateBrief } from '../../api/queries'
import { useLanguage } from '../../language/LanguageProvider'
import { usePeriod } from '../../settings/PeriodProvider'
import { Button } from '../../ui/Button'
import { ErrorMessage } from '../../ui/ErrorMessage'
import { useToast } from '../../ui/Toast'
import { addressOfBrief } from './useChosenBrief'

/** Draw the button, the period that the brief will cover, and the error if it fails. */
export function BriefCreation() {
  const { say } = useLanguage()
  const { period } = usePeriod()
  const createBrief = useCreateBrief()
  const navigate = useNavigate()
  const showToast = useToast()
  const periodName = say(...period.label).toLowerCase()

  function create(): void {
    createBrief.mutate(period.hours, {
      onSuccess: (newBrief) => {
        void navigate(addressOfBrief(newBrief.id))
        showToast(say('La note est prête.', 'Your brief is ready.'))
      },
    })
  }

  return (
    <div className="space-y-2">
      <Button
        variant="main"
        onClick={create}
        isBusy={createBrief.isPending}
        busyLabel={say('Rédaction de la note…', 'Writing brief…')}
      >
        {say('Créer une note', 'Create brief')}
      </Button>
      <p className="text-caption text-ink-secondary">
        {say(
          `Période couverte : ${periodName} (réglable en haut de la page).`,
          `Period covered: ${periodName} (change it at the top of the page).`,
        )}
      </p>
      {createBrief.error && (
        <ErrorMessage
          error={createBrief.error}
          failedAction={say("La note n'est pas créée.", "Couldn't create the brief.")}
        />
      )}
    </div>
  )
}
