// Real model output captured from the live app (public/data/*.json via capture.py).
import ford from '../public/data/ford.json'
import vw from '../public/data/vw.json'

export type Damage = { label: string; confidence: number; polygon: [number, number][]; part: string; severity: string }
export type Photo = { width: number; height: number; damages: Damage[] }
export type Line = { part: string; damages: string[]; severity: string; decision: string; cost_low: number | null; cost_high: number | null }
export type Claim = { id: string; photos: Photo[]; estimate: { lines: Line[]; total_low: number; total_high: number; prices_are_demo: boolean } }

export const FORD = ford as unknown as Claim
export const VW = vw as unknown as Claim

/** Same rule as the app: pin N on the photo = line N of the estimate. */
export function lineFor(claim: Claim, d: Damage): number | null {
  const lines = claim.estimate.lines
  let i = lines.findIndex(l => l.part === d.part && l.damages.includes(d.label))
  if (i < 0) i = lines.findIndex(l => l.part === d.part)
  return i < 0 ? null : i
}
export function centre(poly: [number, number][]) {
  let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity
  for (const [x, y] of poly) { x0 = Math.min(x0, x); y0 = Math.min(y0, y); x1 = Math.max(x1, x); y1 = Math.max(y1, y) }
  return [(x0 + x1) / 2, (y0 + y1) / 2] as const
}
const NAMES: Record<string, string> = {
  glass_shatter: 'Shattered glass', dent: 'Dent', crack: 'Crack', scratch: 'Scratch', lamp_broken: 'Broken lamp', tire_flat: 'Flat tyre',
  windshield: 'Windshield', hood: 'Hood', bumper: 'Bumper', headlight: 'Headlight', tail_light: 'Tail light', door: 'Door',
  replace: 'Replace', repair: 'Repair',
}
export const name = (k: string) => NAMES[k] ?? k
export const jod = (a: number, b: number) => `JOD ${a.toFixed(0)} – ${b.toFixed(0)}`
