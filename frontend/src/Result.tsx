import { useEffect, useRef, useState } from 'react'
import type { FormEvent } from 'react'
import { Link, useLocation, useParams } from 'react-router-dom'
import { errorKey, json, request } from './api'
import { usePortal } from './context'
import { ErrorMessage, StatusPill } from './components'
import { fill, formatDate, isPriced } from './format'
import { useMoney, useProtectedImage } from './hooks'
import { ArrowBack, Chevron, Download, Expand, Layers, Replay } from './icons'
import type { Claim, Damage, Photo, Status } from './types'

/** Number each damage with its estimate line, so pin 1 on the photo is line 1 of the estimate. */
function lineFor(claim: Claim, damage: Damage): number | null {
  const lines = claim.estimate.lines
  let i = lines.findIndex(l => l.part === damage.part && l.damages.includes(damage.label))
  if (i < 0) i = lines.findIndex(l => l.part === damage.part)
  return i < 0 ? null : i
}
function centre(poly: [number, number][]) {
  let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity
  for (const [x, y] of poly) { x0 = Math.min(x0, x); y0 = Math.min(y0, y); x1 = Math.max(x1, x); y1 = Math.max(y1, y) }
  return [(x0 + x1) / 2, (y0 + y1) / 2]
}
const prefersReduced = () => { try { return matchMedia('(prefers-reduced-motion: reduce)').matches } catch { return false } }

function PhotoThumb({ photo, index, current, onPick, count }: { photo: Photo; index: number; current: boolean; onPick: () => void; count: number }) {
  const { t } = usePortal()
  const { url } = useProtectedImage(photo.url, 0)
  return <button type="button" aria-current={current} aria-label={`${t('photo')} ${index + 1}`} onClick={onPick}>
    {url && <img src={url} alt="" />}{count > 0 && <span className="dots" dir="ltr">{count}</span>}</button>
}

function Viewer({ claim, active, setActive, hot, setHover, select, revealKey, replay }: {
  claim: Claim; active: number; setActive: (i: number) => void; hot: number | null; setHover: (n: number | null) => void; select: (n: number | null) => void; revealKey: number; replay: () => void
}) {
  const { t } = usePortal()
  const photo = claim.photos[active]
  const [retry, setRetry] = useState(0)
  const { url, error } = useProtectedImage(photo.url, retry)
  const [outlines, setOutlines] = useState(true)
  const [full, setFull] = useState(false)
  useEffect(() => {
    if (!full) return
    const esc = (e: KeyboardEvent) => { if (e.key === 'Escape') setFull(false) }
    window.addEventListener('keydown', esc); return () => window.removeEventListener('keydown', esc)
  }, [full])
  // the scan reveal plays right after a new submission and on Replay; a saved result shows at once
  const [revealing, setRevealing] = useState(revealKey > 0)
  useEffect(() => {
    if (prefersReduced() || revealKey === 0) { setRevealing(false); return }
    setRevealing(true)
    const timer = window.setTimeout(() => setRevealing(false), 2600)
    return () => window.clearTimeout(timer)
  }, [revealKey, url])
  const marks = photo.damages.map((d, i) => ({ d, i, line: lineFor(claim, d), c: centre(d.polygon) }))
  return <div className={`viewer${full ? ' full' : ''}`} role={full ? 'dialog' : undefined} aria-modal={full || undefined} aria-label={full ? t('expand') : undefined}>
    <div className="viewer-top"><span>{fill(t('photoOf'), { n: active + 1, m: claim.photos.length })}</span><span className="mono"><bdi>{claim.id.slice(0, 8)}</bdi></span></div>
    {error ? <div className="photo-err"><ErrorMessage code={error} /><button className="btn ghost on-ink sm" onClick={() => setRetry(v => v + 1)}>{t('retry')}</button></div>
      : !url ? <div className="stage" style={{ aspectRatio: `${photo.width} / ${photo.height}` }} role="status" aria-label={t('loading')} />
        : <div className={`stage${revealing ? ' reveal' : ''}`} key={`${revealKey}-${active}`} style={{ aspectRatio: `${photo.width} / ${photo.height}`, ['--ar' as string]: photo.width / photo.height }}>
          <img src={url} width={photo.width} height={photo.height} alt={`${t('vehicle')} — ${t('photo')} ${active + 1}`} />
          {outlines && <svg className={`ov${hot !== null ? ' dim' : ''}`} viewBox={`0 0 ${photo.width} ${photo.height}`} role="img" aria-label={`${t('overlays')} — ${t('photo')} ${active + 1}`} preserveAspectRatio="none">
            {marks.map(({ d, i, line }) => <polygon key={i} pathLength={1} style={{ ['--i' as string]: i }} className={`shape${line === null ? ' free' : ''}${line !== null && line === hot ? ' hot' : ''}`}
              points={d.polygon.map(p => p.join(',')).join(' ')}><title>{`${line === null ? '–' : line + 1}. ${t(d.label)} · ${t(d.part)} · ${t(d.severity)}`}</title></polygon>)}
          </svg>}
          {outlines && <div className="pins">{marks.map(({ d, i, line, c }) => <button type="button" key={i} aria-pressed={line !== null && line === hot}
            aria-label={`${line === null ? t('notOnEstimate') : fill(t('lineN'), { n: line + 1 })}: ${t(d.label)} · ${t(d.part)}`}
            className={`pinb${line === null ? ' free' : ''}${line !== null && line === hot ? ' hot' : ''}`} style={{ left: `${c[0] / photo.width * 100}%`, top: `${c[1] / photo.height * 100}%`, ['--i' as string]: i }}
            onMouseEnter={() => setHover(line)} onMouseLeave={() => setHover(null)} onClick={() => select(line)} title={`${t(d.label)} · ${t(d.part)}`}>{line === null ? '–' : line + 1}</button>)}</div>}
          <div className="scanline" aria-hidden="true" />
        </div>}
    {claim.photos.length > 1 && <div className="thumbs">{claim.photos.map((p, i) => <PhotoThumb key={p.photo_id} photo={p} index={i} current={i === active} count={p.damages.length} onPick={() => setActive(i)} />)}</div>}
    <div className="viewer-foot">
      <span>{photo.damages.length ? t('pinHelp') : t('noOutlines')}</span>
      <span className="actions-row">
        <button type="button" className="btn ghost on-ink sm" aria-pressed={outlines} onClick={() => setOutlines(v => !v)}><Layers size={17} />{t('outlines')}</button>
        <button type="button" className="btn ghost on-ink sm" onClick={replay}><Replay size={17} />{t('replay')}</button>
        <button type="button" className="btn ghost on-ink sm" aria-pressed={full} onClick={() => setFull(v => !v)}><Expand size={17} />{t(full ? 'closeView' : 'expand')}</button>
      </span>
    </div>
  </div>
}

function warningKey(warning: string, hasPriced: boolean) {
  return warning.startsWith('FakeAssessor:') ? 'fakeWarning'
    : warning.startsWith('Provisional severity') ? 'provisionalWarning'
      : warning.startsWith('Repeated part labels') ? 'mergedWarning'
        : warning.startsWith('DEMO prices:') ? 'demoHelp'
          : warning.includes('damage_part_mismatch') ? 'mismatchWarning'
            : warning.includes('unpriced expert review') ? (hasPriced ? 'subtotal' : 'noAutomaticEstimate')
              : /^(Missing (labour|part) price:|No priceable repair rule:)/.test(warning) ? 'pricingWarning' : 'additionalWarning'
}

function Decision({ claim, onSaved, priced }: { claim: Claim; onSaved: (claim: Claim) => void; priced: boolean }) {
  const { t } = usePortal()
  const [choice, setChoice] = useState<Status | null>(null)
  const [note, setNote] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const pending = useRef(false)
  async function decide(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (pending.current) return
    if (!choice) { setError('pickDecision'); return }
    if (!note.trim()) { setError('invalidNote'); return }
    pending.current = true; setBusy(true); setError('')
    try {
      const updated = await json<Claim>(`/claims/${encodeURIComponent(claim.id)}`, {
        method: 'PATCH', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ status: choice, note: note.trim() }),
      })
      onSaved(updated); setNote('')
    } catch (cause) { setError(errorKey(cause)) }
    finally { pending.current = false; setBusy(false) }
  }
  const options: [Status, string, string, string][] = [['approved', 'approve', priced ? 'approveD' : 'approveNoPrice', 'recApprove'], ['rejected', 'reject', 'rejectD', 'recReject'], ['expert_review', 'expert', 'expertD', 'recExpert']]
  return <form className="card decision" onSubmit={decide} aria-busy={busy}>
    <h2>{t('decisionT')}</h2><p className="muted" style={{ fontSize: 14, marginTop: 4 }}>{t('decisionL')}</p>
    <ErrorMessage code={error} />
    <fieldset disabled={busy}><legend className="sr-only">{t('decision')}</legend>
      <div className="choice-row">{options.map(([value, label, help]) => <label key={value} className={`choice ${value}`}>
        <input type="radio" name="decision" value={value} checked={choice === value} onChange={() => setChoice(value)} />{t(label)}<small>{t(help)}</small></label>)}</div>
      <label className="field">{t('note')}<textarea value={note} onChange={e => setNote(e.target.value)} required maxLength={2000} rows={3} aria-describedby="note-help" /></label>
      <p className="muted" id="note-help" style={{ fontSize: 13, marginTop: 6 }}>{t('noteHelp')}</p>
      <button type="submit" className={`btn full ${choice === 'rejected' ? 'danger' : 'primary'}`} style={{ marginTop: 14 }}>
        {busy && <span className="spinner" aria-hidden="true" />}{t(busy ? 'saving' : options.find(o => o[0] === choice)?.[3] ?? 'recDecision')}</button>
    </fieldset>
  </form>
}

function ClaimResult({ claim, onSaved, fresh }: { claim: Claim; onSaved: (claim: Claim) => void; fresh: boolean }) {
  const { t, session } = usePortal()
  const money = useMoney()
  const [active, setActive] = useState(0)
  const [hover, setHover] = useState<number | null>(null)
  const [selected, setSelected] = useState<number | null>(null)
  const hot = hover ?? selected
  const [revealKey, setRevealKey] = useState(fresh ? 1 : 0)
  const [downloading, setDownloading] = useState(false)
  const [error, setError] = useState('')
  const [justSaved, setJustSaved] = useState(false)
  const lines = claim.estimate.lines
  const pricedCount = lines.filter(isPriced).length
  const hasPriced = pricedCount > 0
  const decided = claim.status === 'approved' || claim.status === 'rejected'
  const insurer = session?.role === 'insurer'
  // the total card already explains unpriced work and demo prices, so those notes are not repeated
  const shown = new Set(['noAutomaticEstimate', 'subtotal', 'demoHelp'])
  const notes = [
    ...claim.review_signals.map(s => t(s.code) !== s.code ? t(s.code) : t('additionalWarning')),
    ...claim.estimate.warnings.map(w => warningKey(w, hasPriced)).filter(k => !shown.has(k)).map(k => t(k)),
  ].filter((v, i, a) => a.indexOf(v) === i)
  const sourceNotes = [...claim.review_signals.map(s => s.message), ...claim.estimate.warnings]
  function select(i: number | null) {
    const next = i === selected ? null : i
    setSelected(next)
    if (next === null) return
    const photo = claim.photos.findIndex(p => p.damages.some(d => lineFor(claim, d) === next))
    if (photo >= 0 && photo !== active) setActive(photo)
    window.setTimeout(() => document.getElementById(`line-${next}`)?.scrollIntoView({ block: 'nearest', behavior: prefersReduced() ? 'auto' : 'smooth' }), 50)
  }
  async function download() {
    setDownloading(true); setError('')
    try {
      const response = await request(`/api/v1/claims/${encodeURIComponent(claim.id)}/report.pdf`)
      const url = URL.createObjectURL(await response.blob())
      const anchor = document.createElement('a')
      anchor.href = url; anchor.download = `muayin-claim-${claim.id}.pdf`
      document.body.append(anchor); anchor.click(); anchor.remove()
      window.setTimeout(() => URL.revokeObjectURL(url), 1000)
    } catch (cause) { setError(errorKey(cause)) }
    finally { setDownloading(false) }
  }
  const nextStep = decided ? '' : claim.status === 'expert_review' ? 'expertL' : insurer ? 'insurerL' : 'awaitingL'
  return <div className="page">
    <Link className="back" to="/claims"><ArrowBack size={18} />{t('back')}</Link>
    <div className="page-head" style={{ marginTop: 6 }}>
      <div><p className="eyebrow">{t('claimRef')} · <bdi className="mono" style={{ letterSpacing: 0 }}>{claim.id.slice(0, 8)}</bdi></p>
        <h1><bdi>{claim.car.make} {claim.car.model}</bdi> <span className="muted" style={{ fontWeight: 500 }}><bdi>{claim.car.year}</bdi></span></h1>
        <p className="lead">{t(claim.car.car_class)} · {t('accident_date')}: <bdi>{formatDate(claim.car.accident_date)}</bdi></p></div>
      <StatusPill status={claim.status} />
    </div>
    <div className="result">
      <div className="summary">
        <ol className="timeline" aria-label={t('status')}>
          <li className="done">{t('tlSubmitted')}<small><bdi>{formatDate(claim.created_at)}</bdi></small></li>
          <li className="done">{t('tlAssessed')}<small>{fill(t('nFound'), { n: claim.photos.reduce((n, p) => n + p.damages.length, 0) })}</small></li>
          <li className={decided ? 'done' : 'now'}>{t('tlDecision')}<small>{decided || claim.status === 'expert_review' ? t(claim.status) : t('tlPending')}</small></li>
        </ol>
        <div className="total">
          <div className="lbl"><span>{t('total')}</span>{claim.estimate.prices_are_demo && <span className="demo-chip">{t('demoChip')}</span>}</div>
          {hasPriced ? <p className="amt"><bdi dir="ltr">{money(claim.estimate.total_low, claim.estimate.total_high)}</bdi></p> : <p className="amt none">{t('noEstimateShort')}</p>}
          {lines.length > 0 && <p className="sub">{fill(t('pricedOf'), { n: pricedCount, m: lines.length })}{!decided && ` · ${t('eN')}`}</p>}
          {claim.estimate.prices_are_demo && hasPriced && <p className="help">{t('demoHelp')}</p>}
        </div>
        {nextStep && <div className="message next" role="note"><b>{t('nextStep')}</b> {t(nextStep)}</div>}
        {decided && <div className={`stamp ${claim.status}`} key={claim.status} role="status">
          <p className="muted" style={{ fontSize: 13 }}>{t('reviewedBy')}</p>
          <span className="ok">{t(claim.status)}</span>
          {justSaved && <p style={{ marginTop: 10, fontWeight: 600, color: 'var(--teal-d)' }}>{t('recorded')}</p>}
        </div>}
      </div>
      <div className="viewer-wrap"><Viewer claim={claim} active={active} setActive={i => { setActive(i); setSelected(null) }} hot={hot} setHover={setHover} select={select} revealKey={revealKey} replay={() => setRevealKey(k => k + 1)} /></div>
      <div className="side">
        <section className="card" aria-labelledby="found-h">
          <h2 id="found-h">{t('found')}</h2>
          <p className="muted" style={{ fontSize: 13, marginTop: 2 }}>{t('pinHelp')}</p>
          {!lines.length ? <p className="muted" style={{ marginTop: 8 }}>{t('noLines')}</p> : <ul className="lines">
            {lines.map((line, i) => {
              const priced = isPriced(line) && line.cost_low !== null && line.cost_high !== null
              return <li key={i} id={`line-${i}`}>
                <button type="button" className={`line${hot === i ? ' hot' : ''}`} aria-pressed={selected === i}
                  onMouseEnter={() => setHover(i)} onMouseLeave={() => setHover(null)} onClick={() => select(i)}>
                  <span className="n" dir="ltr">{i + 1}</span>
                  <span><b>{t(line.part)} · {line.damages.map(t).join('، ')}</b>
                    <small>{t('severity')}: {line.severity === 'n/a' ? t('sevUnknown') : t(line.severity)}</small>
                    <small>{t('action')}: {priced ? t(line.decision) : t('assessorChecks')}</small>
                    {line.needs_expert_confirmation && <span className="flag">{t('needsExpertConfirmation')}</span>}</span>
                  {priced ? <span className="price"><bdi dir="ltr">{money(line.cost_low!, line.cost_high!)}</bdi></span> : <span className="price x">{t('notPriced')}</span>}
                </button></li>
            })}
          </ul>}
        </section>
        {notes.length > 0 && <section className="card">
          <h2>{t('warnings')}</h2>
          {claim.review_signals.length > 0 && <p className="muted" style={{ fontSize: 13, marginTop: 4 }}>{t('neutralNotes')}</p>}
          <ul className="notes">{notes.map((n, i) => <li key={i}>{n}</li>)}</ul>
          <details><summary>{t('sourceDetails')}</summary><ul className="src">{sourceNotes.map((n, i) => <li key={i} dir="auto">{n}</li>)}</ul></details>
        </section>}
        {insurer && !decided && <Decision claim={claim} priced={hasPriced} onSaved={updated => { onSaved(updated); setJustSaved(true) }} />}
        <ErrorMessage code={error} />
        <div className="actions-row">
          <button className="btn ghost" onClick={download} disabled={downloading}>{downloading ? <span className="spinner" aria-hidden="true" /> : <Download size={18} />}{t(downloading ? 'downloading' : 'pdf')}</button>
        </div>
        <details className="versions"><summary>{t('moreInfo')}<Chevron size={16} /></summary>
          <p>{t('modelVersion')}: <bdi>{claim.model_version}</bdi></p><p>{t('pricingVersion')}: <bdi>{claim.pricing_version}</bdi></p></details>
      </div>
    </div>
  </div>
}

export function ResultPage() {
  const { id } = useParams()
  const { t } = usePortal()
  const location = useLocation()
  const fresh = Boolean((location.state as { fresh?: boolean } | null)?.fresh)
  const [claim, setClaim] = useState<Claim | null>(null)
  const [error, setError] = useState('')
  const [reload, setReload] = useState(0)
  useEffect(() => {
    const controller = new AbortController()
    setClaim(null); setError('')
    json<Claim>(`/claims/${encodeURIComponent(id || '')}`, { signal: controller.signal }).then(setClaim).catch(cause => {
      if (!controller.signal.aborted) setError(errorKey(cause))
    })
    return () => controller.abort()
  }, [id, reload])
  if (error) return <div className="page narrow"><div className="card"><ErrorMessage code={error} /><div className="actions-row">
    <button className="btn primary" onClick={() => setReload(v => v + 1)}>{t('retry')}</button><Link className="btn ghost" to="/claims">{t('back')}</Link></div></div></div>
  if (!claim || claim.id !== id) return <div className="page"><div className="result"><div className="skeleton" style={{ height: 420, borderRadius: 24 }} /><div className="skeleton" style={{ height: 420 }} /></div><span className="sr-only" role="status">{t('loading')}</span></div>
  return <ClaimResult key={claim.id} claim={claim} onSaved={setClaim} fresh={fresh} />
}
