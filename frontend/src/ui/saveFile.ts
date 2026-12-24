/** Gives a file to the user, in the downloads folder of the browser. */

/** Download the content under this name. Used for the PDF of a brief and for the tables. */
export function saveFile(content: Blob, fileName: string): void {
  const address = URL.createObjectURL(content)
  const link = document.createElement('a')
  link.href = address
  link.download = fileName
  link.click()
  // The browser has started to save. Without this line, it would keep the file in memory.
  URL.revokeObjectURL(address)
}
