/** An address or an error message, in the letters of a terminal: it can be copied as it is. */

interface TechnicalDetailProps {
  /** Says what it is: "Adresse demandée". */
  label: string
  children: string
}

/** Draw the label and the text. */
export function TechnicalDetail({ label, children }: TechnicalDetailProps) {
  return (
    <div className="mb-6 max-w-prose space-y-1">
      <p className="text-caption text-ink-muted">{label}</p>
      <p className="font-mono wrap-anywhere">{children}</p>
    </div>
  )
}
