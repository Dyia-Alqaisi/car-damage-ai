import { useEffect, useRef, useState } from 'react'
import type { FormEvent } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { errorKey, json } from './api'
import { usePortal } from './context'
import { ErrorMessage, LocalPreview, StatusPill } from './components'
import { useMoney } from './hooks'
import type { Claim, Status } from './types'

export function ClaimsPage() {
  const { t, session, language } = usePortal()
  const [claims, setClaims] = useState<Claim[] | null>(null)
  const [error, setError] = useState('')
  const [reload, setReload] = useState(0)
  const [filter, setFilter] = useState('')
  const money = useMoney()
  useEffect(() => {
    const controller = new AbortController()
    setError(''); setClaims(null)
    json<Claim[]>('/claims', { signal: controller.signal }).then(setClaims).catch(cause => {
      if (!controller.signal.aborted) setError(errorKey(cause))
    })
    return () => controller.abort()
  }, [reload])
  const visible = claims?.filter(claim => !filter || claim.status === filter)
  return <><div className="page-heading"><div><div className="eyebrow">{t(session?.role || 'customer')}</div>
    <h1>{t(session?.role === 'insurer' ? 'dashboard' : 'welcome')}</h1><p>{t(session?.role === 'insurer' ? 'dashboardHelp' : 'customerHelp')}</p></div>
    {session?.role === 'customer' && <Link className="button primary" to="/claims/new">+ {t('newClaim')}</Link>}</div>
    <section className="panel"><div className="toolbar"><label className="filter">{t('status')}<select value={filter} onChange={e => setFilter(e.target.value)}>
      <option value="">{t('all')}</option>{(['submitted', 'approved', 'rejected', 'expert_review'] as Status[]).map(status => <option key={status} value={status}>{t(status)}</option>)}
    </select></label><button onClick={() => setReload(value => value + 1)}>{t('refresh')}</button></div>
    <ErrorMessage code={error} />
    {error ? <button onClick={() => setReload(value => value + 1)}>{t('retry')}</button> : claims === null ? <p role="status">{t('loading')}</p> : <>
      <p className="muted" role="status">{visible?.length} {t('count')}</p>
      {!claims.length ? <div className="empty"><h2>{t('empty')}</h2><p>{t('emptyHelp')}</p></div> : !visible?.length ? <p>{t('noMatches')}</p> :
        <ul className="claim-list">{visible.map(claim => <li key={claim.id}><div><Link className="claim-link" to={`/claims/${encodeURIComponent(claim.id)}`}>
          <bdi>{claim.car.make} {claim.car.model} · {claim.car.year}</bdi><span className="sr-only"> — {t('open')} {claim.id}</span></Link>
          <p className="muted">{t('created')}: <time dateTime={claim.created_at}>{new Date(claim.created_at).toLocaleString(language === 'ar' ? 'ar-JO' : 'en-GB')}</time></p>
          <small className="mono"><bdi>{claim.id}</bdi></small></div><div className="claim-summary"><StatusPill status={claim.status} />
            <strong><bdi>{money(claim.estimate.total_low, claim.estimate.total_high)}</bdi></strong>
            {claim.estimate.prices_are_demo && <small className="demo-label">{t('demo')}</small>}</div></li>)}</ul>}
    </>}</section></>
}

export function NewClaimPage() {
  const { t } = usePortal()
  const navigate = useNavigate()
  const [files, setFiles] = useState<File[]>([])
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const [dragging, setDragging] = useState(false)
  const pending = useRef(false)
  const key = useRef<string | null>(null)
  const today = new Date()
  const todayISO = `${today.getFullYear()}-${String(today.getMonth() + 1).padStart(2, '0')}-${String(today.getDate()).padStart(2, '0')}`
  function addFiles(incoming: FileList | null) {
    if (pending.current || !incoming?.length) return
    const next = Array.from(incoming)
    if (files.length + next.length > 8 || next.some(file => !['image/jpeg', 'image/png'].includes(file.type) || file.size > 10 * 1024 * 1024 || !file.size)) {
      setError('fileError'); return
    }
    key.current = null; setError(''); setFiles(previous => [...previous, ...next])
  }
  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (pending.current) return
    if (!files.length) { setError('requiredPhoto'); return }
    const body = new FormData(event.currentTarget)
    body.set('make', String(body.get('make')).trim()); body.set('model', String(body.get('model')).trim())
    if (!body.get('make') || !body.get('model')) { setError('validation'); return }
    files.forEach(file => body.append('photos[]', file))
    key.current ??= crypto.randomUUID()
    pending.current = true; setBusy(true); setError('')
    try {
      const claim = await json<Claim>('/claims', { method: 'POST', body, headers: { 'Idempotency-Key': key.current } })
      navigate(`/claims/${encodeURIComponent(claim.id)}`)
    } catch (cause) { setError(errorKey(cause)) }
    finally { pending.current = false; setBusy(false) }
  }
  return <><Link className="back" to="/claims">{t('back')}</Link><div className="page-heading"><div><h1>{t('newClaim')}</h1><p>{t('newHelp')}</p></div></div>
    <form onSubmit={submit} onChange={() => { if (!pending.current) key.current = null }} aria-busy={busy}>
      <ErrorMessage code={error} />
      <fieldset disabled={busy} className="form-layout"><section className="panel"><h2>{t('photos')} <span className="muted">({files.length}/8)</span></h2><p id="upload-help">{t('uploadHelp')}</p>
        <div className={`dropzone ${dragging ? 'dragging' : ''}`} onDragOver={event => { event.preventDefault(); if (!busy) setDragging(true) }} onDragLeave={() => setDragging(false)}
          onDrop={event => { event.preventDefault(); setDragging(false); addFiles(event.dataTransfer.files) }}>
          <label className="file-label"><span aria-hidden="true" className="upload-icon">↑</span>{t('drop')}
            <input type="file" multiple accept="image/jpeg,image/png" aria-describedby="upload-help" onChange={event => { addFiles(event.target.files); event.target.value = '' }} /></label>
        </div>
        <label className="camera-label">{t('camera')}<input type="file" accept="image/jpeg,image/png" capture="environment" onChange={event => { addFiles(event.target.files); event.target.value = '' }} /></label>
        <div className="previews">{files.map((file, index) => <div className="preview" key={`${file.name}-${file.lastModified}-${index}`}><LocalPreview file={file} alt={`${t('photo')} ${index + 1}`} />
          <small title={file.name}>{file.name}</small><button type="button" aria-label={`${t('remove')} ${t('photo')} ${index + 1}`} onClick={() => { setFiles(files.filter((_, i) => i !== index)); key.current = null; setError('') }}>{t('remove')}</button></div>)}</div>
      </section><section className="panel"><h2>{t('details')}</h2><div className="fields">
        <label>{t('car_class')}<select name="car_class" defaultValue="economy"><option value="economy">{t('economy')}</option><option value="mid">{t('mid')}</option><option value="suv">{t('suv')}</option></select></label>
        <label>{t('make')}<input name="make" required maxLength={100} /></label><label>{t('model')}<input name="model" required maxLength={100} /></label>
        <label>{t('year')}<input name="year" type="number" required min={1900} max={today.getFullYear() + 1} step={1} inputMode="numeric" /></label>
        <label>{t('accident_date')}<input name="accident_date" type="date" required max={todayISO} /></label>
      </div><button type="submit" className="primary full">{t(busy ? 'submitting' : 'submit')}</button></section></fieldset>
      {busy && <p role="status" className="message">{t('submitting')}</p>}
    </form></>
}
