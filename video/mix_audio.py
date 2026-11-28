"""Build the demo soundtrack: a quiet synthesized bed (pad + soft pulse) plus SFX placed on picture cues.
The pulse drops out at the missed door (44.5-50 s) and returns with the human review.
Output: public/audio/mix.wav (48 kHz stereo). Times are seconds on the 30 fps timeline (frame / 30)."""
from pathlib import Path

import numpy as np
import soundfile as sf

SR, DUR = 48000, 115.0
A = Path(__file__).resolve().parent / "public" / "audio"
n = int(SR * DUR)
t = np.arange(n) / SR


def env(points):
    """Piecewise-linear gain envelope from (time, gain) points."""
    ts, gs = zip(*points)
    return np.interp(t, ts, gs)


# pad: A minor add9 voicing, slow movement, very quiet
pad = np.zeros(n)
for f, g in [(110, .5), (164.8, .35), (220, .3), (261.6, .22), (329.6, .16), (493.9, .08)]:
    lfo = 1 + .25 * np.sin(2 * np.pi * (0.05 + f / 20000) * t)
    pad += g * lfo * np.sin(2 * np.pi * f * t + f)
pad *= env([(0, 0), (2.5, 1), (43.5, 1), (45, .35), (49.5, .35), (51, 1), (111, 1), (115, 0)])
# soft pulse: 76 bpm sub thump, absent during the miss
pulse = np.zeros(n)
beat = 60 / 76
k = np.arange(int(SR * .32)) / SR
thump = np.sin(2 * np.pi * 55 * k) * np.exp(-k / .09) + .3 * np.sin(2 * np.pi * 110 * k) * np.exp(-k / .05)
for b in np.arange(2.0, 112, beat):
    if 43.3 <= b < 50.0:
        continue
    i = int(b * SR)
    pulse[i:i + len(thump)] += thump[:max(0, min(len(thump), n - i))]
pulse *= env([(0, 0), (2, 1), (108, 1), (112, 0)])
bed = .028 * pad + .07 * pulse
mix = np.stack([bed, bed], axis=1)
# small stereo width on the pad
mix[:, 0] += .012 * np.sin(2 * np.pi * 220.7 * t) * env([(0, 0), (3, 1), (111, 1), (115, 0)])


def place(name, at, gain=1.0):
    x, sr = sf.read(A / "sfx" / f"{name}.wav", always_2d=True)
    assert sr == SR, sr
    if x.shape[1] == 1:
        x = np.repeat(x, 2, axis=1)
    i = int(at * SR)
    j = min(n, i + len(x))
    mix[i:j] += gain * x[:j - i]


cuts = [8.0, 17.0, 36.0, 50.0, 62.0, 82.0, 94.0, 108.0]
place("scan", 0.0, .8)
for p in [0.8, 1.1, 1.4, 1.7]:
    place("pin", p)
place("sting", 5.1, .8)
for c in cuts:
    place("whoosh", c - .35, .9)
for c in [10.4, 13.33, 23.2, 28.0, 64.33, 67.5, 71.73, 75.0, 88.33, 90.07]:
    place("click", c)
for c in [23.2, 28.0]:
    place("pin", c + .05, .8)
place("scan", 36.0, .7)
place("pin", 37.2)
place("found", 37.6)
place("miss", 44.55, .3)
place("pin", 48.13, .8)
place("ding", 75.08, .8)
place("ding", 90.15, .8)
place("shimmer", 98.0)
place("end", 108.2, .9)

peak = np.abs(mix).max()
mix *= 10 ** (-1.5 / 20) / peak  # -1.5 dBFS sample peak; loudness checked separately
sf.write(A / "mix.wav", mix.astype(np.float32), SR, subtype="PCM_24")
print("wrote", A / "mix.wav", f"{len(mix) / SR:.1f}s")
