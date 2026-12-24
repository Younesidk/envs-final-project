/** The search in the text of the publications. It starts by itself when the user stops typing. */

import { Search } from 'lucide-react'
import { type FormEvent, useEffect, useEffectEvent, useRef, useState } from 'react'

import { useLanguage } from '../../language/LanguageProvider'
import { TextField } from '../../ui/TextField'
import { LONGEST_SEARCH } from './publicationAddress'

// Longer than the time between two letters, and short enough to seem immediate.
const PAUSE_MILLISECONDS = 400

interface SearchFieldProps {
  /** The search of the results on screen. */
  search: string | null
  onSearch: (search: string | null) => void
  className?: string
}

/** Draw the field. Enter searches at once, without waiting for the pause. */
export function SearchField({ search, onSearch, className }: SearchFieldProps) {
  const { say } = useLanguage()
  const appliedText = search ?? ''
  const [text, setText] = useState(appliedText)
  const lastSentText = useRef(appliedText)

  function send(): void {
    const trimmedText = text.trim()
    if (trimmedText === lastSentText.current) return
    lastSentText.current = trimmedText
    onSearch(trimmedText || null)
  }

  // `useEffectEvent` gives the timer the `send` of the last drawing: a filter chosen
  // during the pause is not lost.
  const sendAfterPause = useEffectEvent(send)
  useEffect(() => {
    const timer = setTimeout(() => sendAfterPause(), PAUSE_MILLISECONDS)
    return () => clearTimeout(timer)
  }, [text])

  // The search was changed elsewhere: "Retirer les filtres", or the "back" button. Our own
  // search is ignored here, because the user may already have typed the next letters.
  useEffect(() => {
    if (appliedText === lastSentText.current) return
    lastSentText.current = appliedText
    setText(appliedText)
  }, [appliedText])

  function handleSubmit(event: FormEvent): void {
    event.preventDefault() // The browser would load the whole page again.
    send()
  }

  return (
    <form role="search" onSubmit={handleSubmit} className={className}>
      <TextField
        type="search"
        label={say('Recherche', 'Search')}
        placeholder={say('Un mot du texte', 'A word in the text')}
        value={text}
        onChange={setText}
        maximumLength={LONGEST_SEARCH}
        icon={<Search size={18} strokeWidth={1.5} aria-hidden />}
      />
    </form>
  )
}
