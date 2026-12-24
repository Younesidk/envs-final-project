/**
 * A choice of the user that survives a reload of the page.
 *
 * Shared by the language, the theme, the period and the automatic refresh.
 */

import { useState } from 'react'

interface StoredChoiceOptions<Choice extends string> {
  /** `local` lasts for months. `session` lasts until the browser tab is closed. */
  storage: 'local' | 'session'
  key: string
  choices: readonly Choice[]
  defaultChoice: Choice
}

/** Like `useState`, for one value among `choices`, remembered by the browser. */
export function useStoredChoice<Choice extends string>(
  options: StoredChoiceOptions<Choice>,
): [Choice, (choice: Choice) => void] {
  const [choice, setChoice] = useState(() => readStoredChoice(options))

  function saveChoice(newChoice: Choice): void {
    setChoice(newChoice)
    try {
      openStorage(options.storage).setItem(options.key, newChoice)
    } catch {
      // A browser can refuse to store anything. The choice still works until the reload.
    }
  }

  return [choice, saveChoice]
}

function readStoredChoice<Choice extends string>(options: StoredChoiceOptions<Choice>): Choice {
  try {
    const storedText = openStorage(options.storage).getItem(options.key)
    // The stored text may come from an older version of the app: only accept a known one.
    return options.choices.find((choice) => choice === storedText) ?? options.defaultChoice
  } catch {
    return options.defaultChoice
  }
}

function openStorage(storage: 'local' | 'session'): Storage {
  return storage === 'local' ? window.localStorage : window.sessionStorage
}
