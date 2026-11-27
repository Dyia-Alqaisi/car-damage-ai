import { useEffect, useRef, useState } from 'react'
import { Link } from 'react-router-dom'
import { usePortal } from '../context'
import { fill } from '../format'
import { Arrow, Person, Rules, Trace } from '../icons'
import './landing.css'

const reduceMotion = () => { try { return matchMedia('(prefers-reduced-motion: reduce)').matches } catch { return false } }

export default function Landing() {
  const { t, session } = usePortal()
  const root = useRef<HTMLDivElement>(null)
  const canvas = useRef<HTMLCanvasElement>(null)
  const [calm, setCalm] = useState(reduceMotion)
  const [nogl, setNogl] = useState(false)
  const query = new URLSearchParams(location.search)
  const freezeT = query.has('t') ? Number(query.get('t')) : null
  const freezeP = query.has('p') ? Number(query.get('p')) : null

  useEffect(() => {
    const el = root.current, cv = canvas.current
    if (!el || !cv) return
    let disposed = false
    let handle: { dispose(): void } | null = null
    const q = <T extends Element>(s: string) => el.querySelector(s) as T
    // if three.js cannot load (offline, blocked), show the still story after 5 s
    const timer = window.setTimeout(() => { if (!handle) { setNogl(true); setCalm(true) } }, 5000)
    import('./scene').then(({ createScene }) => {
      if (disposed) return
      try {
        handle = createScene(cv, {
          story: q('.l-story'), steps: [...el.querySelectorAll<HTMLElement>('.l-step')], bars: [...el.querySelectorAll<HTMLElement>('.l-rail b')],
          finder: q('.l-finder'), flash: q('.l-flash'), pin: q('.l-pin'), est: q('#l-estimate'), stamp: q('#l-stamp'),
          leader: q('.l-leader'), leadPath: q('.l-leader path'), line1: q('#l-line1'),
        }, { reduce: reduceMotion(), freezeT, freezeP })
      } catch { setNogl(true); setCalm(true) }
    }).catch(() => { setNogl(true); setCalm(true) })
    return () => { disposed = true; window.clearTimeout(timer); handle?.dispose() }
    // the scene reads direction and language from the document on every frame
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  // jump to the middle of a story scene (each scene is a fifth of the sticky scroll)
  function jump(i: number) {
    const story = root.current?.querySelector<HTMLElement>('.l-story')
    if (!story) return
    const top = story.offsetTop + (story.offsetHeight - innerHeight) * ((i + .3) / 5)
    window.scrollTo({ top, behavior: reduceMotion() ? 'auto' : 'smooth' })
  }
  const still = freezeT !== null
  const forced = freezeP !== null
  return <div ref={root} className={`landing${calm ? ' calm' : ''}${nogl ? ' nogl' : ''}${still ? ' still' : ''}`}>
    <canvas id="gl" ref={canvas} aria-hidden="true" />
    <div className="l-fallback" aria-hidden="true"><svg viewBox="0 0 600 230" fill="none" stroke="#7FA6A3" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round"><path d="M30 150 L30 118 Q32 104 58 100 L140 92 L205 56 Q222 46 255 44 L385 44 Q415 46 435 60 L485 92 L545 100 Q568 104 570 122 L570 150 L492 150 A42 42 0 0 0 408 150 L192 150 A42 42 0 0 0 108 150 Z" /><circle cx="150" cy="152" r="34" /><circle cx="450" cy="152" r="34" /><path d="M336 104 Q352 96 370 103 Q389 110 386 126 Q382 140 362 138 Q340 136 334 122 Z" stroke="#F2A33A" fill="rgba(242,163,58,.2)" /></svg></div>
    <div className="l-vignette" />

    <section className="l-hero" aria-labelledby="l-h1" style={forced ? { visibility: 'hidden' } : undefined}>
      <div className="wrap" style={{ width: '100%' }}><div className="l-copy">
        <p className="eyebrow">{t('hEy')}</p>
        <h1 id="l-h1"><span className="l"><span>{t('h1a')}</span></span><span className="l"><span>{t('h1b')}</span></span></h1>
        <p className="l-lead">{t('hLead')}</p>
        <div className="l-ctas">
          <a className="btn scan" href="#story">{t('c1')}</a>
          <Link className="btn ghost" to={session ? '/claims' : '/login'}>{t(session ? 'openClaims' : 'c2')}<Arrow size={18} /></Link>
        </div>
      </div></div>
      <div className="l-hud" aria-hidden="true">
        <div className="r"><span className="dot" />{t('hud1')}</div>
        <div className="r"><span className="dot a" />{t('hud2')}</div>
      </div>
      <div className="l-cue" aria-hidden="true"><i />{t('cue')}</div>
    </section>

    <section className="l-story" id="story" aria-label={t('howLabel')}>
      <div className="l-sticky" style={forced ? { position: 'fixed', inset: 0, width: '100%', height: '100%' } : undefined}>
        <div className="l-flash" />
        <div className="l-finder" aria-hidden="true"><i /><i /><i /><i /><span className="rec" dir="ltr">IMG_0419 · 4032×3024</span><span className="shot">{t('shot')}</span></div>
        <svg className="l-leader" aria-hidden="true"><path d="" /></svg>
        <div className="l-pin" aria-hidden="true"><div className="n">1</div><div className="tag"><b>{t('pinT')}</b><small>{t('pinS')}</small></div></div>
        <div className="l-steps">
          {[1, 2, 3, 4, 5].map(i => <div className="l-step" key={i}><p className="num" dir="ltr">0{i} / 05</p><h2>{t(`s${i}`)}</h2><p>{t(`s${i}d`)}</p></div>)}
        </div>
        <div className="l-rail">{[0, 1, 2, 3, 4].map(i => <button type="button" key={i} aria-label={`${fill(t('storyJump'), { n: i + 1 })}: ${t(`s${i + 1}`)}`} title={t(`s${i + 1}`)} onClick={() => jump(i)}><i><b /></i></button>)}
          <Link className="btn scan sm l-railcta" to={session ? '/claims' : '/login'}>{t(session ? 'openClaims' : 'c2')}</Link></div>
        <div className="l-card" id="l-estimate">
          <p className="lbl">{t('eL')}</p>
          <p className="amt">{t('eAmt')}</p>
          <p className="note">{t('eN')}</p>
          <div className="ln" id="l-line1"><span className="b">1</span><span>{t('e1')}</span><span>105 – 150</span></div>
          <div className="ln"><span className="b p">+</span><span>{t('e2')}</span><span>55 – 95</span></div>
          <span className="demo-chip">{t('demoChip')}</span>
        </div>
        <div className="l-card l-stamp" id="l-stamp">
          <div className="who2"><span className="av">R</span><span><b>{t('rv')}</b><br /><span className="mini">{t('rvs')}</span></span></div>
          <h3>{t('rvT')}</h3>
          <span className="ok">{t('rvOk')}</span>
          <p className="ex">{t('rvEx')}</p>
        </div>
      </div>
    </section>

    <div className="l-light" id="insurers">
      <section className="l-band"><div className="wrap">
        <div className="l-head"><p className="eyebrow">{t('fiE')}</p><h2>{t('fiT')}</h2><p>{t('fiL')}</p></div>
        <div className="l-values">
          {([[Trace, 'v1'], [Rules, 'v2'], [Person, 'v3']] as const).map(([Icon, k]) => <div className="l-value" key={k}>
            <span className="ic"><Icon size={24} style={{ color: 'var(--scan)' }} /></span><h3>{t(k)}</h3><p>{t(`${k}d`)}</p></div>)}
        </div>
        <div className="l-limits">
          <div className="l-head" style={{ marginBottom: 0 }}><p className="eyebrow">{t('limE')}</p><h2>{t('limT')}</h2></div>
          <ul><li>{t('lim1')}</li><li>{t('lim2')}</li><li>{t('lim3')}</li></ul>
        </div>
        <div className="l-cta">
          <div><h2>{t('ctaT')}</h2><p>{t('ctaL')}</p></div>
          <Link className="btn scan" to={session ? '/claims' : '/login'}>{t(session ? 'openClaims' : 'ctaB')}<Arrow size={18} /></Link>
        </div>
        <div className="l-foot"><span>{t('brand')} · {t('tagline')}</span><span>{t('footNote')}</span></div>
      </div></section>
    </div>
  </div>
}
