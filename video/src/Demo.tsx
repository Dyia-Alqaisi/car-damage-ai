import React from 'react'
import { AbsoluteFill, Audio, Img, Sequence, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from 'remotion'
import { C, arabic, body, display, ease, mono } from './theme'
import { FORD, VW, centre, jod, lineFor, name } from './data'
import { BrowserShot, Chip, EvidencePhoto, Ink, Kinetic, Mark, ScanSweep, fade, kf } from './components'

export const T = { hook: 0, bridge: 150, cust: 240, evid: 510, twist: 1080, why: 1500, ins: 1860, ar: 2460, ask: 2820, end: 3240, total: 3450 }

const Shade: React.FC<{ from?: string; h?: string }> = ({ from = 'bottom', h = '55%' }) =>
  <AbsoluteFill style={{ background: `linear-gradient(to ${from === 'bottom' ? 'top' : 'right'}, rgba(7,20,23,.92), rgba(7,20,23,.55) 40%, transparent ${h})` }} />
const Tag: React.FC<{ children: React.ReactNode; style?: React.CSSProperties }> = ({ children, style }) =>
  <div style={{ fontFamily: mono, fontSize: 22, letterSpacing: '.14em', textTransform: 'uppercase', color: C.scan, ...style }}>{children}</div>

/* 1 · Hook: a real crash photo, real outlines within a second */
function Hook() {
  const f = useCurrentFrame()
  const z = 1 + 0.07 * ease(f / 150)
  return <AbsoluteFill style={{ background: C.ink }}>
    <AbsoluteFill style={{ transform: `scale(${z})`, transformOrigin: '52% 45%' }}>
      <EvidencePhoto claim={FORD} index={0} src="photos/ford1.jpg" drawAt={10} pinAt={14} stagger={9} />
      {(() => { const c = centre(FORD.photos[0].damages[0].polygon), sx = c[0] * 2.4, sy = c[1] * 2.4 - 180
        return <div style={{ position: 'absolute', left: sx + 64, top: sy - 34, opacity: fade(f, 26, 999, 8), transform: `translateX(${(1 - ease(Math.min(1, Math.max(0, (f - 26) / 12)))) * -20}px)` }}>
          <Chip color={C.ink} bg={C.amber} style={{ fontSize: 30, padding: '10px 20px' }}>Windshield · shattered glass</Chip></div> })()}
    </AbsoluteFill>
    <ScanSweep a={0} b={26} />
    <Shade />
    <AbsoluteFill style={{ background: 'linear-gradient(to bottom, rgba(7,20,23,.75), transparent 22%)' }} />
    <div style={{ position: 'absolute', left: 110, top: 80, opacity: fade(f, 4, 999) }}><Tag>2018 Ford Fusion · real auction photo</Tag></div>
    <div style={{ position: 'absolute', left: 110, bottom: 160, height: 110, width: 1500 }}>
      <div style={{ position: 'absolute', bottom: 0 }}><Kinetic text="A real crash photo." at={4} out={58} size={92} /></div>
      <div style={{ position: 'absolute', bottom: 0 }}><Kinetic text="Visible damage detected." at={62} size={92} color={C.ivory} /></div>
    </div>
    <div style={{ position: 'absolute', left: 112, bottom: 92, fontFamily: body, fontSize: 26, color: C.onink, opacity: fade(f, 70, 999) }}>
      Outlines and numbers are the model's real output · visible surface damage only</div>
  </AbsoluteFill>
}

/* 2 · Brand bridge (3 s): the scan leaves the photo into the abstract brand car */
function Bridge() {
  const f = useCurrentFrame()
  const wipe = interpolate(f, [0, 18], [0, 1], { extrapolateRight: 'clamp', easing: ease })
  const idx = Math.min(95, f + 10)
  return <AbsoluteFill style={{ background: C.ink }}>
    <AbsoluteFill style={{ transform: 'scale(1.55)', transformOrigin: '80% 50%' }}>
      <Img src={staticFile(`landing/f${String(idx).padStart(3, '0')}.png`)} style={{ width: 1920, height: 1080 }} />
    </AbsoluteFill>
    <AbsoluteFill style={{ background: 'linear-gradient(90deg, #071417 0%, #071417 30%, rgba(7,20,23,.6) 48%, transparent 62%)' }} />
    <AbsoluteFill style={{ clipPath: `inset(0 0 0 ${wipe * 100}%)` }}>
      <EvidencePhoto claim={FORD} index={0} src="photos/ford1.jpg" drawAt={-200} />
    </AbsoluteFill>
    {wipe < 1 && <div style={{ position: 'absolute', top: 0, bottom: 0, left: wipe * 1920 - 2, width: 4, background: C.scan, boxShadow: `0 0 30px 8px ${C.scan}` }} />}
    <div style={{ position: 'absolute', left: 110, top: 380, display: 'flex', flexDirection: 'column', gap: 26, opacity: fade(f, 16, 999, 12) }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: 26 }}><Mark size={96} />
        <div style={{ fontFamily: display, fontWeight: 600, fontSize: 96, color: C.ivory, letterSpacing: '-0.02em' }}>Mu'ayin <span style={{ fontFamily: arabic, color: C.scan }}>· مُعاين</span></div></div>
      <Kinetic text="A first look at vehicle damage." at={24} size={44} weight={500} color={C.onink} font={body} />
    </div>
    <div style={{ position: 'absolute', right: 60, bottom: 40, fontFamily: mono, fontSize: 20, color: C.onink, opacity: fade(f, 20, 999) * .8 }}>Brand visualization</div>
  </AbsoluteFill>
}

/* 3 · Customer: three purposeful cuts */
function Steps({ on }: { on: number }) {
  return <div style={{ position: 'absolute', top: 44, left: 0, right: 0, display: 'flex', justifyContent: 'center', gap: 14 }}>
    {['Photos', 'Car', 'Submit'].map((s, i) => <div key={s} style={{ fontFamily: body, fontWeight: 600, fontSize: 26, padding: '10px 22px', borderRadius: 999,
      color: i === on ? C.ink : C.onink, background: i === on ? C.scan : 'rgba(14,36,40,.9)', boxShadow: 'inset 0 0 0 1px rgba(169,194,192,.2)' }}>{i + 1} · {s}</div>)}
  </div>
}
function Customer() {
  return <Ink>
    <div style={{ position: 'absolute', right: 40, top: 14, fontFamily: mono, fontSize: 18, color: C.onink, opacity: .8 }}>Recorded app states · simulated cursor</div>
    <Sequence durationInFrames={90}><Steps on={0} />
      <BrowserShot src="shots/c2_photos.png" width={1640} top={120} cam={[{ f: 0, x: 960, y: 520, z: 1.3 }, { f: 22, x: 960, y: 520, z: 1.3 }, { f: 55, x: 900, y: 640, z: 1.6 }]}
        cursor={[{ f: 0, x: 1500, y: 900 }, { f: 40, x: 760, y: 760 }, { f: 62, x: 1280, y: 880 }, { f: 72, x: 1280, y: 880, click: true }]} /></Sequence>
    <Sequence from={90} durationInFrames={90}><Steps on={1} />
      <BrowserShot src="shots/c3_vehicle.png" width={1640} top={120} enter={-30} cam={[{ f: 0, x: 960, y: 520, z: 1.45 }, { f: 20, x: 960, y: 520, z: 1.6 }]}
        cursor={[{ f: 0, x: 900, y: 450 }, { f: 30, x: 820, y: 450 }, { f: 60, x: 1236, y: 750 }, { f: 70, x: 1236, y: 750, click: true }]} /></Sequence>
    <Sequence from={180} durationInFrames={90}><Steps on={2} />
      <BrowserShot src="shots/c5_assessing.png" width={1640} top={120} enter={-30} label="waits shortened" cam={[{ f: 0, x: 900, y: 460, z: 1.2 }, { f: 24, x: 900, y: 460, z: 1.35 }]} /></Sequence>
  </Ink>
}

/* 4 · Evidence: pin N on the photo = line N of the estimate */
function Evidence() {
  const f = useCurrentFrame()
  const lines = FORD.estimate.lines
  const hot = f >= 330 && f < 450 ? 1 : f >= 190 && f < 330 ? 0 : null
  const PX = 90, PY = 150, PW = 1040, PHh = 780 // photo box
  const photo = FORD.photos[0]
  const pinOf = (li: number) => { const d = photo.damages.find(dd => lineFor(FORD, dd) === li); return d ? centre(d.polygon) : null }
  const lineY = (i: number) => 330 + i * 150
  const leader = (li: number, start: number) => {
    const c = pinOf(li); if (!c || f < start) return null
    const sx = PX + c[0] / photo.width * PW, sy = PY + c[1] / photo.height * PHh, tx = 1230, ty = lineY(li) + 55
    const t = ease(Math.min(1, (f - start) / 18))
    return <path d={`M${sx} ${sy} C ${(sx + tx) / 2} ${sy}, ${(sx + tx) / 2} ${ty}, ${tx} ${ty}`} fill="none" stroke={C.amber} strokeWidth={3}
      strokeDasharray="8 8" pathLength={1} style={{ strokeDasharray: 1, strokeDashoffset: 1 - t }} />
  }
  return <Ink>
    <Sequence durationInFrames={150}>
      <BrowserShot src="shots/c6_result.png" width={1560} cam={[{ f: 0, x: 960, y: 540, z: 1 }, { f: 30, x: 960, y: 540, z: 1 }, { f: 80, x: 1250, y: 470, z: 1.9 }, { f: 125, x: 1250, y: 470, z: 1.9 }, { f: 150, x: 1100, y: 600, z: 1.2 }]} />
      <div style={{ position: 'absolute', left: 0, right: 0, bottom: 34, textAlign: 'center' }}><Kinetic text="A repair estimate in dinars — clearly marked as demo prices." at={70} size={40} weight={500} font={body} /></div>
    </Sequence>
    <Sequence from={150} durationInFrames={420}>
      <EvidenceBoard />
    </Sequence>
  </Ink>

  function EvidenceBoard() {
    const g = useCurrentFrame() + 150
    const local = g - 150
    const h = g >= 330 && g < 450 ? 1 : g >= 190 && g < 330 ? 0 : null
    return <AbsoluteFill>
      <div style={{ position: 'absolute', left: PX, top: PY, width: PW, height: PHh, borderRadius: 22, overflow: 'hidden', boxShadow: '0 30px 90px -30px rgba(0,0,0,.8)', opacity: ease(Math.min(1, local / 12)) }}>
        <EvidencePhoto claim={FORD} index={0} src="photos/ford1.jpg" fit="meet" drawAt={-100} hot={h} dim={h !== null} />
      </div>
      <div style={{ position: 'absolute', left: 1230, top: 150, width: 600 }}>
        <div style={{ background: C.ink2, borderRadius: 22, padding: '22px 26px', boxShadow: 'inset 0 0 0 1px rgba(169,194,192,.18)', opacity: ease(Math.min(1, local / 14)) }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <span style={{ fontFamily: body, color: C.onink, fontSize: 22 }}>Estimated total · 4 of 4 priced</span><Chip style={{ fontSize: 17 }}>DEMO prices</Chip></div>
          <div style={{ fontFamily: display, fontWeight: 600, color: C.ivory, fontSize: 54, marginTop: 6 }}>{jod(FORD.estimate.total_low, FORD.estimate.total_high)}</div>
        </div>
        {lines.map((l, i) => {
          const isHot = h === i
          const s = spring({ frame: local - 6 - i * 5, fps: 30, config: { damping: 16 } })
          return <div key={i} style={{ position: 'absolute', top: lineY(i) - 150, left: 0, width: 600, height: 120, borderRadius: 18, padding: '0 22px', display: 'grid', gridTemplateColumns: '54px 1fr auto', alignItems: 'center', gap: 16,
            background: isHot ? '#FFF7EA' : C.paper, boxShadow: isHot ? `0 0 0 4px ${C.amber}` : '0 0 0 1px #E9E6DF', opacity: s * (h !== null && !isHot ? 0.55 : 1), transform: `translateX(${(1 - s) * 40}px) scale(${isHot ? 1.03 : 1})` }}>
            <span style={{ width: 50, height: 50, borderRadius: '50%', background: C.amber, color: C.ink, fontFamily: body, fontWeight: 700, fontSize: 26, display: 'grid', placeItems: 'center' }}>{i + 1}</span>
            <span style={{ fontFamily: body, color: C.ink }}><b style={{ fontSize: 27, fontWeight: 600 }}>{name(l.part)} · {l.damages.map(name).join(', ')}</b>
              <span style={{ display: 'block', fontSize: 21, color: C.muted, marginTop: 4 }}>Action: {name(l.decision)}</span></span>
            <span style={{ fontFamily: mono, fontSize: 22, color: C.ink }}>{jod(l.cost_low ?? 0, l.cost_high ?? 0)}</span>
          </div>
        })}
      </div>
      <svg width={1920} height={1080} style={{ position: 'absolute', inset: 0 }}>{g < 330 && leader(0, 196)}{g >= 330 && g < 450 && leader(1, 336)}</svg>
      {/* cursor clicks pin 1 then pin 2 */}
      <PinCursor g={g} />
      <div style={{ position: 'absolute', left: PX, top: 958 }}>
        <Kinetic text="This finding." at={40} out={175} size={50} />
        <div style={{ position: 'absolute', top: 0, left: 340 }}><Kinetic text="This line." at={62} out={175} size={50} color={C.amber} /></div>
        <div style={{ position: 'absolute', top: 0 }}><Kinetic text="Every number on the photo is a line on the estimate." at={310} size={46} weight={500} /></div>
      </div>
    </AbsoluteFill>
  }
  function PinCursor({ g }: { g: number }) {
    const p1 = pinOf(0), p2 = pinOf(1)
    if (!p1 || !p2 || g > 450) return null
    const X = (c: readonly [number, number]) => PX + c[0] / photo.width * PW, Y = (c: readonly [number, number]) => PY + c[1] / photo.height * PHh
    const x = kf(g, [[150, 1300], [180, X(p1) + 6], [300, X(p1) + 6], [325, X(p2) + 6]]), y = kf(g, [[150, 900], [180, Y(p1) + 8], [300, Y(p1) + 8], [325, Y(p2) + 8]])
    const click = [186, 330].map(c => g - c).find(d => d >= 0 && d < 18)
    return <>
      {click !== undefined && <div style={{ position: 'absolute', left: x - 46, top: y - 46, width: 92, height: 92, borderRadius: '50%', border: `3px solid ${C.scan}`, transform: `scale(${0.3 + click / 18 * 1.1})`, opacity: 1 - click / 18 }} />}
      <svg width={40} height={46} viewBox="0 0 24 28" style={{ position: 'absolute', left: x - 4, top: y - 3, filter: 'drop-shadow(0 3px 6px rgba(0,0,0,.5))' }}>
        <path d="M3 2 L3 22 L8.5 17 L12 25 L15.5 23.5 L12 16 L19.5 16 Z" fill="#fff" stroke="#071417" strokeWidth="1.6" strokeLinejoin="round" /></svg>
    </>
  }
}

/* 5 · The twist: a real hit, a real miss, a real false alarm */
function Twist() {
  const f = useCurrentFrame()
  const vw2 = VW.photos[1]
  const push = kf(f, [[150, 1], [200, 1], [270, 1.9], [328, 1.9], [352, 1]])
  const silent = f >= 270 && f < 340
  return <AbsoluteFill style={{ background: C.ink }}>
    <Sequence durationInFrames={150}>
      <AbsoluteFill style={{ transform: `scale(${1 + 0.05 * ease(f / 150)})` }}><EvidencePhoto claim={VW} index={0} src="photos/vw1.jpg" drawAt={22} pinAt={14} /></AbsoluteFill>
      <ScanSweep a={2} b={24} />
      <Shade />
      <AbsoluteFill style={{ background: 'linear-gradient(to bottom, rgba(7,20,23,.75), transparent 22%)' }} />
      <div style={{ position: 'absolute', left: 110, top: 80 }}><Tag>Second real case · 2024 Volkswagen Taos</Tag></div>
      <div style={{ position: 'absolute', left: 110, bottom: 130, display: 'flex', alignItems: 'center', gap: 26 }}>
        <span style={{ width: 84, height: 84, borderRadius: '50%', background: C.scan, display: 'grid', placeItems: 'center', opacity: fade(f, 48, 999), transform: `scale(${spring({ frame: f - 48, fps: 30 })})` }}>
          <svg width="48" height="48" viewBox="0 0 24 24"><path d="M5 12.5l4.5 4.5L19 7.5" stroke={C.ink} strokeWidth="2.8" fill="none" strokeLinecap="round" strokeLinejoin="round" /></svg></span>
        <Kinetic text="Windshield: found." at={46} size={92} />
      </div>
    </Sequence>
    <Sequence from={150} durationInFrames={270}>
      <AbsoluteFill style={{ transform: `scale(${push})`, transformOrigin: `${(330 / vw2.width) * 100}% ${(440 / vw2.height) * 100}%` }}>
        <EvidencePhoto claim={VW} index={1} src="photos/vw2.jpg" drawAt={204} pinAt={16} />
      </AbsoluteFill>
      <Shade />
      <div style={{ position: 'absolute', left: 110, bottom: 130 }}>
        <Kinetic text="Door: missed." at={120} out={180} size={104} color={C.ivory} />
        <div style={{ position: 'absolute', bottom: 0, width: 1500 }}><Kinetic text="Tail light: flagged, apparently intact." at={212} size={92} color={C.amber} /></div>
      </div>
      {silent && <div style={{ position: 'absolute', right: 110, top: 80 }}><Tag style={{ color: C.onink }}>no outline</Tag></div>}
    </Sequence>
  </AbsoluteFill>
}

/* 6 · Why review is required */
function Why() {
  const f = useCurrentFrame()
  const vw2 = VW.photos[1]
  const nodes = ['Photo', 'Damage + part', 'Written rule', 'Price range']
  return <Ink>
    <Sequence durationInFrames={130}>
      <AbsoluteFill style={{ transform: 'scale(1.9)', transformOrigin: `${(330 / vw2.width) * 100}% ${(440 / vw2.height) * 100}%` }}>
        <EvidencePhoto claim={VW} index={1} src="photos/vw2.jpg" drawAt={-100} />
      </AbsoluteFill>
      <Shade />
      {/* editorial mark, clearly not model output */}
      <div style={{ position: 'absolute', left: 300, top: 180, width: 560, height: 620, border: `4px dashed ${C.ivory}`, borderRadius: 30,
        opacity: fade(f, 12, 999), transform: `scale(${0.94 + 0.06 * ease(Math.min(1, (f - 12) / 16))})` }}>
        <span style={{ position: 'absolute', top: -58, left: 0, fontFamily: body, fontWeight: 600, fontSize: 28, color: C.ink, background: C.ivory, padding: '8px 16px', borderRadius: 10 }}>Reviewer observation</span></div>
      <div style={{ position: 'absolute', left: 110, bottom: 120 }}><Kinetic text="Spotted by a person — not by the model." at={30} size={64} /></div>
    </Sequence>
    <Sequence from={130} durationInFrames={230}>
      <FlowDiagram nodes={nodes} />
    </Sequence>
  </Ink>
}
function FlowDiagram({ nodes }: { nodes: string[] }) {
  const f = useCurrentFrame()
  const W = 330, G = 70, x0 = (1920 - (nodes.length * W + (nodes.length - 1) * G)) / 2
  return <AbsoluteFill>
    <div style={{ position: 'absolute', left: 0, right: 0, top: 150, textAlign: 'center' }}><Kinetic text="The AI gives evidence. A person decides." at={6} size={76} /></div>
    {nodes.map((n, i) => {
      const s = ease(Math.min(1, Math.max(0, (f - 30 - i * 14) / 16)))
      return <div key={n} style={{ position: 'absolute', top: 430, left: x0 + i * (W + G), width: W, height: 130, borderRadius: 22, background: i === 0 ? C.ink3 : C.ink2,
        boxShadow: `inset 0 0 0 2px ${i === 3 ? C.scan : 'rgba(79,216,206,.45)'}`, display: 'grid', placeItems: 'center', fontFamily: body, fontWeight: 600, fontSize: 34, color: C.ivory,
        opacity: s, transform: `translateY(${(1 - s) * 30}px)` }}>{n}</div>
    })}
    <svg width={1920} height={1080} style={{ position: 'absolute', inset: 0 }}>
      {nodes.slice(1).map((_, i) => { const x = x0 + (i + 1) * (W + G) - G, t = ease(Math.min(1, Math.max(0, (f - 44 - i * 14) / 12)))
        return <line key={i} x1={x + 8} y1={495} x2={x + 8 + (G - 16) * t} y2={495} stroke={C.scan} strokeWidth={4} /> })}
      {(() => { const t = ease(Math.min(1, Math.max(0, (f - 110) / 20))); const sx = x0 + W / 2
        return <path d={`M${sx} 560 L${sx} 700 L${sx + 520} 700`} fill="none" stroke={C.ivory} strokeWidth={4} strokeDasharray="10 10" pathLength={1} style={{ strokeDasharray: 1, strokeDashoffset: 1 - t }} /> })()}
    </svg>
    <div style={{ position: 'absolute', top: 640, left: x0 + W / 2 + 540, height: 120, padding: '0 34px', borderRadius: 22, background: C.ivory, display: 'flex', alignItems: 'center', gap: 18,
      fontFamily: body, fontWeight: 600, fontSize: 32, color: C.ink, opacity: fade(f, 128, 999, 12) }}>
      Missed or unsure? <span style={{ color: C.teal }}>A reviewer checks the photo.</span></div>
  </AbsoluteFill>
}

/* 7 · Insurer decides */
function Insurer() {
  return <Ink>
    <div style={{ position: 'absolute', right: 40, top: 14, fontFamily: mono, fontSize: 18, color: C.onink, opacity: .8 }}>Recorded app states · simulated cursor</div>
    <Sequence durationInFrames={90}><BrowserShot src="shots/i1_queue.png" width={1500} top={36} cam={[{ f: 0, x: 960, y: 540, z: 1 }, { f: 30, x: 960, y: 520, z: 1.25 }]}
      cursor={[{ f: 0, x: 1400, y: 900 }, { f: 50, x: 520, y: 466 }, { f: 70, x: 520, y: 466, click: true }]} /></Sequence>
    <Sequence from={90} durationInFrames={90}><BrowserShot src="shots/i2_claim.png" width={1500} top={36} enter={-30} cam={[{ f: 0, x: 960, y: 540, z: 1 }, { f: 30, x: 700, y: 600, z: 1.45 }]}
      cursor={[{ f: 0, x: 1200, y: 500 }, { f: 60, x: 985, y: 952 }, { f: 75, x: 985, y: 952, click: true }]} /></Sequence>
    <Sequence from={180} durationInFrames={60}><BrowserShot src="shots/i3_enlarged.png" width={1500} top={36} enter={-30} cam={[{ f: 0, x: 960, y: 520, z: 1 }, { f: 20, x: 960, y: 540, z: 1.12 }]} /></Sequence>
    <Sequence from={240} durationInFrames={240}><BrowserShot src="shots/i4_decision.png" width={1500} top={36} enter={-30} cam={[{ f: 0, x: 1100, y: 540, z: 1.1 }, { f: 30, x: 1314, y: 600, z: 1.8 }]}
      cursor={[{ f: 0, x: 1000, y: 700 }, { f: 40, x: 1466, y: 505 }, { f: 52, x: 1466, y: 505, click: true }, { f: 130, x: 1314, y: 786 }, { f: 150, x: 1314, y: 786, click: true }]} /></Sequence>
    <Sequence from={480} durationInFrames={120}><BrowserShot src="shots/i5_recorded.png" width={1500} top={36} enter={-30} cam={[{ f: 0, x: 1350, y: 330, z: 1.5 }, { f: 20, x: 1350, y: 330, z: 1.65 }]} /></Sequence>
    <Sequence durationInFrames={240}>
      <div style={{ position: 'absolute', left: 0, right: 0, bottom: 44, textAlign: 'center' }}><Kinetic text="The insurer opens the same evidence." at={10} out={235} size={46} weight={500} font={body} /></div>
    </Sequence>
    <Sequence from={240} durationInFrames={240}>
      <div style={{ position: 'absolute', left: 0, right: 0, bottom: 40, textAlign: 'center' }}><Kinetic text="Referred: possible hidden front-end damage." at={8} out={235} size={54} /></div>
    </Sequence>
    <Sequence from={480} durationInFrames={120}>
      <div style={{ position: 'absolute', left: 0, right: 0, bottom: 44, textAlign: 'center' }}><Kinetic text="A person decides — and the decision is recorded." at={6} size={46} weight={500} font={body} /></div>
    </Sequence>
  </Ink>
}

/* 8 · Arabic */
function Arabic() {
  return <Ink>
    <div style={{ position: 'absolute', right: 40, top: 14, fontFamily: mono, fontSize: 18, color: C.onink, opacity: .8 }}>Recorded app states · simulated cursor</div>
    <Sequence durationInFrames={150}><BrowserShot src="shots/a2_door.png" width={1500} top={36} cam={[{ f: 0, x: 960, y: 540, z: 1 }, { f: 50, x: 1210, y: 620, z: 1.4 }, { f: 150, x: 1210, y: 620, z: 1.4 }]} /></Sequence>
    <Sequence from={150} durationInFrames={120}><BrowserShot src="shots/a3_decision.png" width={1500} top={36} enter={-30} cam={[{ f: 0, x: 700, y: 560, z: 1.3 }, { f: 30, x: 600, y: 600, z: 1.7 }]}
      cursor={[{ f: 0, x: 900, y: 700 }, { f: 30, x: 460, y: 505 }, { f: 40, x: 460, y: 505, click: true }, { f: 80, x: 604, y: 776 }, { f: 92, x: 604, y: 776, click: true }]} /></Sequence>
    <Sequence from={270} durationInFrames={90}><BrowserShot src="shots/a4_recorded.png" width={1500} top={36} enter={-30} cam={[{ f: 0, x: 960, y: 420, z: 1.15 }, { f: 20, x: 960, y: 420, z: 1.22 }]} /></Sequence>
    <div style={{ position: 'absolute', left: 0, right: 0, top: 950, display: 'flex', flexDirection: 'row', justifyContent: 'center', alignItems: 'baseline', gap: 28 }}>
      <Kinetic text="المراجعة البشرية ضرورية" dir="rtl" at={10} out={148} size={56} font={arabic} weight={700} />
      <Kinetic text="· the same review, in Arabic" at={22} out={148} size={36} weight={500} font={body} color={C.onink} />
      <Kinetic text="ضرر الباب لم يرصده النموذج — إحالة إلى خبير" dir="rtl" at={152} size={56} font={arabic} weight={700} />
    </div>
  </Ink>
}

/* 9 · The ask */
function Ask() {
  const f = useCurrentFrame()
  const card = (i: number) => ease(Math.min(1, Math.max(0, (f - 8 - i * 10) / 18)))
  const pilot = ease(Math.min(1, Math.max(0, (f - 130) / 20)))
  const bullets = ['Anonymised real claim photos', 'Repair bills', 'Jordanian garage prices']
  return <Ink>
    {[{ img: 'photos/ford1.jpg', c: FORD, idx: 0, title: '2018 Ford Fusion', lines: ['7 findings · 4 of 4 lines priced', `${jod(FORD.estimate.total_low, FORD.estimate.total_high)} · demo prices`] },
      { img: 'photos/vw2.jpg', c: VW, idx: 1, title: '2024 Volkswagen Taos', lines: ['Windshield found · door missed', 'Tail light flagged, looks intact to a reviewer'] }].map((k, i) =>
      <div key={i} style={{ position: 'absolute', top: 120 + (1 - card(i)) * 40, left: 150 + i * 840, width: 780, opacity: card(i) * (1 - 0.92 * pilot), transform: `scale(${1 - 0.12 * pilot})`, transformOrigin: '50% 0' }}>
        <div style={{ height: 440, borderRadius: 22, overflow: 'hidden' }}><EvidencePhoto claim={k.c} index={k.idx} src={k.img} drawAt={-100} /></div>
        <div style={{ fontFamily: display, fontWeight: 600, fontSize: 40, color: C.ivory, marginTop: 20 }}>{k.title}</div>
        {k.lines.map(l => <div key={l} style={{ fontFamily: body, fontSize: 28, color: C.onink, marginTop: 6 }}>{l}</div>)}
      </div>)}
    <div style={{ position: 'absolute', left: 260, right: 260, top: 300, borderRadius: 30, background: C.ivory, padding: '54px 64px', opacity: pilot, transform: `translateY(${(1 - pilot) * 60}px)`,
      boxShadow: '0 50px 140px -40px rgba(0,0,0,.85)' }}>
      <div style={{ fontFamily: mono, fontSize: 22, letterSpacing: '.14em', color: C.teal }}>NEXT STEP</div>
      <div style={{ fontFamily: display, fontWeight: 600, fontSize: 70, color: C.ink, marginTop: 10, letterSpacing: '-0.02em' }}>An insurer-data pilot</div>
      <div style={{ display: 'flex', gap: 22, marginTop: 30 }}>
        {bullets.map((b, i) => <div key={b} style={{ flex: 1, background: C.paper, border: '1.5px solid #DCD8CF', borderRadius: 18, padding: '22px 24px', fontFamily: body, fontWeight: 600, fontSize: 29, color: C.ink,
          opacity: ease(Math.min(1, Math.max(0, (f - 170 - i * 16) / 14))) }}>{b}</div>)}
      </div>
      <div style={{ marginTop: 30, fontFamily: body, fontWeight: 600, fontSize: 34, color: C.teal, opacity: ease(Math.min(1, Math.max(0, (f - 240) / 16))) }}>
        → Retrain on Jordanian claims, then measure misses and estimate error.</div>
    </div>
  </Ink>
}

/* 10 · End */
function End() {
  const f = useCurrentFrame()
  return <Ink>
    <div style={{ position: 'absolute', left: 0, right: 0, top: 250, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 34 }}>
      <div style={{ transform: `scale(${spring({ frame: f, fps: 30, config: { damping: 14 } })})` }}><Mark size={110} /></div>
      <Kinetic text="Approve an insurer-data pilot." at={10} size={96} />
      <div style={{ opacity: fade(f, 40, 999, 14), display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 12, marginTop: 16 }}>
        <div style={{ fontFamily: body, fontSize: 40, color: C.scan, fontWeight: 600 }}>Live walkthrough available</div>
        <div style={{ fontFamily: mono, fontSize: 32, color: C.onink }}>dyiaalqaisi99--muayin.us-east.modal.run</div>
        <div style={{ fontFamily: mono, fontSize: 32, color: C.onink }}>github.com/Dyia-Alqaisi/car-damage-ai</div>
        <div style={{ fontFamily: body, fontSize: 34, color: C.ivory, marginTop: 18 }}>Mu'ayin · <span style={{ fontFamily: arabic }}>مُعاين</span> — Dyia Alqaisi · TJDEED Technology · Amman</div>
      </div>
    </div>
  </Ink>
}

export function Demo() {
  const { durationInFrames } = useVideoConfig()
  const seq = (from: number, to: number, el: React.ReactNode) => <Sequence from={from} durationInFrames={to - from}>{el}</Sequence>
  return <AbsoluteFill style={{ background: C.ink }}>
    <Audio src={staticFile('audio/mix_norm.wav')} />
    {seq(T.hook, T.bridge, <Hook />)}
    {seq(T.bridge, T.cust, <Bridge />)}
    {seq(T.cust, T.evid, <Customer />)}
    {seq(T.evid, T.twist, <Evidence />)}
    {seq(T.twist, T.why, <Twist />)}
    {seq(T.why, T.ins, <Why />)}
    {seq(T.ins, T.ar, <Insurer />)}
    {seq(T.ar, T.ask, <Arabic />)}
    {seq(T.ask, T.end, <Ask />)}
    {seq(T.end, durationInFrames, <End />)}
  </AbsoluteFill>
}
