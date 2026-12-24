import sys, json, numpy as np, soundfile as sf
sys.argv = [sys.argv[0], "/home/claude/kebiasaan/narration_words.json", "23.2", "/home/claude/kebiasaan/sfx_kebiasaan.wav"]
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
def lub(f=55, g=1.0):
    n = int(0.25 * SR); x = np.arange(n) / SR; fr = f * (1 + 0.6 * np.exp(-x * 30))
    s = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-x * 16) * np.minimum(1, x / 0.004); s = lp(s, 300); return s * g, s * g
def thud():
    n = int(0.5 * SR); x = np.arange(n) / SR; fr = 70 * (1 + 0.7 * np.exp(-x * 25))
    s = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-x * 9) + 0.3 * lp(rng.normal(0, 1, n), 900) * np.exp(-x * 20); return s, s
put(*impact(1.0), 0.0, 0.3); put(*click(2600), 0.0, 0.05); put(*chime(True), 0.05, 0.02)
for tw in (2.03, 5.42, 9.61, 13.55, 17.46, 19.39, 22.35): put(*wind(1.4), tw - 0.2, 0.03)
put(*thud(), 3.95, 0.12); put(*buzz(0.22, 120), 3.8, 0.03)                                          # "21" topples, X slams
for k in range(18): put(*pop(900 + 25 * k), 6.68 + k * 0.21, 0.012)                                 # 18 tiles light
put(*chime(True), 10.4, 0.03)
for k in range(40): put(*beep(1500 + 10 * (k % 7), 0.02), 10.76 + k * 0.09, 0.006)                  # 254 spiral fills fast
put(*hum(3.0, 65), 14.6, 0.04)
for k in range(16):
    if k != 7: put(*pop(600 + 40 * k), 14.6 + 2.6 * (k + 0.5) / 16, 0.015)                          # bars rise
put(*buzz(0.25, 140), 15.74, 0.03)                                                                     # the missed day
for k in range(22): put(*pop(1000 + 30 * (k % 6)), 18.9 + k * 0.13, 0.01)                            # wall fills back to 66
for tc in (6.6, 10.9, 18.5): put(*click(), tc, 0.05)
for tc in (6.63, 10.81, 14.75): put(*pop(1100), tc, 0.03)
put(*pop(700), 21.6, 0.03)
irn = int(0.9 * SR); it = np.arange(irn) / SR; ir = lp(rng.normal(0, 1, irn), 5000) * np.exp(-it * 7); ir /= np.sqrt((ir ** 2).sum())
L = L + 0.25 * fftconvolve(L, ir)[:N]; R = R + 0.25 * fftconvolve(R, ir)[:N]
y = np.stack([hp(L, 35), hp(R, 35)], 1); y = y / (np.abs(y).max() + 1e-9) * 0.6
sf.write(OUT, y, SR); print("sfx ok")
