import { useEffect, useState } from 'react'
import { usePortal } from './context'
import { useMoney } from './hooks'
import { isPriced } from './format'
import type { Claim, Status } from './types'

export function EstimateTotal({ estimate, prominent = false }: { estimate: Claim['estimate']; prominent?: boolean }) {
  const { t } = usePortal()
  const money = useMoney()
  const hasPriced = estimate.lines.some(isPriced)
  const hasUnpriced = estimate.lines.some(line => !isPriced(line))
  return <div className="estimate-total"><p className={prominent ? 'total' : 'claim-total'}>
    {hasPriced ? <bdi dir="ltr">{money(estimate.total_low, estimate.total_high)}</bdi> : t('noAutomaticEstimate')}
  </p>{hasPriced && hasUnpriced && <p className="subtotal-note">{t('subtotal')}</p>}</div>
}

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
