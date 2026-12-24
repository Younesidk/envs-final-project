/** Downloads the paper form of the brief: the PDF file written by the API. */

import { useMutation } from '@tanstack/react-query'
import { Download } from 'lucide-react'

import { getBriefPdf } from '../../api/client'
import { useLanguage } from '../../language/LanguageProvider'
import { Button } from '../../ui/Button'
import { ErrorMessage } from '../../ui/ErrorMessage'
import { saveFile } from '../../ui/saveFile'

/**
 * Draw the button, and the error under it if the file does not come.
 *
 * The file is always in French, whatever the language of the app: the button says it in
 * English, and the name of the file stays French.
 */
export function PdfDownload({ briefId }: { briefId: number }) {
  const { say } = useLanguage()
  const download = useMutation({
    mutationFn: () => getBriefPdf(briefId),
    onSuccess: (pdf) => saveFile(pdf, `note-de-synthese-${briefId}.pdf`),
  })

  return (
    <div className="space-y-2">
      <Button
        onClick={() => download.mutate()}
        isBusy={download.isPending}
        busyLabel={say('Préparation du PDF…', 'Preparing PDF…')}
        icon={<Download size={18} strokeWidth={1.5} aria-hidden />}
      >
        {say('Télécharger le PDF', 'Download PDF (in French)')}
      </Button>
      {download.error && (
        <ErrorMessage
          error={download.error}
          failedAction={say("Le PDF n'est pas téléchargé.", "Couldn't download the PDF.")}
        />
      )}
    </div>
  )
}
