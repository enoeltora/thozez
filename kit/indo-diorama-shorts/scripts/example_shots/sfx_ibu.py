import sys, json, numpy as np, soundfile as sf
sys.argv = [sys.argv[0], "/home/claude/ibu/narration_words.json", "24.6", "/home/claude/ibu/sfx_ibu.wav"]
src = open("/home/claude/idlib/sfx_clean.py").read()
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
def beep(f=1200, d=0.09):
    n = int(d * SR); x = np.arange(n) / SR; s = np.sign(np.sin(2 * np.pi * f * x)) * 0.5 * np.minimum(1, x / 0.004) * np.minimum(1, (d - x) / 0.01)
    s = lp(s, 4000); return s, s
def buzz(d=0.28, f=150):
    n = int(d * SR); x = np.arange(n) / SR; s = np.tanh(3 * np.sin(2 * np.pi * f * x)) * np.minimum(1, x / 0.005) * np.minimum(1, (d - x) / 0.02)
    s = lp(s, 1800); return s, s
def chime(up=True):
    n = int(1.2 * SR); x = np.arange(n) / SR; out = np.zeros(n)
    for k, m in enumerate((76, 79, 83, 88) if up else (88, 83, 79, 76)):
        i = int(k * 0.09 * SR); xx = x[: n - i]; f = 440 * 2 ** ((m - 69) / 12)
        out[i:] += np.sin(2 * np.pi * f * xx) * np.exp(-xx * 5) * np.minimum(1, xx / 0.002)
    return out, np.roll(out, 50)
def wind(d=2.4):
    n = int(d * SR); x = np.arange(n) / SR
    br = np.cumsum(rng.normal(0, 1, n)); br = hp(br - br.mean(), 40); br /= np.abs(br).max() + 1e-9
    dark = lp(br, 500); bright = bp(rng.normal(0, 1, n), 700, 2600) * 0.35
    sw = np.sin(np.pi * x / d) ** 2; fl = 1 + 0.15 * np.sin(2 * np.pi * 3.1 * x) * np.sin(2 * np.pi * 0.7 * x)
    l = (dark * (1 - 0.5 * sw) + bright * sw) * sw * fl; r = (np.roll(dark, 300) * (1 - 0.5 * sw) + np.roll(bright, 500) * sw) * sw * fl
    return l / (np.abs(l).max() + 1e-9), r / (np.abs(r).max() + 1e-9)
def creak(d=1.2):
    n = int(d * SR); x = np.arange(n) / SR; s = bp(rng.normal(0, 1, n), 180, 900) * (0.6 + 0.4 * np.sin(2 * np.pi * 23 * x)) * np.sin(np.pi * x / d) ** 2
    return s / (np.abs(s).max() + 1e-9), np.roll(s, 90) / (np.abs(s).max() + 1e-9)
def drip(f=1300):
    n = int(0.3 * SR); x = np.arange(n) / SR; fr = f * (1 + 0.7 * np.exp(-x * 50))
    s = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-x * 18) * np.minimum(1, x / 0.002); return s, np.roll(s, 30)
def bubble(f=600):
    n = int(0.12 * SR); x = np.arange(n) / SR; fr = f * (1 + 1.2 * x / 0.12)
    s = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-x * 30) * np.minimum(1, x / 0.003); return s, np.roll(s, 25)
def whine(d=1.2, f=520):
    n = int(d * SR); x = np.arange(n) / SR; fr = f * (1 + 0.03 * np.sin(2 * np.pi * 6 * x))
    s = np.tanh(2 * np.sin(2 * np.pi * np.cumsum(fr) / SR)) * np.sin(np.pi * x / d) ** 2; s = bp(s, 400, 3000); return s, np.roll(s, 80)
put(*impact(1.0), 0.0, 0.32); put(*click(2600), 0.0, 0.05); put(*chime(), 0.05, 0.03)
for tw in (2.45, 4.5, 6.75, 8.45, 10.2, 11.65, 13.6, 14.95, 16.7, 18.7, 20.75, 22.1, 24.6): put(*wind(1.4), tw - 0.75, 0.028)
put(*click(), 2.75, 0.05); put(*chime(), 2.95, 0.03); put(*click(), 12.2, 0.05)
for k in range(5): put(*hum(0.35, 62), 4.6 + k * 0.42, 0.05)                 # heartbeat
for k in range(12): put(*bubble(520 + 40 * (k % 6)), 8.0 + k * 0.26, 0.018)   # cells travel along the cord
for k in range(37): put(*pop(700 + 22 * k), 12.2 + k * 0.035, 0.012)          # 37 women light up
for k in range(8): put(*pop(1300 + 70 * (k % 4)), 15.0 + k * 0.09, 0.014)
for k in range(8): put(*bubble(760 - 30 * (k % 6)), 18.9 + k * 0.24, 0.016)
put(*chime(), 21.9, 0.03); put(*pop(700), 22.5, 0.03)
irn = int(0.9 * SR); it = np.arange(irn) / SR; ir = lp(rng.normal(0, 1, irn), 5000) * np.exp(-it * 7); ir /= np.sqrt((ir ** 2).sum())
L = L + 0.25 * fftconvolve(L, ir)[:N]; R = R + 0.25 * fftconvolve(R, ir)[:N]
y = np.stack([hp(L, 35), hp(R, 35)], 1); y = y / (np.abs(y).max() + 1e-9) * 0.6
sf.write(OUT, y, SR); print("sfx ok")
