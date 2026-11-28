import React from 'react'
import { AbsoluteFill, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from 'remotion'
import { C, arabic, body, display, ease, easeInOut, mono } from './theme'
import { centre, lineFor, type Claim } from './data'

/** Piecewise keyframe interpolation with easing between keys. */
export function kf(f: number, keys: [number, number][], e = easeInOut) {
  if (f <= keys[0][0]) return keys[0][1]
  for (let i = 1; i < keys.length; i++) {
    const [f0, v0] = keys[i - 1], [f1, v1] = keys[i]
    if (f <= f1) return v0 + (v1 - v0) * e((f - f0) / Math.max(1, f1 - f0))
  }
  return keys[keys.length - 1][1]
}
export const fade = (f: number, a: number, b: number, len = 10) =>
  Math.min(interpolate(f, [a, a + len], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }),
    interpolate(f, [b - len, b], [1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }))

/** Kinetic caption: words rise in with a stagger, whole line fades out at `out`. */
export function Kinetic({ text, at, out = 99999, size = 64, color = C.ivory, weight = 600, font = display, style, dir }: {
  text: string; at: number; out?: number; size?: number; color?: string; weight?: number; font?: string; style?: React.CSSProperties; dir?: 'rtl' | 'ltr'
}) {
  const f = useCurrentFrame()
  const words = dir === 'rtl' ? [text] : text.split(' ')
  const o = interpolate(f, [out - 8, out], [1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' })
  if (f < at || f > out) return null
  return <div dir={dir} style={{ fontFamily: font, fontSize: size, fontWeight: weight, color, lineHeight: 1.12, letterSpacing: dir === 'rtl' ? 0 : '-0.02em', opacity: o, whiteSpace: 'nowrap', ...style }}>
    {words.map((w, i) => {
      const p = ease(Math.min(1, Math.max(0, (f - at - i * 3) / 14)))
      return <span key={i} style={{ display: 'inline-block', overflow: 'hidden', verticalAlign: 'bottom', paddingBottom: '0.08em' }}>
        <span style={{ display: 'inline-block', transform: `translateY(${(1 - p) * 105}%)` }}>{w}{i < words.length - 1 ? ' ' : ''}</span></span>
    })}
  </div>
}

export function Chip({ children, color = C.amber, bg = 'rgba(58,46,20,.92)', style }: { children: React.ReactNode; color?: string; bg?: string; style?: React.CSSProperties }) {
  return <span style={{ fontFamily: body, fontWeight: 600, fontSize: 22, color, background: bg, padding: '8px 16px', borderRadius: 999, letterSpacing: '.02em', ...style }}>{children}</span>
}

/** A real photo with the model's real outlines and line-numbered pins drawn on top (photo coordinates). */
export function EvidencePhoto({ claim, index, src, fit = 'slice', drawAt = 0, pinAt = 18, stagger = 8, only, hot = null, dim = false, style }: {
  claim: Claim; index: number; src: string; fit?: 'slice' | 'meet'; drawAt?: number; pinAt?: number; stagger?: number
  only?: number[]; hot?: number | null; dim?: boolean; style?: React.CSSProperties
}) {
  const f = useCurrentFrame()
  const { fps } = useVideoConfig()
  const p = claim.photos[index]
  const r = p.width * 0.024
  const marks = p.damages.map((d, i) => ({ d, i, line: lineFor(claim, d), c: centre(d.polygon) })).filter(m => !only || only.includes(m.i))
  return <svg viewBox={`0 0 ${p.width} ${p.height}`} preserveAspectRatio={`xMidYMid ${fit}`} style={{ width: '100%', height: '100%', display: 'block', ...style }}>
    <image href={staticFile(src)} x={0} y={0} width={p.width} height={p.height} />
    {marks.map(({ d, i, line }, k) => {
      const t = ease(Math.min(1, Math.max(0, (f - drawAt - k * stagger) / 22)))
      const isHot = hot !== null && line === hot
      return <polygon key={i} points={d.polygon.map(q => q.join(',')).join(' ')} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - t}
        fill={C.amber} fillOpacity={t * (isHot ? 0.38 : 0.16) * (dim && !isHot ? 0.4 : 1)} stroke={C.amber} strokeWidth={p.width * (isHot ? 0.006 : 0.0035)}
        strokeOpacity={dim && !isHot ? 0.45 : 1} strokeLinejoin="round" />
    })}
    {marks.map(({ i, line, c }, k) => {
      const s = spring({ frame: f - drawAt - pinAt - k * stagger, fps, config: { damping: 11, stiffness: 160 } })
      const isHot = hot !== null && line === hot
      return <g key={`p${i}`} transform={`translate(${c[0]} ${c[1]}) scale(${s * (isHot ? 1.25 : 1)})`} opacity={dim && !isHot ? 0.5 : 1}>
        <circle r={r * 1.7} fill={C.amber} opacity={0.25} />
        <circle r={r} fill={C.amber} />
        <text textAnchor="middle" dominantBaseline="central" fontFamily={body} fontWeight={700} fontSize={r * 1.15} fill={C.ink}>{line === null ? '–' : line + 1}</text>
      </g>
    })}
  </svg>
}

/** Vertical scan beam sweeping across the frame between frames a and b. */
export function ScanSweep({ a, b, width = 1920 }: { a: number; b: number; width?: number }) {
  const f = useCurrentFrame()
  if (f < a || f > b + 2) return null
  const x = interpolate(f, [a, b], [-0.2, 1.05], { easing: easeInOut }) * width
  return <AbsoluteFill style={{ pointerEvents: 'none', mixBlendMode: 'screen' }}>
    <div style={{ position: 'absolute', top: 0, bottom: 0, left: x - 160, width: 320, background: 'linear-gradient(90deg, transparent, rgba(79,216,206,.55) 50%, transparent)' }} />
    <div style={{ position: 'absolute', top: 0, bottom: 0, left: x - 1, width: 2, background: C.scan, boxShadow: `0 0 18px ${C.scan}` }} />
  </AbsoluteFill>
}

export type Cam = { f: number; x: number; y: number; z: number }
const PW = 1920, PH = 1080
/** Camera over a 1920x1080 page: keys say which page point (x,y) is centred at zoom z (1 = whole page). */
export function camera(f: number, keys: Cam[], innerW: number) {
  const z = kf(f, keys.map(k => [k.f, k.z]))
  const s = (innerW / PW) * z
  const half = { x: innerW / s / 2, y: (innerW * PH / PW) / s / 2 }
  const cx = Math.min(PW - half.x, Math.max(half.x, kf(f, keys.map(k => [k.f, k.x]))))
  const cy = Math.min(PH - half.y, Math.max(half.y, kf(f, keys.map(k => [k.f, k.y]))))
  return { s, cx, cy, map: (x: number, y: number) => [(x - cx) * s + innerW / 2, (y - cy) * s + innerW * PH / PW / 2] as const }
}

/** The real app screenshot inside a browser window, with an eased camera and an optional cursor. */
export function BrowserShot({ src, cam, cursor = [], url = 'dyiaalqaisi99--muayin.us-east.modal.run', width = 1600, enter = 0, label, top }: {
  src: string; cam: Cam[]; cursor?: { f: number; x: number; y: number; click?: boolean }[]; url?: string; width?: number; enter?: number; label?: string; top?: number
}) {
  const f = useCurrentFrame()
  const innerH = width * PH / PW
  const c = camera(f, cam, width)
  const e = ease(Math.min(1, Math.max(0, (f - enter) / 16)))
  let cur: React.ReactNode = null
  if (cursor.length) {
    const x = kf(f, cursor.map(k => [k.f, k.x])), y = kf(f, cursor.map(k => [k.f, k.y]))
    const [sx, sy] = c.map(x, y)
    const click = cursor.filter(k => k.click).map(k => f - k.f).find(d => d >= 0 && d < 18)
    const press = click !== undefined && click < 5 ? 0.86 : 1
    cur = <>
      {click !== undefined && <div style={{ position: 'absolute', left: sx - 40, top: sy - 40, width: 80, height: 80, borderRadius: '50%', border: `3px solid ${C.scan}`,
        transform: `scale(${0.3 + click / 18 * 1.1})`, opacity: 1 - click / 18 }} />}
      <svg width={34} height={40} viewBox="0 0 24 28" style={{ position: 'absolute', left: sx - 3, top: sy - 2, transform: `scale(${press})`, transformOrigin: '3px 2px', filter: 'drop-shadow(0 3px 6px rgba(0,0,0,.45))' }}>
        <path d="M3 2 L3 22 L8.5 17 L12 25 L15.5 23.5 L12 16 L19.5 16 Z" fill="#fff" stroke="#071417" strokeWidth="1.6" strokeLinejoin="round" />
      </svg>
    </>
  }
  return <div style={{ position: 'absolute', left: (1920 - width) / 2, top: top ?? (1080 - innerH - 44) / 2 + 20, width, opacity: e,
    transform: `translateY(${(1 - e) * 40}px) scale(${0.97 + 0.03 * e})`, borderRadius: 18, overflow: 'hidden',
    boxShadow: '0 40px 120px -30px rgba(0,0,0,.75), 0 0 0 1px rgba(169,194,192,.18)' }}>
    <div style={{ height: 44, background: '#0E2428', display: 'flex', alignItems: 'center', gap: 10, padding: '0 18px' }}>
      {['#FF5F57', '#FEBC2E', '#28C840'].map(col => <span key={col} style={{ width: 13, height: 13, borderRadius: '50%', background: col, opacity: .85 }} />)}
      <span style={{ marginLeft: 18, flex: 1, maxWidth: 620, height: 28, borderRadius: 8, background: 'rgba(169,194,192,.1)', color: C.onink, fontFamily: mono, fontSize: 15, display: 'flex', alignItems: 'center', padding: '0 14px' }}>{url}</span>
      {label && <span style={{ marginLeft: 'auto', fontFamily: body, fontSize: 16, color: C.amber, fontWeight: 600 }}>{label}</span>}
    </div>
    <div style={{ position: 'relative', width, height: innerH, overflow: 'hidden', background: C.ivory }}>
      <Img src={staticFile(src)} style={{ position: 'absolute', width: PW, height: PH, left: 0, top: 0, transformOrigin: '0 0',
        transform: `translate(${width / 2 - c.cx * c.s}px, ${innerH / 2 - c.cy * c.s}px) scale(${c.s})` }} />
      {cur}
    </div>
  </div>
}

export const Ink: React.FC<{ children?: React.ReactNode }> = ({ children }) =>
  <AbsoluteFill style={{ background: `radial-gradient(120% 90% at 50% 40%, ${C.ink2}, ${C.ink} 70%)` }}>
    <AbsoluteFill style={{ backgroundImage: 'radial-gradient(rgba(79,216,206,.10) 1.2px, transparent 1.2px)', backgroundSize: '28px 28px', opacity: .7 }} />
    {children}
  </AbsoluteFill>

export function Mark({ size = 64 }: { size?: number }) {
  return <div style={{ width: size, height: size, borderRadius: size * 0.3, background: 'linear-gradient(145deg,#0F8C82,#0B6E66)', display: 'grid', placeItems: 'center',
    boxShadow: '0 0 0 1px rgba(79,216,206,.35)', fontFamily: arabic, fontWeight: 600, fontSize: size * 0.56, color: C.ivory, lineHeight: 1 }}><span style={{ marginTop: -size * 0.1 }}>م</span></div>
}
