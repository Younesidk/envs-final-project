/** Joins Tailwind classes, and leaves out the ones whose condition is false. */

/** `joinClasses('p-2', isOpen && 'bg-raised')` gives "p-2 bg-raised" or "p-2". */
export function joinClasses(...classes: (string | false | null | undefined)[]): string {
  return classes.filter(Boolean).join(' ')
}
