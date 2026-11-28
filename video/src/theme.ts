import { loadFont as loadReadex } from '@remotion/google-fonts/ReadexPro'
import { loadFont as loadPlex } from '@remotion/google-fonts/IBMPlexSans'
import { loadFont as loadPlexAr } from '@remotion/google-fonts/IBMPlexSansArabic'
import { loadFont as loadMono } from '@remotion/google-fonts/IBMPlexMono'
import { Easing } from 'remotion'

export const display = loadReadex('normal', { weights: ['400', '500', '600', '700'] }).fontFamily
export const body = loadPlex('normal', { weights: ['400', '500', '600'] }).fontFamily
export const arabic = loadPlexAr('normal', { weights: ['400', '500', '600', '700'] }).fontFamily
export const mono = loadMono('normal', { weights: ['500'] }).fontFamily

export const C = {
  ink: '#071417', ink2: '#0E2428', ink3: '#163338', ivory: '#F5F3EE', paper: '#FCFBF8',
  teal: '#0B6E66', scan: '#4FD8CE', amber: '#F2A33A', red: '#E0604F', onink: '#A9C2C0', muted: '#56666A',
}
export const FPS = 30
export const ease = Easing.bezier(0.2, 0.8, 0.2, 1)
export const easeInOut = Easing.bezier(0.65, 0, 0.35, 1)
