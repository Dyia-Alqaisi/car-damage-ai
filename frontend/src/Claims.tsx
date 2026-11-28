import { useEffect, useMemo, useRef, useState } from 'react'
import type { FormEvent } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { errorKey, json, uploadClaim } from './api'
import { usePortal } from './context'
import { ErrorMessage, LocalPreview, StatusPill } from './components'
import { fill, formatDate, isPriced } from './format'
import { useMoney, useProtectedImage } from './hooks'
import { Arrow, ArrowBack, Camera, Check, Chevron, Close, Plus, ShotClose, ShotLight, ShotWhole, Upload, CarLine } from './icons'
import type { Claim } from './types'

type Filter = '' | 'submitted' | 'expert_review' | 'decided'
const matches = (claim: Claim, filter: Filter) => !filter || (filter === 'decided' ? claim.status === 'approved' || claim.status === 'rejected' : claim.status === filter)

function Thumb({ claim }: { claim: Claim }) {
  const { t } = usePortal()
  const first = claim.photos[0]
  const { url } = useProtectedImage(first?.url || '', 0, !first)
  return <div className="thumb" aria-hidden="true">{url && <img src={url} alt="" />}
    <span className="count">{claim.photos.length} {t(claim.photos.length === 1 ? 'photo1' : 'photosN')}</span></div>
}

function Amount({ claim }: { claim: Claim }) {
  const { t } = usePortal()
  const money = useMoney()
  const priced = claim.estimate.lines.some(isPriced)
  return <div className="amount">{priced ? <bdi dir="ltr">{money(claim.estimate.total_low, claim.estimate.total_high)}</bdi> : <span className="muted" style={{ fontSize: 14, fontFamily: 'var(--f-body)', fontWeight: 500 }}>{t('noEstimateShort')}</span>}
    {claim.estimate.prices_are_demo && priced && <small>{t('demoChip')}</small>}</div>
}

export function ClaimsPage() {
  const { t, session } = usePortal()
  const insurer = session?.role === 'insurer'
  const [claims, setClaims] = useState<Claim[] | null>(null)
  const [error, setError] = useState('')
  const [reload, setReload] = useState(0)
  const [filter, setFilter] = useState<Filter>('')
  const [query, setQuery] = useState('')
  const [oldest, setOldest] = useState(false)
  useEffect(() => {
    const controller = new AbortController()
    setError(''); setClaims(null)
    json<Claim[]>('/claims', { signal: controller.signal })
      .then(list => setClaims([...list].sort((a, b) => b.created_at.localeCompare(a.created_at))))
      .catch(cause => { if (!controller.signal.aborted) setError(errorKey(cause)) })
    return () => controller.abort()
  }, [reload])
  const counts = useMemo(() => ({
    '': claims?.length ?? 0, submitted: claims?.filter(c => matches(c, 'submitted')).length ?? 0,
    expert_review: claims?.filter(c => matches(c, 'expert_review')).length ?? 0, decided: claims?.filter(c => matches(c, 'decided')).length ?? 0,
  }), [claims])
  const q = query.trim().toLowerCase()
  const visible = claims?.filter(claim => matches(claim, filter) &&
    (!q || `${claim.car.make} ${claim.car.model} ${claim.car.year} ${claim.id}`.toLowerCase().includes(q)))
  if (oldest) visible?.reverse()
  const tiles: [Filter, string][] = [['submitted', 'awaiting'], ['expert_review', 'expert_review'], ['decided', 'decided'], ['', 'allClaims']]
  return <div className="page">
    <div className="page-head">
      <div><p className="eyebrow">{t(session?.role || 'customer')}</p><h1>{t(insurer ? 'queueTitle' : 'yourClaims')}</h1><p className="lead">{t(insurer ? 'queueL' : 'yourClaimsL')}</p></div>
      {!insurer && <Link className="btn primary" to="/claims/new"><Plus size={20} />{t('newClaim')}</Link>}
    </div>
    {error ? <div className="card"><ErrorMessage code={error} /><button className="btn ghost" onClick={() => setReload(v => v + 1)}>{t('retry')}</button></div>
      : claims === null ? <div className="rows" role="status" aria-label={t('loading')}>{[0, 1, 2].map(i => <div key={i} className="skeleton" />)}</div>
        : !claims.length ? <div className="card empty enter">
          <div style={{ width: 'min(360px, 80%)' }}><CarLine /></div>
          <h2>{t(insurer ? 'empty' : 'firstClaim')}</h2><p>{t(insurer ? 'emptyHelp' : 'firstClaimL')}</p>
          {!insurer && <Link className="btn primary" to="/claims/new"><Plus size={20} />{t('newClaim')}</Link>}
        </div> : <>
          <div className="stats" role="group" aria-label={t('status')}>
            {tiles.map(([key, label]) => <button type="button" key={key || 'all'} className={`stat${key === 'submitted' && counts.submitted ? ' warn' : ''}`} aria-pressed={filter === key} onClick={() => setFilter(key)}>
              <b>{counts[key]}</b><span>{t(label)}</span></button>)}
          </div>
          <div className="queue-tools">
            <input type="search" value={query} onChange={e => setQuery(e.target.value)} placeholder={t('search')} aria-label={t('search')} />
            <select value={oldest ? 'old' : 'new'} onChange={e => setOldest(e.target.value === 'old')} aria-label={t('newest')}>
              <option value="new">{t('newest')}</option><option value="old">{t('oldest')}</option></select>
          </div>
          <div className="list-tools"><span role="status">{visible?.length} {t('count')}</span>
            <button className="btn ghost sm" onClick={() => setReload(v => v + 1)}>{t('refresh')}</button></div>
          {!visible?.length ? <div className="card empty"><p>{t('noMatches')}</p></div> :
            <ul className="rows">{visible.map((claim, i) => <li key={claim.id} className="row enter" style={{ animationDelay: `${Math.min(i, 8) * 40}ms` }}>
              <Thumb claim={claim} />
              <div style={{ minWidth: 0 }}>
                <h3><Link to={`/claims/${encodeURIComponent(claim.id)}`}><bdi>{claim.car.make} {claim.car.model} · {claim.car.year}</bdi></Link></h3>
                <div className="meta"><span><time dateTime={claim.created_at}><bdi>{formatDate(claim.created_at)}</bdi></time></span><span className="mono"><bdi>{claim.id.slice(0, 8)}</bdi></span>
                  {claim.status === 'expert_review' && claim.estimate.lines.some(l => !isPriced(l)) && <span className="reason">{t('reasonUnpriced')}</span>}
                  {claim.review_signals.length > 0 && <span className="reason">{fill(t('notesN'), { n: claim.review_signals.length })}</span>}</div>
              </div>
              <div className="status-cell"><StatusPill status={claim.status} /></div>
              <div className="amount-cell"><Amount claim={claim} /><Chevron className="chev" size={20} /></div>
            </li>)}</ul>}
        </>}
  </div>
}

/* ---------------- new claim wizard ---------------- */
interface Details { car_class: string; make: string; model: string; year: string; accident_date: string }
const emptyDetails: Details = { car_class: 'economy', make: '', model: '', year: '', accident_date: '' }

function Stepper({ step }: { step: number }) {
  const { t } = usePortal()
  return <ol className="stepper" aria-label={fill(t('stepOf'), { n: step + 1 })}>
    {['st1', 'st2', 'st3'].map((k, i) => <li key={k} className={i < step ? 'done' : i === step ? 'now' : ''} aria-current={i === step ? 'step' : undefined}>{t(k)}</li>)}
  </ol>
}

function Assessing({ file, progress }: { file: File; progress: number }) {
  const { t } = usePortal()
  const uploading = progress < 1
  return <div className="assess enter">
    <div className="scanbox"><LocalPreview file={file} alt="" /><div className="grid" /><div className="sw" />
      <i className="corner c1" /><i className="corner c2" /><i className="corner c3" /><i className="corner c4" /></div>
    <div>
      <p className="eyebrow">{fill(t('stepOf'), { n: 3 })}</p>
      <h1 style={{ fontSize: 'clamp(28px,3.2vw,40px)', marginTop: 8 }}>{t('assessT')}</h1>
      <ul className="stages" aria-live="polite">
        <li className={uploading ? 'now' : 'done'}><span className="ic">{!uploading && <Check size={15} />}</span>
          <span style={{ flex: 1 }}>{t('a1')} {uploading && <small dir="ltr">{Math.round(progress * 100)}%</small>}
            {uploading && <span className="bar"><i style={{ transform: `scaleX(${progress})` }} /></span>}</span></li>
        <li className={uploading ? 'todo' : 'now'}><span className="ic" />{t('a2')}</li>
        <li className="todo"><span className="ic" />{t('a3')}</li>
      </ul>
      <p className="muted" style={{ marginTop: 18, fontSize: 14 }}>{t('assessNote')}</p>
    </div>
  </div>
}

export function NewClaimPage() {
  const { t } = usePortal()
  const navigate = useNavigate()
  const [step, setStep] = useState(0)
  const [files, setFiles] = useState<File[]>([])
  const [details, setDetails] = useState<Details>(emptyDetails)
  const [error, setError] = useState('')
  const [dragging, setDragging] = useState(false)
  const [progress, setProgress] = useState<number | null>(null)
  const key = useRef<string | null>(null)
  const heading = useRef<HTMLHeadingElement>(null)
  const today = new Date()
  const todayISO = `${today.getFullYear()}-${String(today.getMonth() + 1).padStart(2, '0')}-${String(today.getDate()).padStart(2, '0')}`
  useEffect(() => { heading.current?.focus(); window.scrollTo(0, 0) }, [step])

  function addFiles(incoming: FileList | null) {
    if (progress !== null || !incoming?.length) return
    const next = Array.from(incoming)
    if (files.length + next.length > 8 || next.some(file => !['image/jpeg', 'image/png'].includes(file.type) || file.size > 10 * 1024 * 1024 || !file.size)) {
      setError('fileError'); return
    }
    key.current = null; setError(''); setFiles(previous => [...previous, ...next])
  }
  function setField(name: keyof Details, value: string) { key.current = null; setDetails(d => ({ ...d, [name]: value })) }
  function toDetails() { if (!files.length) { setError('requiredPhoto'); return } setError(''); setStep(1) }
  function toReview(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (!details.make.trim() || !details.model.trim()) { setError('validation'); return }
    setError(''); setStep(2)
  }
  async function submit() {
    if (progress !== null) return
    const body = new FormData()
    body.set('car_class', details.car_class); body.set('make', details.make.trim()); body.set('model', details.model.trim())
    body.set('year', details.year); body.set('accident_date', details.accident_date)
    files.forEach(file => body.append('photos[]', file))
    key.current ??= crypto.randomUUID()
    setError(''); setProgress(0)
    try {
      const claim = await uploadClaim<Claim>(body, key.current, setProgress)
      navigate(`/claims/${encodeURIComponent(claim.id)}`, { state: { fresh: true } })
    } catch (cause) { setError(errorKey(cause)); setProgress(null) }
  }

  if (progress !== null) return <div className="page"><Assessing file={files[0]} progress={progress} /></div>
  return <div className="page narrow">
    <Link className="back" to="/claims"><ArrowBack size={18} />{t('back')}</Link>
    <Stepper step={step} />
    <ErrorMessage code={error} />
    {step === 0 && <section className="enter" aria-labelledby="wiz-h">
      <p className="eyebrow">{fill(t('stepOf'), { n: 1 })}</p>
      <h1 id="wiz-h" ref={heading} tabIndex={-1} style={{ fontSize: 'clamp(28px,3.2vw,40px)', marginTop: 8, outline: 'none' }}>{t('st1T')}</h1>
      <p className="muted" style={{ marginTop: 8 }}>{t('st1L')}</p>
      <div className="guides"><div className="guide"><ShotWhole />{t('g1')}</div><div className="guide"><ShotClose />{t('g2')}</div><div className="guide"><ShotLight />{t('g3')}</div></div>
      <div className={`drop${dragging ? ' dragging' : ''}`} onDragOver={e => { e.preventDefault(); setDragging(true) }} onDragLeave={() => setDragging(false)}
        onDrop={e => { e.preventDefault(); setDragging(false); addFiles(e.dataTransfer.files) }}>
        <Upload size={32} style={{ color: 'var(--teal)' }} />
        <b>{t('addPhotos')} <span className="muted" style={{ fontWeight: 500, fontSize: 15 }} dir="ltr">({files.length}/8)</span></b>
        <span className="muted" id="upload-help" style={{ fontSize: 14 }}>{t('addPhotosL')}</span>
        <div className="acts">
          <label className="btn primary filebtn"><Upload size={18} />{t('chooseFiles')}
            <input type="file" multiple accept="image/jpeg,image/png" aria-describedby="upload-help" onChange={e => { addFiles(e.target.files); e.target.value = '' }} /></label>
          <label className="btn ghost filebtn"><Camera size={18} />{t('takePhoto')}
            <input type="file" accept="image/jpeg,image/png" capture="environment" onChange={e => { addFiles(e.target.files); e.target.value = '' }} /></label>
        </div>
      </div>
      {files.length > 0 && <ul className="previews">{files.map((file, index) => <li className="preview" key={`${file.name}-${file.lastModified}-${index}`}>
        <LocalPreview file={file} alt={`${t('photo')} ${index + 1}`} /><span className="n" dir="ltr">{index + 1}</span>
        <button type="button" aria-label={`${t('remove')} ${t('photo')} ${index + 1}`} onClick={() => { setFiles(files.filter((_, i) => i !== index)); key.current = null; setError('') }}><Close size={18} /></button>
      </li>)}</ul>}
      <div className="wiz-actions"><span /><button type="button" className="btn primary" onClick={toDetails}>{t('next')}{files.length > 0 && <span dir="ltr">· {files.length}</span>}<Arrow size={18} /></button></div>
    </section>}

    {step === 1 && <form className="enter" onSubmit={toReview} aria-labelledby="wiz-h">
      <p className="eyebrow">{fill(t('stepOf'), { n: 2 })}</p>
      <h1 id="wiz-h" ref={heading} tabIndex={-1} style={{ fontSize: 'clamp(28px,3.2vw,40px)', marginTop: 8, outline: 'none' }}>{t('st2T')}</h1>
      <p className="muted" style={{ marginTop: 8, marginBottom: 20 }}>{t('st2L')}</p>
      <div className="card"><div className="fields">
        <fieldset className="wide"><legend className="field" style={{ marginBottom: 8 }}>{t('car_class')}</legend>
          <div className="choice-row">{(['economy', 'mid', 'suv'] as const).map(c => <label key={c} className="choice">
            <input type="radio" name="car_class" value={c} checked={details.car_class === c} onChange={() => setField('car_class', c)} />{t(c)}</label>)}</div></fieldset>
        <label className="field">{t('make')}<input name="make" required maxLength={100} placeholder={t('makePh')} value={details.make} onChange={e => setField('make', e.target.value)} /></label>
        <label className="field">{t('model')}<input name="model" required maxLength={100} placeholder={t('modelPh')} value={details.model} onChange={e => setField('model', e.target.value)} /></label>
        <label className="field">{t('year')}<input name="year" type="number" required min={1900} max={today.getFullYear() + 1} step={1} inputMode="numeric" dir="ltr" value={details.year} onChange={e => setField('year', e.target.value)} /></label>
        <label className="field">{t('accident_date')}<input name="accident_date" type="date" required max={todayISO} dir="ltr" value={details.accident_date} onChange={e => setField('accident_date', e.target.value)} /></label>
      </div></div>
      <div className="wiz-actions"><button type="button" className="btn ghost" onClick={() => setStep(0)}><ArrowBack size={18} />{t('prev')}</button>
        <button type="submit" className="btn primary">{t('next')}<Arrow size={18} /></button></div>
    </form>}

    {step === 2 && <section className="enter" aria-labelledby="wiz-h">
      <p className="eyebrow">{fill(t('stepOf'), { n: 3 })}</p>
      <h1 id="wiz-h" ref={heading} tabIndex={-1} style={{ fontSize: 'clamp(28px,3.2vw,40px)', marginTop: 8, outline: 'none' }}>{t('st3T')}</h1>
      <p className="muted" style={{ marginTop: 8, marginBottom: 20 }}>{t('st3L')}</p>
      <div className="summary-grid">
        <div className="card"><div className="card-head"><h2>{t('photos')} <span className="muted" dir="ltr">· {files.length}</span></h2><button className="btn ghost sm" onClick={() => setStep(0)}>{t('edit')}</button></div>
          <div className="mini-strip">{files.map((file, i) => <LocalPreview key={i} file={file} alt={`${t('photo')} ${i + 1}`} />)}</div></div>
        <div className="card"><div className="card-head"><h2>{t('vehicleDetails')}</h2><button className="btn ghost sm" onClick={() => setStep(1)}>{t('edit')}</button></div>
          <dl className="kv"><dt>{t('car_class')}</dt><dd>{t(details.car_class)}</dd><dt>{t('vehicle')}</dt><dd><bdi>{details.make} {details.model}</bdi></dd>
            <dt>{t('year')}</dt><dd><bdi>{details.year}</bdi></dd><dt>{t('accident_date')}</dt><dd><bdi>{details.accident_date}</bdi></dd></dl></div>
      </div>
      <div className="wiz-actions"><button type="button" className="btn ghost" onClick={() => setStep(1)}><ArrowBack size={18} />{t('prev')}</button>
        <button type="button" className="btn primary" onClick={submit}>{t('submit')}<Arrow size={18} /></button></div>
    </section>}
  </div>
}
