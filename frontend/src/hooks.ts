import { useEffect, useState } from 'react'
import { request, errorKey } from './api'
import { usePortal } from './context'

export function useMoney() {
  const { language } = usePortal()
  const formatter = new Intl.NumberFormat(language === 'ar' ? 'ar-JO' : 'en-JO', { numberingSystem: 'latn', style: 'currency', currency: 'JOD', minimumFractionDigits: 2, maximumFractionDigits: 2 })
  return (low: number, high: number) => `${formatter.format(low)} – ${formatter.format(high)}`
}
export function useProtectedImage(path: string, retry: number) {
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
    void load()
    return () => { controller.abort(); if (url) URL.revokeObjectURL(url) }
  }, [path, retry])
  return state.path === path ? state : { url: '', error: '' }
}
