import { useEffect, useState } from 'react'
import { usePortal } from './context'
import type { Status } from './types'

export function ErrorMessage({ code }: { code: string }) {
  const { t } = usePortal()
  return code ? <div className="message error" role="alert">{t(code)}</div> : null
}
export function StatusPill({ status }: { status: Status }) {
  const { t } = usePortal()
  return <span className={`pill ${status}`}>{t(status)}</span>
}
export function LocalPreview({ file, alt }: { file: File; alt: string }) {
  const [url, setUrl] = useState('')
  useEffect(() => {
    const next = URL.createObjectURL(file)
    setUrl(next)
    return () => URL.revokeObjectURL(next)
  }, [file])
  return url ? <img src={url} alt={alt} /> : null
}
