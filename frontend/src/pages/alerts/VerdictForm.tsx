/** The decision of the analyst about one alert: a note if they want, and two buttons. */

import { type RefObject, useState } from 'react'

import { useSendVerdict } from '../../api/queries'
import type { Verdict } from '../../api/types'
import { ALERT_STATUS_LABELS } from '../../language/labels'
import { useLanguage } from '../../language/LanguageProvider'
import { Button } from '../../ui/Button'
import { ErrorMessage } from '../../ui/ErrorMessage'
import { joinClasses } from '../../ui/joinClasses'
import { TextArea } from '../../ui/TextArea'
import { useToast } from '../../ui/Toast'

// The longest time between the two clicks of a double click.
const DOUBLE_CLICK_MILLISECONDS = 500

interface VerdictFormProps {
  alertId: number
  note: string
  onNoteChange: (note: string) => void
  /** When the last verdict was sent, whatever its alert. Shared by the forms of the desk. */
  lastVerdictTime: RefObject<number>
  /** Called just before the request. */
  onSend: () => void
  /** The verdict was not saved, so the alert stays open. */
  onFailure: () => void
}

/**
 * Draw the form. It stays at the bottom of the screen while the evidence scrolls.
 *
 * Not on a very low screen, where it would hide the evidence: a phone held sideways, or a
 * page that is strongly zoomed.
 */
export function VerdictForm(props: VerdictFormProps) {
  const { say } = useLanguage()
  const { note, onNoteChange } = props
  const { sentVerdict, error, send } = useVerdictSending(props)

  return (
    <form
      aria-label={say("Décision de l'analyste", 'Analyst decision')}
      className={joinClasses(
        '-mx-4 border-t border-line-strong bg-canvas px-4 py-4 md:-mx-6 md:px-6',
        '[@media(min-height:36rem)]:sticky [@media(min-height:36rem)]:bottom-0',
        'lg:rounded-b-surface lg:bg-surface xl:-mx-8 xl:px-8',
      )}
    >
      {error && (
        <div className="pb-4">
          <ErrorMessage
            error={error}
            failedAction={say(
              "La décision n'est pas enregistrée : l'alerte reste à vérifier.",
              "Couldn't save the decision. The alert still needs review.",
            )}
          />
        </div>
      )}
      <div className="grid gap-4 xl:grid-cols-[minmax(0,1fr)_auto] xl:items-end">
        <TextArea
          label={say("Note de l'analyste (facultative)", 'Analyst note (optional)')}
          placeholder={say(
            'Pourquoi confirmer ou rejeter cette alerte ?',
            'Why are you confirming or rejecting this alert?',
          )}
          value={note}
          onChange={onNoteChange}
          rows={2}
        />
        <VerdictButtons sentVerdict={sentVerdict} onChoose={send} />
      </div>
    </form>
  )
}

/** Send the verdict, then announce it. `sentVerdict` is the one being saved, or `null`. */
function useVerdictSending({
  alertId,
  note,
  lastVerdictTime,
  onSend,
  onFailure,
}: VerdictFormProps) {
  const { say } = useLanguage()
  const showToast = useToast()
  const request = useSendVerdict()
  // `request.isPending` changes a moment after the click. This one changes at once.
  const [sentVerdict, setSentVerdict] = useState<Verdict | null>(null)

  async function send(status: Verdict): Promise<void> {
    // When the API is fast, the next alert is already there for the second click of a
    // double click: it would be judged without having been read.
    if (Date.now() - lastVerdictTime.current < DOUBLE_CLICK_MILLISECONDS) return
    lastVerdictTime.current = Date.now()

    setSentVerdict(status)
    onSend()
    try {
      const verdict = { status, analyst_note: note.trim() || null }
      await request.mutateAsync({ alertId, verdict })
      const label = say(...ALERT_STATUS_LABELS[status]).toLowerCase()
      showToast(say(`Décision enregistrée : alerte ${label}.`, `Decision saved: alert ${label}.`))
    } catch {
      onFailure() // The reason is in `request.error`, shown above the note.
    } finally {
      setSentVerdict(null)
    }
  }

  return { sentVerdict, error: request.error, send }
}

interface VerdictButtonsProps {
  sentVerdict: Verdict | null
  onChoose: (verdict: Verdict) => void
}

function VerdictButtons({ sentVerdict, onChoose }: VerdictButtonsProps) {
  const { say } = useLanguage()
  const saving = say('Enregistrement…', 'Saving…')
  const isBusy = sentVerdict !== null

  return (
    <div className="flex flex-wrap gap-2">
      <Button
        variant="main"
        isBusy={isBusy}
        busyLabel={sentVerdict === 'confirmed' ? saving : undefined}
        onClick={() => onChoose('confirmed')}
        className="max-sm:flex-1"
      >
        {say("Confirmer l'alerte", 'Confirm alert')}
      </Button>
      <Button
        isBusy={isBusy}
        busyLabel={sentVerdict === 'rejected' ? saving : undefined}
        onClick={() => onChoose('rejected')}
        className="max-sm:flex-1"
      >
        {say("Rejeter l'alerte", 'Reject alert')}
      </Button>
    </div>
  )
}
