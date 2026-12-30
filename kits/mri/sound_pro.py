"""Thozez sound kit (Dec 26): warm music bed + soft tuned sound design + clean mix.
usage: python3 sound_pro.py <video_noaudio.mp4> <out.mp4>. Cues live in cues.py (per video)."""
import numpy as np, soundfile as sf, sys, json, subprocess, re
from scipy.signal import butter, sosfiltfilt, sosfilt, fftconvolve
from cues import DUR, GLIDES, MORPHS, HITS, SPARKLES, BELLS, SCANS, ENERGY, BRIGHT, TICKS
SR = 48000; N = int(SR * DUR); rng = np.random.default_rng(46); BPM = 124; BEAT = 60 / BPM; BAR = 4 * BEAT
CH = [[57, 60, 64, 67], [53, 57, 60, 64], [48, 55, 60, 64], [55, 59, 62, 67]]; BASS = [33, 29, 36, 31]   # Am7 Fmaj7 C G
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def lp(x, f, o=2): return sosfilt(butter(o, f, "low", fs=SR, output="sos"), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, "high", fs=SR, output="sos"), x)
def bp(x, a, b): return hp(lp(x, b), a)
def cv(t, p): return np.interp(t, [a for a, _ in p], [b for _, b in p])
def ss(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
class Bus:
    def __init__(s): s.b = np.zeros((N + SR * 4, 2))
    def add(s, x, t0, g=1.0, pan=0.0):
        """mono or stereo in; equal-power pan (number or curve)"""
        i = int(round(t0 * SR)); x = np.asarray(x)
        if i < 0: x = x[-i:]; i = 0
        if i >= N: return
        if x.ndim == 1:
            a = (np.asarray(pan) + 1) * np.pi / 4; x = np.stack([x * np.cos(a), x * np.sin(a)], 1)
        n = min(len(x), len(s.b) - i); s.b[i:i + n] += x[:n] * g
def hall(x, d=2.2, wet=0.3, lo=220, hi=5200, pre=0.022, seed=1):
    r = np.random.default_rng(seed); n = int(d * SR); t = np.arange(n) / SR; out = np.zeros_like(x)
    for c in range(2):
        ir = r.normal(0, 1, n) * np.exp(-t * 6.0 / d) * ss(t / 0.03); ir = hp(lp(ir, hi), lo); ir /= np.sqrt((ir ** 2).sum()); ir = np.concatenate([np.zeros(int(pre * SR)), ir])
        out[:, c] = fftconvolve(x[:, c] * 0.75 + x[:, 1 - c] * 0.25, ir)[:len(x)]
    return x + wet * out
# ---------------- music: felt keys, wide pad, round bass, very soft pulse ----------------
MU, DR = Bus(), Bus()
def felt(m, vel, bright):
    n = int(1.9 * SR); t = np.arange(n) / SR; f = hz(m); s = 0
    for h, a, d in ((1, 1, 2.6), (2, 0.34, 4.5), (3, 0.10, 7), (4, 0.04, 10)): s = s + a * np.sin(2 * np.pi * f * h * (1 + 0.0004 * h * h) * t) * np.exp(-t * d)
    s = s * ss(t / 0.012); s += 0.05 * bp(rng.normal(0, 1, n), 200, 900) * np.exp(-t * 45) * ss(t / 0.004)
    return lp(s, bright) * vel
def pad(ch, d):
    n = int(d * SR); t = np.arange(n) / SR; out = np.zeros((n, 2)); e = ss(t / 0.9) * ss((d - t) / 0.9)
    for k, m in enumerate(ch):
        for q, det in enumerate((-0.07, -0.02, 0.03, 0.08)):
            f = hz(m + det); s = sum(np.sin(2 * np.pi * f * h * t + rng.uniform(0, 6.3)) / h ** 2.0 for h in range(1, 6)); p = (-0.8, 0.5, -0.4, 0.8)[q]; a = (p + 1) * np.pi / 4; out += np.stack([s * np.cos(a), s * np.sin(a)], 1)
    return np.stack([lp(out[:, c], 1500) for c in range(2)], 1) * e[:, None]
k = 0; t0 = 0.0
while t0 < DUR:
    c = CH[k % 4]; en = cv(t0, ENERGY); MU.add(pad(c, BAR + 0.9), t0 - (0.45 if k else 0), 0.0075 * en)
    n = int((BAR + 0.12) * SR); t = np.arange(n) / SR; f = hz(BASS[k % 4]); b = (np.sin(2 * np.pi * f * t) + 0.28 * np.sin(4 * np.pi * f * t) + 0.08 * np.sin(6 * np.pi * f * t)) * ss(t / 0.05) * ss((BAR + 0.12 - t) / 0.15) * (0.75 + 0.25 * np.exp(-t * 1.6)); MU.add(b, t0, 0.085 * en)
    for s, (q, up, v) in enumerate(((0, 0, 1), (2, 0, .6), (1, 12, .7), (3, 0, .55), (2, 0, .8), (0, 12, .6), (3, 0, .65), (1, 12, .5))):
        tt = t0 + s * BEAT / 2 + rng.normal(0, 0.004)
        if 0 <= tt < DUR - 1.6: MU.add(felt(c[q] + up, v * rng.uniform(0.85, 1.05), cv(tt, BRIGHT)), tt, 0.050 * cv(tt, ENERGY), 0.35 * np.sin(s * 1.7))
    t0 += BAR; k += 1
def kick(): n = int(0.4 * SR); t = np.arange(n) / SR; return lp(np.sin(2 * np.pi * np.cumsum(47 + 38 * np.exp(-t * 26)) / SR) * np.exp(-t * 8.5) * ss(t / 0.006), 220)
def shaker(): n = int(0.11 * SR); t = np.arange(n) / SR; return bp(rng.normal(0, 1, n), 3800, 8500) * ss(t / 0.022) * np.exp(-t * 42)
K = kick(); kt = []; t = 0.0; i = 0
while t < DUR - 1.8:
    en = cv(t, ENERGY)
    if en > 0.72: DR.add(K, t, 0.24 * en); kt.append(t)
    DR.add(shaker(), t + BEAT / 2, 0.016 * en, 0.35); DR.add(shaker(), t + BEAT * 0.75, 0.007 * en, -0.35); t += BEAT; i += 1
tt = np.arange(len(MU.b)) / SR; duck = np.ones(len(tt))
for q in kt: j = int(q * SR); n = int(0.36 * SR); u = np.arange(n) / SR; duck[j:j + n] = np.minimum(duck[j:j + n], 1 - 0.22 * ss(u / 0.02) * (1 - ss((u - 0.03) / 0.32)))
music = hall(MU.b * duck[:, None], 2.6, 0.38) + hall(DR.b, 0.9, 0.12, seed=3)
# ---------------- sound design, tuned to the chord that is playing ----------------
FX = Bus()
def root_at(t): return BASS[int(t / BAR) % 4]
def whoosh(d, c0=260, c1=1100, p0=-0.6, p1=0.6, peak=0.55):
    """air: pink noise through five overlapping bands whose centre rises and falls, moving across the stereo field"""
    n = int(d * SR); x = np.arange(n) / n; F = np.fft.rfft(rng.normal(0, 1, (2, n)), axis=1); fr = np.maximum(np.fft.rfftfreq(n, 1 / SR), 30); w = np.fft.irfft(F / np.sqrt(fr), n, axis=1); w /= w.std()
    e = np.where(x < peak, ss(x / peak) ** 1.6, ss((1 - x) / (1 - peak)) ** 1.4); cen = np.log2(c0 + (c1 - c0) * np.sin(np.pi * np.clip(x, 0, 1)) ** 1.5); out = np.zeros((n, 2))
    for fc in 180 * 2.0 ** np.arange(0, 4.6, 0.75):
        g = np.exp(-((np.log2(fc) - cen) / 0.75) ** 2)
        for c in range(2): out[:, c] += bp(w[c], fc / 1.35, fc * 1.35) * g
    p = (p0 + (p1 - p0) * ss(x) + 1) * np.pi / 4; out[:, 0] *= np.cos(p) * e; out[:, 1] *= np.sin(p) * e; return out / (np.abs(out).max() + 1e-9)
def bump(m, d=0.75):
    n = int(d * SR); t = np.arange(n) / SR; f = hz(m + 12) * (1 + 0.10 * np.exp(-t * 22)); s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 6.5) * ss(t / 0.018)
    return lp(s + 0.22 * bp(rng.normal(0, 1, n), 90, 380) * np.exp(-t * 20) * ss(t / 0.012), 520) * ss((d - t) / 0.12)
def bell(m, d=2.4):
    n = int(d * SR); t = np.arange(n) / SR; f = hz(m); s = sum(a * np.sin(2 * np.pi * f * r * t + r) * np.exp(-t * q) for r, a, q in ((1, 1, 1.9), (2.0, 0.3, 3.2), (3.01, 0.09, 5.5))); return lp(s * ss(t / 0.02), 3600) * ss((d - t) / 0.4)
def sparkle(t0, d, dens, g, p0=0.0, spread=0.8, lo=76, hi=93):
    """glowing dots: many tiny soft notes from the playing chord, denser in the middle"""
    for _ in range(int(d * dens)):
        u = rng.beta(2.2, 2.2); tm = t0 + u * d; c = CH[int(max(tm, 0) / BAR) % 4]; pool = [m + 12 * o for m in c for o in range(1, 5) if lo <= m + 12 * o <= hi]; f = hz(pool[rng.integers(len(pool))])
        n = int(rng.uniform(0.10, 0.26) * SR); t = np.arange(n) / SR; s = np.sin(2 * np.pi * f * t) * np.hanning(n) ** 1.3; FX.add(s, tm, g * rng.uniform(0.35, 1) * (hz(84) / f) ** 0.6, np.clip(p0 + rng.uniform(-spread, spread), -1, 1))
def scan(d):
    n = int(d * SR); t = np.arange(n) / SR; x = t / d; out = np.zeros((n, 2))
    for q, m in enumerate((57, 64, 69, 76)): 
        for c in range(2): out[:, c] += np.sin(2 * np.pi * hz(m + (0.05 if c else -0.05)) * t + q) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.7 * t + q + c)) / (1 + q * 0.7)
    return out * (np.sin(np.pi * x) ** 1.5)[:, None] / 2.5
for i, (t, d) in enumerate(GLIDES): s = 1 if i % 2 else -1; FX.add(whoosh(d, 220, 900, -0.55 * s, 0.55 * s), t - 0.30, 0.085)
for t, d in MORPHS: FX.add(whoosh(d + 0.5, 300, 1500, 0.4, -0.4, 0.5), t - 0.15, 0.055); sparkle(t, d + 0.35, 46, 0.011)
for t, g in HITS: FX.add(bump(root_at(t)), t, 0.20 * g)
for a in SPARKLES: sparkle(*a)
for t, notes, g in BELLS:
    for j, m in enumerate(notes): FX.add(bell(m), t + 0.07 * j, 0.030 * g, (-0.35, 0.0, 0.35, 0.1)[j % 4])
for t, d, g in SCANS: FX.add(scan(d), t, 0.034 * g)
def tock(g, up):
    """the machine's own sound: a small rounded wooden-metal tap, never sharp"""
    n = int(.16 * SR); t = np.arange(n) / SR; f = 2350 if up else 1900
    s = np.sin(2 * np.pi * f * t) * np.exp(-t * 95) + .55 * np.sin(2 * np.pi * f * 1.62 * t) * np.exp(-t * 130) + .8 * np.sin(2 * np.pi * 310 * t) * np.exp(-t * 75) * .55 + .6 * bp(rng.normal(0, 1, n), 1500, 4200) * np.exp(-t * 170)
    return lp(s * ss(t / .0016), 5200) * g
for t, g, up in TICKS: FX.add(tock(g, up), t, .16, .12 if up else -.08)
fx = hall(FX.b, 2.0, 0.45, 260, 4800, 0.03, 7)
fx = np.stack([hp(fx[:, c], 38) for c in range(2)], 1)
# ---------------- voice: clean, warm, even ----------------
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "narration.wav", "-af", "aresample=48000,highpass=f=75,equalizer=f=240:t=q:w=1.1:g=-2,equalizer=f=3000:t=q:w=1.4:g=-2.0,equalizer=f=6500:t=q:w=1.2:g=-1.5,equalizer=f=150:t=q:w=1:g=1.2,deesser=i=0.5,lowpass=f=11500,acompressor=threshold=0.09:ratio=2.6:attack=12:release=160:makeup=1.6", "-ac", "1", "voice_pro.wav"], check=True)
v, _ = sf.read("voice_pro.wav"); vo = np.zeros(len(music)); vo[:min(len(v), len(vo))] = v[:len(vo)]; room = hall(np.stack([vo, vo], 1), 0.55, 0.07, 300, 6000, 0.012, 11)
e = np.sqrt(np.maximum(sosfiltfilt(butter(2, 5, "low", fs=SR, output="sos"), vo ** 2), 0)); act = ss((e - 0.012) / 0.05)
rel = np.copy(act); a_ = np.exp(-1 / (0.42 * SR))       # smooth look-ahead ducking: falls before the word, returns slowly
for j in range(1, len(rel)): rel[j] = max(act[j], rel[j - 1] * a_)
rel = np.roll(sosfiltfilt(butter(1, 3, "low", fs=SR, output="sos"), rel), -int(0.06 * SR)); rel = np.clip(rel, 0, 1)[:, None]
mid = np.stack([bp(music[:, c], 1400, 4500) for c in range(2)], 1); music = music - 0.45 * mid * rel      # leave room for the voice
def rms(x): return np.sqrt((x[:N] ** 2).mean())
vr = np.sqrt((vo[:N][act[:N] > 0.5] ** 2).mean()); db = lambda d: 10 ** (d / 20)
music *= vr * db(-15.0) / rms(music); fx *= vr * db(-19.5) / rms(fx)
mix = room + music * (1 - 0.30 * rel) + fx * (1 - 0.18 * rel); mix = mix[:N]
f = np.ones(N); f[:int(0.03 * SR)] = ss(np.linspace(0, 1, int(0.03 * SR))); m = int(0.9 * SR); f[-m:] = ss(np.linspace(1, 0, m)); mix *= f[:, None]
for nme, x in (("music", music), ("fx", fx)): sf.write(f"stem_{nme}.wav", x[:N], SR)
sf.write("mix.wav", mix / np.abs(mix).max() * 0.7, SR, subtype="FLOAT")
def lufs(p): r = subprocess.run(["ffmpeg", "-hide_banner", "-i", p, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr; r = r[r.rindex("Summary"):]; return float(re.search(r"I:\s+(-?[\d.]+)", r)[1]), float(re.search(r"Peak:\s+(-?[\d.]+)", r)[1]), float(re.search(r"LRA:\s+([\d.]+)", r)[1])
g = -14.0 - lufs("mix.wav")[0]
for _ in range(2):        # constant gain + gentle limiter, so nothing pumps
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "mix.wav", "-af", f"volume={g}dB,aresample=192000,alimiter=limit=0.80:attack=6:release=120:level=false,aresample=48000", "master.wav"], check=True); r = lufs("master.wav"); g += -14.0 - r[0]
print("master LUFS/peak/LRA", r)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", sys.argv[1], "-i", "master.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-t", str(DUR), "-movflags", "+faststart", sys.argv[2]], check=True)
print("aac", lufs(sys.argv[2]))
