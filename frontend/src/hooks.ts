import { useEffect, useState } from 'react'
import { request, errorKey } from './api'
import { usePortal } from './context'

export function useMoney() {
  const { language } = usePortal()
  // currency shown once per range: "JOD 38.00 – 95.00" / "38.00 – 95.00 د.أ"
  const n = new Intl.NumberFormat('en-JO', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
  return (low: number, high: number) => language === 'ar' ? `${n.format(low)} – ${n.format(high)} د.أ` : `JOD ${n.format(low)} – ${n.format(high)}`
}
export function useProtectedImage(path: string, retry: number, skip = false) {
  const [state, setState] = useState({ url: '', error: '', path: '' })
  useEffect(() => {
    const controller = new AbortController()
    let url = ''
    async function load() {
      try {
        const response = await request(path, { signal: controller.signal })
        const blob = await response.blob()
        if (!controller.signal.aborted) {
          url = URL.createObjectURL(blob)
          setState({ url, error: '', path })
        }
      } catch (error) {
        if (!controller.signal.aborted) setState({ url: '', error: errorKey(error), path })
      }
    }
    if (!skip) void load()
    return () => { controller.abort(); if (url) URL.revokeObjectURL(url) }
  }, [path, retry, skip])
  return state.path === path ? state : { url: '', error: '' }
}
