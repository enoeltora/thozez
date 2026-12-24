import sys, json, numpy as np, soundfile as sf
sys.argv = [sys.argv[0], "/home/claude/red/narration_words.json", "26.2", "/home/claude/red/sfx_brain.wav"]
src = open("/home/claude/tts/sfx_clean.py").read()
src = src[:src.index("for s in S[1:]:")]
exec(src)
def click(f=1900):
    n = int(0.08 * SR); x = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * x) * np.exp(-x * 60) + 0.3 * hp(rng.normal(0, 1, n), 4000) * np.exp(-x * 160)
    return s, s
def clink():
    n = int(0.5 * SR); x = np.arange(n) / SR
    s = sum(a * np.sin(2 * np.pi * f * x + p) * np.exp(-x * d) for f, a, d, p in ((2150, 1, 9, 0), (3420, 0.6, 12, 1), (5230, 0.35, 18, 2), (7300, 0.2, 25, 3)))
    s *= np.minimum(1, x / 0.001); return s, np.roll(s, 40)
def pop(f=900):
    n = int(0.09 * SR); x = np.arange(n) / SR; fr = f * (1 + 0.8 * np.exp(-x * 60))
    s = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-x * 45) * np.minimum(1, x / 0.002); return s, s
def zap(d=0.5, f0=2400, f1=300):
    n = int(d * SR); x = np.arange(n) / SR; fr = f1 + (f0 - f1) * np.exp(-x * 9)
    s = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-x * 7) * np.minimum(1, x / 0.002); s = lp(s, 6000); return s, np.roll(s, 60)
def hum(d=4.0, f=55):
    n = int(d * SR); x = np.arange(n) / SR
    s = (np.sin(2 * np.pi * f * x) + 0.5 * np.sin(2 * np.pi * f * 2 * x) + 0.25 * np.sin(2 * np.pi * f * 3.01 * x)) * np.sin(np.pi * x / d) ** 2
    return lp(s, 500), lp(s, 500)
def blip(d=0.25, f=1800):
    n = int(d * SR); x = np.arange(n) / SR; s = np.sin(2 * np.pi * f * x) * np.exp(-x * 25) * np.minimum(1, x / 0.002); return s, s
def sweep(d=3.8, f0=600, f1=2400):
    n = int(d * SR); x = np.arange(n) / SR; fr = f0 + (f1 - f0) * x / d
    s = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.sin(np.pi * x / d) ** 2 * 0.5; s = lp(s, 4000); return s, np.roll(s, 90)
def wind(d=2.4):
    """soft wind gust: brown-ish noise, a darker and a brighter band blended by a slow swell, gentle flutter"""
    n = int(d * SR); x = np.arange(n) / SR
    out = []
    for ch in range(2):
        w = np.cumsum(rng.normal(0, 1, n)); w -= np.convolve(w, np.ones(4801) / 4801, mode="same")   # brown noise, drift removed
        w /= np.abs(w).max() + 1e-9
        dark = lp(hp(w, 120), 450); bright = lp(hp(w, 250), 1400)
        env = np.sin(np.pi * x / d) ** 2                         # smooth in and out, no attack click
        mix = dark * (1 - 0.6 * env) + bright * 0.6 * env        # air brightens a little at the peak of the gust
        flutter = 1 + 0.18 * np.sin(2 * np.pi * (0.9 + 0.3 * ch) * x + ch)
        y = mix * env * flutter; out.append(y / (np.abs(y).max() + 1e-9))
    return out[0], out[1]
import json as _j
W_ = {w[0].strip(".,?:").lower(): w[1] for w in _j.load(open("/home/claude/red/narration_words.json"))}
def soft(f=110, d=0.5):
    """rounded low bump: no click, slow attack"""
    n = int(d * SR); x = np.arange(n) / SR; s = np.sin(2 * np.pi * f * x) * np.exp(-x * 9) * np.minimum(1, x / 0.03) ** 2; s = lp(s, 400); return s, s
def bell(f=660, d=1.2):
    """soft airy tone"""
    n = int(d * SR); x = np.arange(n) / SR; s = (np.sin(2 * np.pi * f * x) + 0.25 * np.sin(2 * np.pi * f * 2 * x)) * np.exp(-x * 4) * np.minimum(1, x / 0.04) ** 2; s = lp(s, 2200); return s, np.roll(s, 300)
ALLW = [(w[0].strip(".,?:").lower(), w[1]) for w in _j.load(open("/home/claude/red/narration_words.json"))]
def nw(k, i=0): return [t for w, t in ALLW if w == k][i]
for tw in (2.32, 4.45, 9.25, 12.5, 16.95, 19.75, 22.3): put(*wind(1.3), tw - 0.35, 0.035)   # gentle air on each camera glide
for t0 in (nw("old") - 0.35, nw("2%") - 0.25, nw("20%") - 0.25, nw("86") - 0.25, nw("billion") - 0.25, nw("years") - 0.75, nw("500") - 0.25, nw("20", 1) - 0.6, nw("never") - 0.3, nw("switches") - 0.05): put(*soft(), t0 + 0.26, 0.05)
for t0, f in ((2.95, 523), (nw("20%"), 587), (nw("billion"), 659), (16.05, 698), (nw("your", 3) - 0.2, 587), (nw("off"), 523)): put(*bell(f), t0, 0.012)
put(*wind(2.6), 9.9, 0.03); put(*hum(2.6, 70), 17.1, 0.018)
irn = int(0.9 * SR); it = np.arange(irn) / SR; ir = lp(rng.normal(0, 1, irn), 5000) * np.exp(-it * 7); ir /= np.sqrt((ir ** 2).sum())
L = L + 0.25 * fftconvolve(L, ir)[:N]; R = R + 0.25 * fftconvolve(R, ir)[:N]
y = np.stack([hp(L, 35), hp(R, 35)], 1); y = y / (np.abs(y).max() + 1e-9) * 0.6
sf.write(OUT, y, SR); print("sfx ok")
