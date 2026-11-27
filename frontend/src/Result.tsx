import { useEffect, useRef, useState } from 'react'
import type { FormEvent } from 'react'
import { Link, useParams } from 'react-router-dom'
import { errorKey, json, request } from './api'
import { usePortal } from './context'
import { ErrorMessage, EstimateTotal, StatusPill } from './components'
import { formatDate, isPriced } from './format'
import { useMoney, useProtectedImage } from './hooks'
import type { Claim, Photo, Status } from './types'

const colors: Record<string, string> = { dent: '#087c83', scratch: '#a85b00', crack: '#7950b4', glass_shatter: '#1768bb', lamp_broken: '#c03d54', tire_flat: '#52652a' }

function AssessmentWarning({ warning, hasPriced }: { warning: string; hasPriced: boolean }) {
  const { t } = usePortal()
  const key = warning.startsWith('FakeAssessor:') ? 'fakeWarning'
    : warning.startsWith('Provisional severity') ? 'provisionalWarning'
      : warning.startsWith('Repeated part labels') ? 'mergedWarning'
        : warning.startsWith('DEMO prices:') ? 'demoHelp'
          : warning.includes('damage_part_mismatch') ? 'mismatchWarning'
            : warning.includes('unpriced expert review') ? (hasPriced ? 'subtotal' : 'noAutomaticEstimate')
              : /^(Missing (labour|part) price:|No priceable repair rule:)/.test(warning) ? 'pricingWarning' : 'additionalWarning'
  return <li>{t(key)}</li>
}

function PhotoAssessment({ photo, index }: { photo: Photo; index: number }) {
  const { t, language } = usePortal()
  const [retry, setRetry] = useState(0)
  const { url, error } = useProtectedImage(photo.url, retry)
  const [imageError, setImageError] = useState(false)
  return <figure className="photo-card"><figcaption><h3>{t('photo')} {index + 1}</h3></figcaption>
    <ErrorMessage code={error || (imageError ? 'serverError' : '')} />
    {error || imageError ? <button onClick={() => { setImageError(false); setRetry(value => value + 1) }}>{t('retry')}</button> : !url ? <p role="status">{t('loading')}</p> :
      <div className="overlay-frame" style={{ aspectRatio: `${photo.width} / ${photo.height}` }}>
        <img src={url} width={photo.width} height={photo.height} alt={`${t('vehicle')} — ${t('photo')} ${index + 1}`} onError={() => setImageError(true)} />
        <svg viewBox={`0 0 ${photo.width} ${photo.height}`} role="img" aria-label={`${t('overlays')} — ${t('photo')} ${index + 1}`}>
          {photo.damages.map((damage, i) => <g key={i}><title>{`${i + 1}. ${t(damage.label)} · ${t(damage.part)} · ${t(damage.severity)}`}</title>
            <polygon points={damage.polygon.map(point => point.join(',')).join(' ')} fill={colors[damage.label] || '#555'} fillOpacity="0.18" stroke={colors[damage.label] || '#555'} strokeWidth="3" vectorEffect="non-scaling-stroke" />
            {damage.polygon[0] && <text x={damage.polygon[0][0]} y={Math.max(photo.height * 0.045, damage.polygon[0][1])} fontSize={Math.max(photo.width / 28, 16)} fontWeight="700" fill="white" stroke="#182c3c" strokeWidth={Math.max(photo.width / 500, 1)} paintOrder="stroke" direction="ltr">{i + 1}</text>}
          </g>)}
        </svg>
      </div>}
    {photo.damages.length ? <ol className="damage-list">{photo.damages.map((damage, i) => <li key={i}><span className="swatch" style={{ background: colors[damage.label] || '#555' }} />
      {t(damage.label)} · {t(damage.part)} · {t(damage.severity)} <small>({t('confidence')}: {new Intl.NumberFormat(language === 'ar' ? 'ar-JO' : 'en-JO', { numberingSystem: 'latn', style: 'percent', maximumFractionDigits: 0 }).format(damage.confidence)})</small></li>)}</ol> : <p>{t('noDamage')}</p>}
  </figure>
}

function ReviewForm({ claim, onSaved }: { claim: Claim; onSaved: (claim: Claim) => void }) {
  const { t } = usePortal()
  const [note, setNote] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [saved, setSaved] = useState(false)
  const pending = useRef(false)
  async function decide(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (pending.current) return
    const status = ((event.nativeEvent as SubmitEvent).submitter as HTMLButtonElement | null)?.value as Status | undefined
    if (!status) return
    if (!note.trim()) { setError('invalidNote'); return }
    pending.current = true; setBusy(true); setError(''); setSaved(false)
    try {
      const updated = await json<Claim>(`/claims/${encodeURIComponent(claim.id)}`, {
        method: 'PATCH', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ status, note: note.trim() }),
      })
      onSaved(updated); setSaved(true); setNote('')
    } catch (cause) { setError(errorKey(cause)) }
    finally { pending.current = false; setBusy(false) }
  }
  return <form className="panel" onSubmit={decide} aria-busy={busy}><h2>{t('review')}</h2><ErrorMessage code={error} />
    {saved && <p className="message success" role="status">{t('saved')}</p>}
    <fieldset disabled={busy}><label>{t('note')}<textarea value={note} onChange={event => { setNote(event.target.value); setSaved(false) }} required maxLength={2000} rows={3} aria-describedby="note-help" /></label>
      <p className="muted" id="note-help">{t('noteHelp')}</p><div className="actions">
        <button type="submit" name="status" value="approved" className="primary">{t('approve')}</button><button type="submit" name="status" value="rejected" className="danger">{t('reject')}</button>
        <button type="submit" name="status" value="expert_review">{t('expert')}</button></div></fieldset>
    {busy && <p role="status">{t('saving')}</p>}</form>
}

function ClaimResult({ claim, onSaved }: { claim: Claim; onSaved: (claim: Claim) => void }) {
  const { t, session } = usePortal()
  const money = useMoney()
  const [downloading, setDownloading] = useState(false)
  const [error, setError] = useState('')
  const sourceNotes = [...claim.review_signals.map(signal => signal.message), ...claim.estimate.warnings]
  async function download() {
    setDownloading(true); setError('')
    try {
      const response = await request(`/api/v1/claims/${encodeURIComponent(claim.id)}/report.pdf`)
      const url = URL.createObjectURL(await response.blob())
      const anchor = document.createElement('a')
      anchor.href = url; anchor.download = `claim-${claim.id}.pdf`
      document.body.append(anchor); anchor.click(); anchor.remove()
      window.setTimeout(() => URL.revokeObjectURL(url), 1000)
    } catch (cause) { setError(errorKey(cause)) }
    finally { setDownloading(false) }
  }
  return <><Link className="back" to="/claims">{t('back')}</Link><div className="page-heading"><div><h1>{t('assessment')}</h1><p><bdi>{claim.car.make} {claim.car.model} · {claim.car.year}</bdi></p><small className="mono"><bdi>{claim.id}</bdi></small></div><StatusPill status={claim.status} /></div>
    {claim.estimate.prices_are_demo && <aside className="demo-banner" role="note"><strong>{t('demo')}</strong><p>{t('demoHelp')}</p></aside>}
    <section className="panel summary"><div><div className="eyebrow">{t('total')}</div><EstimateTotal estimate={claim.estimate} prominent /></div>
      <div><p>{t('accident_date')}: <bdi>{formatDate(claim.car.accident_date)}</bdi></p><p>{t('car_class')}: {t(claim.car.car_class)}</p><p>{t('created')}: <time dateTime={claim.created_at}><bdi>{formatDate(claim.created_at)}</bdi></time></p>
        <button onClick={download} disabled={downloading}>{t(downloading ? 'downloading' : 'pdf')}</button></div></section><ErrorMessage code={error} />
    <section className="panel"><h2 id="estimate-heading">{t('estimate')}</h2>{!claim.estimate.lines.length ? <p>{t('noLines')}</p> :
      <div className="table-scroll estimate-table"><table aria-labelledby="estimate-heading" role="table"><thead><tr>{['part', 'damages', 'severity', 'decision', 'range'].map(key => <th key={key} scope="col">{t(key)}</th>)}</tr></thead>
        <tbody>{claim.estimate.lines.map((line, i) => <tr key={i} role="row"><th scope="row" role="rowheader" data-label={t('part')}>{t(line.part)}</th><td role="cell" data-label={t('damages')}>{line.damages.map(t).join('، ')}</td><td role="cell" data-label={t('severity')}>{t(line.severity)}</td>
          <td role="cell" data-label={t('decision')}>{line.decision === 'expert_review' ? <strong className="expert-line">{t('expert_review')}</strong> : t(line.decision)}{line.needs_expert_confirmation && <span className="pill expert_review confirmation-pill">{t('needsExpertConfirmation')}</span>}</td>
          <td role="cell" data-label={t('range')}>{!isPriced(line) || line.cost_low === null || line.cost_high === null ? <strong className="expert-line">{t('unpriced')}</strong> : <bdi>{money(line.cost_low, line.cost_high)}</bdi>}</td></tr>)}</tbody></table></div>}</section>
    <section className="panel"><h2>{t('overlays')}</h2><p>{t('overlayHelp')}</p><ul className="legend" aria-label={t('legend')}>{Object.entries(colors).map(([key, color]) => <li key={key}><span className="swatch" style={{ background: color }} />{t(key)}</li>)}</ul>
      <div className="photo-grid">{claim.photos.map((photo, i) => <PhotoAssessment key={photo.photo_id} photo={photo} index={i} />)}</div></section>
    {sourceNotes.length > 0 && <section className="panel review-notes">
      {claim.review_signals.length > 0 && <><h2>{t('reviewNotes')}</h2><p>{t('neutralNotes')}</p><ul>{claim.review_signals.map((signal, i) => <li key={i}>{t(signal.code) !== signal.code ? t(signal.code) : t('additionalWarning')}</li>)}</ul></>}
      {claim.estimate.warnings.length > 0 && <><h2>{t('warnings')}</h2><ul>{claim.estimate.warnings.map((warning, i) => <AssessmentWarning key={i} warning={warning} hasPriced={claim.estimate.lines.some(isPriced)} />)}</ul></>}
      <details><summary>{t('sourceDetails')}</summary><ul>{sourceNotes.map((note, i) => <li key={i} dir="auto">{note}</li>)}</ul></details>
    </section>}
    {session?.role === 'insurer' && <ReviewForm claim={claim} onSaved={onSaved} />}
    <details className="versions"><summary>{t('modelVersion')} / {t('pricingVersion')}</summary><p>{t('modelVersion')}: <bdi>{claim.model_version}</bdi></p><p>{t('pricingVersion')}: <bdi>{claim.pricing_version}</bdi></p></details>
  </>
}
export function ResultPage() {
  const { id } = useParams()
  const { t } = usePortal()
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
  if (error) return <div className="panel"><ErrorMessage code={error} /><button onClick={() => setReload(value => value + 1)}>{t('retry')}</button> <Link to="/claims">{t('back')}</Link></div>
  if (!claim || claim.id !== id) return <p role="status">{t('loading')}</p>
  return <ClaimResult key={claim.id} claim={claim} onSaved={setClaim} />
}
