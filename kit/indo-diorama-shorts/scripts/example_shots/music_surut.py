# Original score "Surut" — F minor, 86 BPM: low warm pads, a descending "sinking" bass line, water-drop plinks, lifts at "Tiga" (the ground drops) and at "Muara Baru"; drums rest on "hampir tidak bisa naik lagi", loops into the hook.
import numpy as np, soundfile as sf, sys
from scipy.signal import butter, sosfilt, fftconvolve
SR = 48000; DUR = float(sys.argv[1]); OUT = sys.argv[2]
N = int(SR * DUR); L = np.zeros(N); R = np.zeros(N); rng = np.random.default_rng(31)
BPM = 86; BEAT = 60 / BPM; BAR = 4 * BEAT
def hz(m): return 440 * 2 ** ((m - 69) / 12)
def lp(x, f, o=2): return sosfilt(butter(o, f, "low", fs=SR, output="sos"), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, "high", fs=SR, output="sos"), x)
def add(sig, t0, pan=0.0, g=1.0):
    i = int(t0 * SR)
    if i >= N or i < 0: return
    j = min(N, i + len(sig)); s = sig[:j - i] * g
    L[i:j] += s * np.sqrt(0.5 * (1 - pan)); R[i:j] += s * np.sqrt(0.5 * (1 + pan))
def curve(t, pts):
    for (a, x), (b, y) in zip(pts, pts[1:]):
        if a <= t <= b: return x + (y - x) * (t - a) / (b - a)
    return pts[-1][1]
ENERGY = [(0, 0.85), (2.1, 0.7), (6.2, 0.78), (15.05, 0.95), (20.3, 0.85), (20.45, 1.0), (24.85, 0.72), (29.35, 0.8), (DUR, 0.85)]
CUT = [(0, 3000), (6.2, 3000), (15.05, 4400), (20.3, 3200), (20.45, 4800), (24.85, 2600), (29.35, 3000), (DUR, 3000)]
CH = [[65, 68, 72, 79], [61, 65, 68, 72], [58, 61, 65, 68], [60, 64, 67, 70]]   # Fm9 - Dbmaj7 - Bbm7 - C7
BASS = [41, 37, 34, 36]
def pluck(m, d=1.4, bright=2600):
    n = int(d * SR); x = np.arange(n) / SR; f = hz(m)
    sq = sum(np.sin(2 * np.pi * f * h * x) / h for h in (1, 3, 5, 7))
    s = sq * np.exp(-x * 9.0) + 0.4 * np.sin(2 * np.pi * f * 2 * x) * np.exp(-x * 4.0)
    s *= np.minimum(1, x / 0.003); return lp(s, bright)
def pad(chord, d):
    n = int(d * SR); x = np.arange(n) / SR; s = np.zeros(n)
    for m in chord:
        for det in (-0.08, 0.0, 0.08):
            f = hz(m) * 2 ** (det / 12)
            for h in range(1, 5): s += np.sin(2 * np.pi * f * h * x + h * 1.3 + det * 40) / h ** 1.7
    e = np.minimum(1, x / 0.6) * np.minimum(1, (d - x) / 0.6); return lp(s, 1200) * e
t0 = 0.0; k = 0
while t0 < DUR - 1.0:
    c = CH[k % 4]; cut = curve(t0, CUT); en = curve(t0, ENERGY)
    add(pad(c, BAR + 0.5), t0, -0.25, 0.010 * en); add(pad([m + 12 for m in c[:2]], BAR + 0.5), t0 + 0.01, 0.25, 0.006 * en)
    # arpeggio: 16ths after the intro, 8ths before
    step = BEAT / 4 if (15.0 < t0 < 24.8) else BEAT / 2
    seq = [0, 1, 2, 3, 2, 1, 3, 2]
    nsteps = int(round(BAR / step))
    for s in range(nsteps):
        tt = t0 + s * step
        if tt > DUR - 1.2: break
        m = c[seq[s % 8]] + (12 if (s % 8) in (3, 6) else 0)
        acc = 1.0 if s % 4 == 0 else 0.65
        add(pluck(m, 0.6, curve(tt, CUT)), tt, 0.45 * np.sin(s * 0.9), 0.045 * acc * curve(tt, ENERGY))
    # bass (soft sine with slight saturation)
    if True:
        n = int(BAR * SR); x = np.arange(n) / SR; f = hz(BASS[k % 4]) * 2 ** (-2 * (x / BAR) ** 2 / 12)
        b = np.tanh(1.6 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.minimum(1, x / 0.02) * np.exp(-x * 0.5)
        add(lp(b, 300), t0, 0, 0.09 * en)
    t0 += BAR; k += 1
# drums: soft kick from 6.6, hats from 16, both pause at 27.0-30.2 and in the outro tail
def kick():
    n = int(0.45 * SR); x = np.arange(n) / SR; f = 48 + 70 * np.exp(-x * 32)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 7.5) * np.minimum(1, x / 0.002)
def hat():
    n = int(0.06 * SR); return hp(rng.normal(0, 1, n), 7000) * np.exp(-np.arange(n) / SR * 90)
KICK = kick(); kick_times = []
t = 6.2
while t < DUR - 1.0:
    if not (24.85 <= t < 29.35):
        add(KICK, t, 0, 0.28 * curve(t, ENERGY)); kick_times.append(t)
        if t >= 15.05:
            add(hat(), t + BEAT / 2, 0.3, 0.05 * curve(t, ENERGY))
    t += BEAT
# light riser-free lift into the outro: a sustained high pad
def gong(f=82.4, d=4.0):
    n = int(d * SR); x = np.arange(n) / SR
    g = (np.sin(2 * np.pi * f * x) + 0.6 * np.sin(2 * np.pi * f * 1.48 * x + 1) + 0.3 * np.sin(2 * np.pi * f * 2.13 * x)) * np.exp(-x * 1.1)
    g *= (1 + 0.25 * np.sin(2 * np.pi * 3.2 * x)) * np.minimum(1, x / 0.01); return lp(g, 900)
n = N; x = np.arange(n) / SR
dr = lp(np.sin(2 * np.pi * 43.65 * x) + 0.4 * np.sin(2 * np.pi * 87.3 * x), 200)
add(dr * np.array([curve(tt, ENERGY) for tt in x[::480]]).repeat(480)[:n], 0, 0, 0.03)
def drop_(f):
    n_ = int(0.35 * SR); xx = np.arange(n_) / SR; fr = f * (1 + 0.6 * np.exp(-xx * 40))
    return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-xx * 14) * np.minimum(1, xx / 0.002)
for j in range(int(DUR / (BEAT * 1.5))):
    tj = 0.4 + j * BEAT * 1.5 + 0.05 * np.sin(j * 2.1)
    if tj < DUR - 1.0: add(drop_(hz((84, 79, 82, 77, 80)[j % 5])), tj, 0.5 * np.sin(j * 1.7), 0.018)   # water-drop plinks
sea_ = lp(rng.normal(0, 1, N), 600) * (0.5 + 0.5 * np.sin(2 * np.pi * x / 5.5) ** 2); add(sea_, 0, -0.2, 0.004)   # far sea
add(gong(87.3, 3.5), 15.05, 0.0, 0.04); add(gong(87.3, 3.5), 20.45, 0.0, 0.045)
# sidechain-ish ducking of pads/plucks on kicks
duck = np.ones(N)
for kt in kick_times:
    i = int(kt * SR); n = int(0.28 * SR); j = min(N, i + n)
    duck[i:j] = np.minimum(duck[i:j], 1 - 0.35 * np.exp(-np.arange(j - i) / SR * 9))
L *= duck; R *= duck
# reverb
irn = int(2.4 * SR); it = np.arange(irn) / SR
IL = lp(rng.normal(0, 1, irn), 6000) * np.exp(-it * 2.6); IR = lp(rng.normal(0, 1, irn), 6000) * np.exp(-it * 2.6)
IL /= np.sqrt((IL ** 2).sum()); IR /= np.sqrt((IR ** 2).sum())
L2 = L + 0.35 * fftconvolve(L, IL)[:N]; R2 = R + 0.35 * fftconvolve(R, IR)[:N]
fade = np.ones(N); fi = int(0.05 * SR); fo = int(1.2 * SR); fade[:fi] = np.linspace(0, 1, fi) ** 2; fade[-fo:] = 0.55 + 0.45 * np.linspace(1, 0, fo) ** 2
y = np.stack([hp(L2, 30) * fade, hp(R2, 30) * fade], 1); y = y / np.abs(y).max() * 0.89
sf.write(OUT, y, SR); print("music", DUR, OUT)
