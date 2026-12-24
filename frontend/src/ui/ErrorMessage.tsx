/**
 * Shown when the API has a problem: what happened, and what to do.
 *
 * It takes the place of the data that could not be read, or stands beside the button of an
 * action that failed.
 */

import { CircleAlert, RotateCw } from 'lucide-react'
import type { ReactNode } from 'react'

import { ApiRefusedRequestError, ApiUnavailableError } from '../api/errors'
import { type BilingualText, type Say, useLanguage } from '../language/LanguageProvider'
import { Button } from './Button'
import { CommandLine } from './CommandLine'

const START_API_COMMAND = 'docker compose up -d api'

// The API explains its errors in French. These are the same explanations for an English
// reader, by error code (see backend/controllers/errors.py).
const ENGLISH_ERROR_EXPLANATIONS: Record<number, string | undefined> = {
  404: "This alert or brief doesn't exist.",
  422: "The request isn't valid: one of the values needs correcting.",
  503: "The database can't be reached. Check that Docker is running, then try again.",
}
const READ_THE_TERMINAL: BilingualText = [
  "Lisez le terminal de l'API pour en savoir plus.",
  'Check the API terminal for details.',
]

interface ErrorMessageProps {
  error: Error
  /** For an action: what did not happen, such as "La note n'est pas créée." */
  failedAction?: string
  onRetry?: () => void
}

/** Explain an error of `api/errors.ts`, with a button to try again. */
export function ErrorMessage({ error, failedAction, onRetry }: ErrorMessageProps) {
  const { say } = useLanguage()
  const isApiUnavailable = error instanceof ApiUnavailableError
  const reason = isApiUnavailable
    ? describeUnavailableApi(failedAction !== undefined, say)
    : describeError(error, say)

  return (
    <div role="alert" className="max-w-prose space-y-3 py-2">
      <Problem>{failedAction ?? reason}</Problem>
      {failedAction && <p>{reason}</p>}
      {isApiUnavailable && <StartApiHelp />}
      {onRetry && (
        <Button onClick={onRetry} icon={<RotateCw size={18} strokeWidth={1.5} aria-hidden />}>
          {say('Réessayer', 'Try again')}
        </Button>
      )}
    </div>
  )
}

/** The sentence that says what happened. The red icon tells it apart from an empty page. */
function Problem({ children }: { children: ReactNode }) {
  return (
    <p className="flex gap-2 font-medium">
      <CircleAlert
        size={18}
        strokeWidth={1.5}
        aria-hidden
        className="mt-[3px] shrink-0 text-negative"
      />
      <span>{children}</span>
    </p>
  )
}

/** How to start the API again. */
function StartApiHelp() {
  const { say } = useLanguage()
  return (
    <>
      <p>
        {say(
          'Démarrez-la dans un terminal, depuis le dossier du projet, puis réessayez :',
          'Start it in a terminal from the project folder, then try again:',
        )}
      </p>
      <CommandLine command={START_API_COMMAND} />
    </>
  )
}

function describeUnavailableApi(isAction: boolean, say: Say): string {
  if (isAction) return say("Impossible de joindre l'API.", "Couldn't reach the API.")
  return say(
    "Impossible de joindre l'API : les données ne peuvent pas être affichées.",
    "Couldn't reach the API, so the data can't be displayed.",
  )
}

function describeError(error: Error, say: Say): string {
  if (!(error instanceof ApiRefusedRequestError)) {
    // A mistake in our own code: its technical message, in English, helps to find it.
    return say(`Erreur inattendue : ${error.message}`, `Unexpected error: ${error.message}`)
  }

  const code = error.statusCode
  const frenchExplanation = error.frenchMessage ?? READ_THE_TERMINAL[0]
  const englishExplanation = ENGLISH_ERROR_EXPLANATIONS[code] ?? READ_THE_TERMINAL[1]
  return say(
    `L'API n'a pas pu répondre (code ${code}). ${frenchExplanation}`,
    `The API couldn't respond (code ${code}). ${englishExplanation}`,
  )
}
