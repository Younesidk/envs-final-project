/** A command to type in a terminal, with a button that copies it. */

import { Check, Copy } from 'lucide-react'
import { useState } from 'react'

import { useLanguage } from '../language/LanguageProvider'
import { joinClasses } from './joinClasses'

/** Show the command. It can also be selected by hand if the copy is refused. */
export function CommandLine({ command }: { command: string }) {
  const { say } = useLanguage()
  const [isCopied, setIsCopied] = useState(false)
  const Icon = isCopied ? Check : Copy

  async function copyCommand(): Promise<void> {
    try {
      await navigator.clipboard.writeText(command)
      setIsCopied(true)
    } catch {
      // The browser refused: saying "copied" would be a lie, so the button does not change.
    }
  }

  return (
    <div className="flex items-stretch rounded-control border border-line-strong bg-surface">
      {/* On a phone it takes two lines, cut at a space: every letter stays visible. */}
      <code className="min-w-0 flex-1 px-3 py-2 font-mono text-caption leading-6 wrap-anywhere">
        {command}
      </code>
      <button
        type="button"
        onClick={copyCommand}
        className={joinClasses(
          'flex items-center gap-2 rounded-r-control border-l border-line-strong px-3',
          'text-caption font-medium transition-colors hover:bg-raised',
        )}
      >
        <Icon size={18} strokeWidth={1.5} aria-hidden />
        <span aria-live="polite">
          {isCopied ? say('Copiée', 'Copied') : say('Copier', 'Copy')}
        </span>
      </button>
    </div>
  )
}
