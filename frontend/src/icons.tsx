// Inline stroke icons (24px grid, currentColor) so the app needs no icon dependency.
import type { SVGProps } from 'react'

type P = SVGProps<SVGSVGElement> & { size?: number }
const base = ({ size = 22, ...rest }: P) => ({
  width: size, height: size, viewBox: '0 0 24 24', fill: 'none', stroke: 'currentColor', strokeWidth: 1.9,
  strokeLinecap: 'round' as const, strokeLinejoin: 'round' as const, 'aria-hidden': true, ...rest,
})
export const Arrow = (p: P) => <svg {...base(p)} className={`flip ${p.className || ''}`}><path d="M5 12h14M13 6l6 6-6 6" /></svg>
export const ArrowBack = (p: P) => <svg {...base(p)} className={`flip ${p.className || ''}`}><path d="M19 12H5M11 6l-6 6 6 6" /></svg>
export const Chevron = (p: P) => <svg {...base(p)} className={`flip ${p.className || ''}`}><path d="M9 6l6 6-6 6" /></svg>
export const Camera = (p: P) => <svg {...base(p)}><rect x="3" y="7" width="18" height="13" rx="3" /><circle cx="12" cy="13.5" r="3.6" /><path d="M8.5 7l1.6-2.6h3.8L15.5 7" /></svg>
export const Upload = (p: P) => <svg {...base(p)}><path d="M12 16V4M7 9l5-5 5 5M4 16v2.5A1.5 1.5 0 0 0 5.5 20h13a1.5 1.5 0 0 0 1.5-1.5V16" /></svg>
export const Check = (p: P) => <svg {...base(p)}><path d="M5 12.5l4.5 4.5L19 7.5" /></svg>
export const Close = (p: P) => <svg {...base(p)}><path d="M6 6l12 12M18 6L6 18" /></svg>
export const Plus = (p: P) => <svg {...base(p)}><path d="M12 5v14M5 12h14" /></svg>
export const Download = (p: P) => <svg {...base(p)}><path d="M12 4v12M7 11l5 5 5-5M4 20h16" /></svg>
export const Replay = (p: P) => <svg {...base(p)}><path d="M4 12a8 8 0 1 0 2.4-5.7M4 4v4.5h4.5" /></svg>
export const Expand = (p: P) => <svg {...base(p)}><path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5" /></svg>
export const Layers = (p: P) => <svg {...base(p)}><path d="M12 4l9 5-9 5-9-5 9-5z" /><path d="M3 14l9 5 9-5" /></svg>
export const Trace = (p: P) => <svg {...base(p)}><circle cx="6" cy="7" r="2.5" /><path d="M8.5 7H14a3 3 0 0 1 0 6h-4a3 3 0 0 0 0 6h7.5" /><circle cx="19" cy="19" r="1.6" /></svg>
export const Rules = (p: P) => <svg {...base(p)}><rect x="4" y="3.5" width="16" height="17" rx="2.5" /><path d="M8 8.5h8M8 12h8M8 15.5h5" /></svg>
export const Person = (p: P) => <svg {...base(p)}><circle cx="12" cy="8" r="3.6" /><path d="M4.5 20c1.2-3.7 4-5.5 7.5-5.5s6.3 1.8 7.5 5.5" /></svg>

// Shot-guide pictograms (48px) used in the new-claim wizard.
export const ShotWhole = () => <svg width="48" height="48" viewBox="0 0 48 48" fill="none" stroke="#0B6E66" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
  <rect x="2" y="6" width="44" height="36" rx="8" fill="#DDEDEA" stroke="none" />
  <path d="M8 30v-4c0-1.5 1-2.4 3-2.6l6-.8 4-4.4c1-.9 2-1.2 3.6-1.2h6c1.8 0 3 .6 4 1.8l3 3.6 2 .6c1.4.4 2 1.4 2 2.8V30" /><circle cx="15" cy="30.5" r="3" /><circle cx="33" cy="30.5" r="3" />
  <path d="M6 12V9.5A1.5 1.5 0 0 1 7.5 8H10M42 12V9.5A1.5 1.5 0 0 0 40.5 8H38M6 36v2.5A1.5 1.5 0 0 0 7.5 40H10M42 36v2.5a1.5 1.5 0 0 1-1.5 1.5H38" stroke="#071417" /></svg>
export const ShotClose = () => <svg width="48" height="48" viewBox="0 0 48 48" fill="none" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
  <rect x="2" y="6" width="44" height="36" rx="8" fill="#F8EAD6" />
  <path d="M17 20c3-3 8-3 11 0s4 7 0 9-9 2-11-1-3-5 0-8z" stroke="#9A5800" fill="rgba(242,163,58,.25)" /><circle cx="33" cy="16" r="4.5" fill="#F2A33A" stroke="none" />
  <path d="M6 12V9.5A1.5 1.5 0 0 1 7.5 8H10M42 12V9.5A1.5 1.5 0 0 0 40.5 8H38M6 36v2.5A1.5 1.5 0 0 0 7.5 40H10M42 36v2.5a1.5 1.5 0 0 1-1.5 1.5H38" stroke="#071417" /></svg>
export const ShotLight = () => <svg width="48" height="48" viewBox="0 0 48 48" fill="none" stroke="#2F5D8A" strokeWidth="2" strokeLinecap="round" aria-hidden="true">
  <rect x="2" y="6" width="44" height="36" rx="8" fill="#E1E9F2" stroke="none" />
  <circle cx="24" cy="24" r="6" /><path d="M24 11v3M24 34v3M11 24h3M34 24h3M14.8 14.8l2.1 2.1M31.1 31.1l2.1 2.1M14.8 33.2l2.1-2.1M31.1 16.9l2.1-2.1" /></svg>

// Line drawing of a sedan, used where a photo is not available (login art, empty states).
export const CarLine = ({ damage = true }: { damage?: boolean }) => <svg viewBox="0 0 600 230" fill="none" stroke="#7FA6A3" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
  <path d="M30 150 L30 118 Q32 104 58 100 L140 92 L205 56 Q222 46 255 44 L385 44 Q415 46 435 60 L485 92 L545 100 Q568 104 570 122 L570 150 L492 150 A42 42 0 0 0 408 150 L192 150 A42 42 0 0 0 108 150 Z" />
  <path d="M215 92 L250 60 L300 58 L300 92 Z M318 92 L318 58 L380 58 Q400 60 412 70 L440 92 Z" strokeWidth="1.6" opacity=".7" />
  <circle cx="150" cy="152" r="34" /><circle cx="450" cy="152" r="34" /><circle cx="150" cy="152" r="12" opacity=".6" /><circle cx="450" cy="152" r="12" opacity=".6" />
  {damage && <><path d="M336 104 Q352 96 370 103 Q389 110 386 126 Q382 140 362 138 Q340 136 334 122 Z" stroke="#F2A33A" fill="rgba(242,163,58,.2)" />
    <circle cx="394" cy="98" r="12" fill="#F2A33A" stroke="none" /><text x="394" y="103" textAnchor="middle" fontSize="13" fontWeight="700" fill="#071417" stroke="none">1</text></>}
</svg>
