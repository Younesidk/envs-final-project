/** Measures an element, so that a drawing can fill the width that it really has. */

import { useCallback, useState } from 'react'

// Used before the first measure, and in the tests, where nothing has a real size.
const WIDTH_BEFORE_MEASURE = 640

/**
 * Return a `ref` to put on the element, and its width in pixels.
 *
 * Example:
 *
 *     const [areaRef, areaWidth] = useElementWidth()
 *     <div ref={areaRef}><svg width={areaWidth} /></div>
 */
export function useElementWidth() {
  const [width, setWidth] = useState(WIDTH_BEFORE_MEASURE)

  // React calls this function when the element appears, and its result when it leaves.
  const measure = useCallback((element: HTMLElement | null) => {
    if (element === null) return
    const saveWidth = () => {
      // A hidden element has a width of 0: keep the last useful measure.
      if (element.clientWidth > 0) setWidth(element.clientWidth)
    }
    saveWidth()
    const observer = new ResizeObserver(saveWidth)
    observer.observe(element)
    return () => observer.disconnect()
  }, [])

  return [measure, width] as const
}
