"""THOZEZ idn sound engine: calm cinematic bed + soft tuned SFX + broadcast-style mix.
usage: python3 sound.py cues.py voice.wav final.wav      (cues.py: T, BPM, KEY, PROG, SECTIONS, CUES)"""
import sys, subprocess, re, runpy, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve, lfilter, stft, istft
SR = 48000; tt = lambda d: np.arange(int(d * SR)) / SR; mid = lambda m: 440 * 2 ** ((m - 69) / 12); db = lambda x: 10 ** (x / 20)
def filt(x, kind, f, o=2, ax=0): return sosfilt(butter(o, f, kind, fs=SR, output="sos"), x, axis=ax)
def peq(x, f, g, q=1.0, ax=0):
    A = 10 ** (g / 40); w = 2 * np.pi * f / SR; a = np.sin(w) / 2 / q; c = np.cos(w); b_ = np.array([1 + a * A, -2 * c, 1 - a * A]); a_ = np.array([1 + a / A, -2 * c, 1 - a / A]); return lfilter(b_ / a_[0], a_ / a_[0], x, axis=ax)
def edge(x, a, r):                      # raised-cosine attack and release: nothing ever starts or stops with a click
    x = x.copy(); n = max(2, int(a * SR)); m = max(2, int(r * SR)); n = min(n, len(x)); m = min(m, len(x)); s = (lambda k: .5 - .5 * np.cos(np.pi * np.arange(k) / k)); sh = (slice(None),) + (None,) * (x.ndim - 1); x[:n] *= s(n)[sh]; x[-m:] *= s(m)[::-1][sh]; return x
def env(x, at, rl, step=48):            # smooth attack/release follower at 1 kHz
    r = np.sqrt(np.convolve(x ** 2, np.ones(480) / 480, "same")[::step]); o = np.zeros_like(r); y = 0; ka, kr = np.exp(-step / SR / at), np.exp(-step / SR / rl)
    for i, v in enumerate(r): k = ka if v > y else kr; y = k * y + (1 - k) * v; o[i] = y
    return np.interp(np.arange(len(x)), np.arange(len(r)) * step, o)
def reverb(rt=1.8, pre=.022, seed=1):   # natural stereo tail: highs die first
    g = np.random.default_rng(seed); n = int(rt * 1.2 * SR); t = np.arange(n) / SR; ir = np.zeros((n, 2))
    for lo, hi, k in ((120, 500, 1.), (500, 2000, .8), (2000, 6500, .42)):
        ir += filt(g.normal(size=(n, 2)), "bandpass", (lo, hi)) * np.exp(-6.9 * t / (rt * k))[:, None]
    ir = edge(ir, .012, .05); ir = np.vstack([np.zeros((int(pre * SR), 2)), ir]); return ir / np.sqrt((ir ** 2).sum(0)).mean()
class Bus:
    def __init__(s, T): s.n = int(T * SR); s.dry = np.zeros((s.n, 2)); s.wet = np.zeros((s.n, 2))
    def add(s, x, t, g=1., pan=0., send=.2):
        if x.ndim == 1: a = (pan + 1) * np.pi / 4; x = np.stack([x * np.cos(a), x * np.sin(a)], 1) * 1.414
        i = int(round(t * SR))
        if i < 0: x = x[-i:]; i = 0
        x = x[:max(0, s.n - i)]; s.dry[i:i + len(x)] += x * g; s.wet[i:i + len(x)] += x * g * send
    def out(s, ir): return s.dry + np.stack([fftconvolve(s.wet[:, c], ir[:, c])[:s.n] for c in (0, 1)], 1)
# ---------- instruments ----------
def piano(m, v=.7, d=2.6):              # felt piano: soft hammer, dark, long
    f = mid(m); t = tt(d); x = 0
    for k in range(1, 9):
        fk = f * k * np.sqrt(1 + .0004 * k * k)
        if fk > 7000: break
        x = x + np.sin(2 * np.pi * fk * t + k) * np.exp(-t * (1.1 + .75 * k) * (f / 260) ** .35) * k ** (-1.55 - .9 * (1 - v))
    return edge(x, .011, .35) * v * .5
def mallet(m, v=.6):                    # soft marimba
    f = mid(m); t = tt(1.1); return edge(np.sin(2 * np.pi * f * t) * np.exp(-t * 6.5) + .16 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t * 17), .009, .2) * v * .55
def pad(ms, d, a=1.3, r=1.6, seed=0):
    g = np.random.default_rng(seed); t = tt(d + r); o = np.zeros((len(t), 2))
    for m in ms:
        for j in range(4):
            f = mid(m) * (1 + g.normal(0, .0016)); ph = g.uniform(0, 6.28); wob = .004 * np.sin(2 * np.pi * g.uniform(.12, .3) * t + ph)
            x = sum(np.sin(k * (2 * np.pi * f * t + ph + wob * 60)) / k ** 1.9 for k in range(1, 6)); p = (j / 3 * 2 - 1) * .8; an = (p + 1) * np.pi / 4; o[:, 0] += x * np.cos(an); o[:, 1] += x * np.sin(an)
    return edge(filt(o, "lowpass", 1700), a, r) / len(ms) * .22
def sub(m, d): t = tt(d); f = mid(m); return edge(np.sin(2 * np.pi * f * t) + .22 * np.sin(4 * np.pi * f * t), .05, .14) * .5
def kick(): t = tt(.5); return edge(np.sin(2 * np.pi * (47 * t + 2.1 * (1 - np.exp(-22 * t)))) * np.exp(-8 * t), .006, .1)
def shaker(g, d=.11): t = tt(d); return edge(filt(g.normal(size=len(t)), "bandpass", (4200, 8500)), d * .45, d * .5) * .16
# ---------- effects: all rounded, all in key ----------
def whoosh(d, pk, g, lo=220, hi=1300, p0=-.5, p1=.5):   # filtered air that sweeps up and past the listener
    n = int(d * SR); f, ts, Z = stft(g.normal(size=n + SR // 4), SR, nperseg=2048); u = np.clip(ts / d, 0, 1); c = np.where(u < pk, u / pk, 1 - (u - pk) / (1 - pk)); c = c * c * (3 - 2 * c)
    fc = np.exp(np.log(lo) + (np.log(hi) - np.log(lo)) * c); Z *= np.exp(-.5 * (np.log(np.maximum(f, 20)[:, None] / fc[None]) / .55) ** 2); x = istft(Z, SR, nperseg=2048)[1][:n]; x = x / (np.abs(x).max() + 1e-9)
    v = np.linspace(0, 1, n); e = np.where(v < pk, np.sin(np.pi / 2 * v / pk) ** 2.2, np.cos(np.pi / 2 * (v - pk) / (1 - pk)) ** 2); a = (p0 + (p1 - p0) * v + 1) * np.pi / 4; return edge(np.stack([x * e * np.cos(a), x * e * np.sin(a)], 1), .02, .05)
def impact(g, root=40):                 # felt more than heard
    t = tt(1.4); f = mid(root - 12) if root > 38 else mid(root); x = np.sin(2 * np.pi * (f * t + .9 * (1 - np.exp(-11 * t)))) * np.exp(-3.6 * t); return edge(x, .014, .3) + .5 * edge(filt(g.normal(size=len(t)), "bandpass", (90, 380)) * np.exp(-6 * t), .035, .3)
def chime(m): t = tt(3.); f = mid(m); return edge((np.sin(2 * np.pi * f * t) + .30 * np.sin(2 * np.pi * f * 2.002 * t) * np.exp(-t * 2) + .10 * np.sin(2 * np.pi * f * 3.01 * t) * np.exp(-t * 4)) * np.exp(-t * 2.1), .016, .5) * .5
def swell(ms, d): return pad(ms, d, a=d * .92, r=.45, seed=9) * 2.4
def rumble(d, g): x = filt(g.normal(size=(int(d * SR), 2)), "bandpass", (55, 260)); return edge(x * (1 + .15 * np.sin(2 * np.pi * 1.7 * tt(d)))[:, None], d * .35, d * .4) * .9
def bubbles(d, g, n=16):
    o = np.zeros((int((d + .4) * SR), 2))
    for _ in range(n):
        t = tt(.17); f = g.uniform(330, 820); x = edge(np.sin(2 * np.pi * f * (t + 1.5 * t * t)) * np.exp(-t * 20), .014, .05) * g.uniform(.3, 1); a = g.uniform(.15, .85) * np.pi / 2; i = int(d * g.random() * SR); o[i:i + len(x), 0] += x * np.cos(a); o[i:i + len(x), 1] += x * np.sin(a)
    return o * .4
def crack(g):                           # joint pop or latch: round, woody, soft edge (12 ms), nothing above 1.6 kHz
    t = tt(.34); x = np.zeros(len(t))
    for d, f, k in ((0, 520, 1.), (.032, 430, .45)):
        n = int(d * SR); u = t[:len(t) - n]; x[n:] += edge(np.sin(2 * np.pi * f * u * (1 - .35 * u)) * np.exp(-u * 42) + .16 * filt(g.normal(size=len(u)), "lowpass", 1300) * np.exp(-u * 45), .012, .08) * k
    return x + .9 * edge(np.sin(2 * np.pi * 98 * t) * np.exp(-t * 15), .014, .08)
def land(g, m):                         # a part settling into place: felt thud + a quiet wooden note in key
    t = tt(.5); x = edge(np.sin(2 * np.pi * 92 * t * (1 - .12 * t)) * np.exp(-t * 13), .016, .12) + .22 * edge(filt(g.normal(size=len(t)), "bandpass", (180, 900)) * np.exp(-t * 26), .014, .1); y = mallet(m, .5) * .5; n = max(len(x), len(y)); return np.pad(x, (0, n - len(x))) + np.pad(y, (0, n - len(y)))
def sfx_assemble(times, d=.72, db=-9.):  # cues that follow assemble(): the air swells and peaks when the part is fastest, then a soft landing
    return [c for i, t in enumerate(times) for c in (("whoosh", t - d * .56, {"d": d * 1.35, "peak": .5, "db": db - 1.5 * (i % 2), "lo": 160, "hi": 760}), ("land", t - .03, {"n": 3 + i % 6, "db": -4}))]
def build(C):
    T, BPM, KEY, PROG, SEC, CUES = (C[k] for k in ("T", "BPM", "KEY", "PROG", "SECTIONS", "CUES")); g = np.random.default_rng(C.get("SEED", 7)); B = 60 / BPM; N = int(T * SR); hall, room = reverb(2.2, .028, 3), reverb(1.1, .015, 4); base = int(KEY); t_ = np.arange(N) / SR
    e = np.interp(t_, np.arange(0, T + .05, .05), [next((q for a, b, q in SEC if a <= u < b), .4) for u in np.arange(0, T + .05, .05)]); w = np.hanning(int(1.4 * SR)); E = np.convolve(np.pad(e, len(w) // 2, "edge"), w / w.sum(), "same")[len(w) // 2:][:N]
    lay = {k: Bus(T) for k in ("pad", "keys", "mal", "drum", "sub")}; bar = 4 * B; penta = [0, 2, 4, 7, 9] if C.get("MODE", "min") == "maj" else [0, 3, 5, 7, 10]
    for i in range(int(np.ceil(T / bar))):
        r, ch = PROG[i % len(PROG)]; t0 = i * bar; ch = [base + r + x for x in ch]; d = min(bar, T - t0)
        lay["pad"].add(pad([c_ + 12 for c_ in ch], d, seed=i), t0 - (.6 if i else 0), 1, send=.35)
        for b in (0, 2): lay["sub"].add(sub(base + r - 12 + (12 if base + r - 12 < 28 else 0), 2 * B * .94), t0 + b * B, 1, send=0)
        for k, (b, n) in enumerate(((0, 0), (1.5, 2), (2.5, 1), (3.5, 3))): lay["keys"].add(piano(ch[n % len(ch)] + 12, .62 + .12 * g.random()), t0 + b * B + g.normal(0, .006), .9, (-.3, .25, -.1, .35)[k], .4)
        for k in range(8): lay["mal"].add(mallet(ch[(k * 3 + i) % len(ch)] + (24 if k % 3 == 1 else 12), .42 + .16 * (k % 2 == 0)), t0 + k * B / 2 + g.normal(0, .004), .7, .5 * np.sin(k * 1.9 + i), .35)
        for b in range(4): lay["drum"].add(kick(), t0 + b * B, .8 if b % 2 == 0 else .55, send=.03); lay["drum"].add(shaker(g), t0 + (b + .5) * B, .8, .3, .15); lay["drum"].add(shaker(g, .08), t0 + (b + .25) * B, .35, -.3, .15); lay["drum"].add(shaker(g, .08), t0 + (b + .75) * B, .4, -.3, .15)
    gate = lambda lo, hi: np.clip((E - lo) / (hi - lo), 0, 1)[:, None]
    mus = lay["pad"].out(hall) * .9 + lay["keys"].out(hall) * gate(.05, .3) + lay["mal"].out(hall) * gate(.3, .6) * .8 + lay["sub"].out(hall) * gate(.2, .5) * .7 + lay["drum"].out(room) * gate(.5, .85) * .6
    mus = filt(filt(mus, "highpass", 32), "lowpass", 11000); mus = edge(mus, .08, .5)
    fx = Bus(T); key = lambda n: base + 24 + 12 * (n // 5) + penta[n % 5]
    for c in CUES:
        k, t = c[0], c[1]; o = dict(c[2]) if len(c) > 2 else {}; v = db(o.get("db", 0) + g.normal(0, .5)); p = o.get("pan", 0.)
        if k == "whoosh": d, pk = o.get("d", 1.2), o.get("peak", .6); s = 1 if g.random() > .5 else -1; fx.add(whoosh(d, pk, g, o.get("lo", 190), o.get("hi", 1000), p0=-.55 * s, p1=.55 * s), t - d * pk, .34 * v, send=.45)
        elif k == "impact": fx.add(impact(g, base), t, .55 * v, send=.25)
        elif k == "chime": fx.add(chime(key(o.get("n", 7)) + 12), t, .16 * v, p, .8)
        elif k == "tick": fx.add(mallet(key(o.get("n", 5)), .8), t, .34 * v, p, .35)
        elif k == "land": fx.add(land(g, key(o.get("n", 5))), t, .42 * v, p, .32)
        elif k == "swell": d = o.get("d", 1.5); fx.add(swell([base + 12, base + 19, base + 24], d), t - d, .5 * v, send=.5)
        elif k == "rumble": fx.add(rumble(o.get("d", 2.), g), t, .35 * v, send=.2)
        elif k == "bubbles": fx.add(bubbles(o.get("d", 1.5), g, o.get("n", 16)), t, .55 * v, send=.45)
        elif k == "crack": fx.add(crack(g), t, .50 * v, p, .30)
        elif k == "wav": x, _ = sf.read(o["file"]); fx.add(edge(x, .01, .05), t, v, p, .25)
    return mus, filt(filt(fx.out(hall), "highpass", 35), "lowpass", 5200), E
def mix(C, vpath, out):                # vpath "none" = no narration (test clips): music and effects only, nothing is boosted
    quiet = vpath == "none"; v, sr = (np.random.default_rng(0).normal(size=int(C["T"] * SR)), SR) if quiet else sf.read(vpath); assert quiet or np.abs(v).max() > .01, "the voice file is silent: use none"; assert sr == SR; v = v if v.ndim == 1 else v.mean(1); mus, fx, E = build(C); N = len(mus); v = np.pad(v, (0, max(0, N - len(v))))[:N]
    v = filt(v, "highpass", 80); v = peq(peq(v, 270, -2.2, 1.1), 3400, 1.6, .9); s = sosfiltfilt(butter(2, (5200, 9500), "bandpass", fs=SR, output="sos"), v); es = env(s, .003, .06); th = np.percentile(es[es > 1e-4], 88) if (es > 1e-4).any() else 1; v = v - s * (1 - np.minimum(1, th / (es + 1e-9)) ** .6)   # de-ess
    ev = env(v, .008, .16); act = ev > .08 * ev.max(); ref = np.sqrt((v[act] ** 2).mean()); v = v * np.minimum(1, (ref * .9 / (ev + 1e-9)) ** .55); vr = np.sqrt((v[act] ** 2).mean()); room = reverb(.55, .008, 8); vs = np.stack([v + .045 * fftconvolve(v, room[:, c])[:N] for c in (0, 1)], 1) / vr * (0. if quiet else 1.)
    # music sits under the voice: slow, look-ahead ducking, plus a dip where speech lives
    la = int(.14 * SR); on = np.clip(env(np.r_[v[la:], np.zeros(la)], .09, .5) / (vr * .5), 0, 1); on = on * on * (3 - 2 * on); mr = np.sqrt((mus[int(.5 * SR):-int(.5 * SR)] ** 2).mean()); M = mus / mr
    on = on * (0. if quiet else 1.)
    pres = sosfiltfilt(butter(1, (900, 4200), "bandpass", fs=SR, output="sos"), M, axis=0); M = M - pres * (.38 * on)[:, None]; M = M * db(C.get("MUSIC_DB", -9.5)) * (db(-6.5 * on))[:, None]
    pk = np.sort(np.abs(fx).max(1))[-max(1, N // 2000)]; F = fx / (pk + 1e-9) * db(C.get("FX_DB", -1.5)) * db(-2.5 * on)[:, None]
    x = vs + M + F; e = env(np.abs(x).max(1), .02, .25); th = 1.35 * np.sqrt((x ** 2).mean()); x = x * (np.minimum(1, th / (e + 1e-9)) ** .3)[:, None]; x = edge(x, .012, .22); x *= .5 / np.abs(x).max()
    sf.write("pre.wav", x, SR, subtype="FLOAT"); st = dict(voice_music_db=20 * np.log10(1 / np.sqrt((M[act] ** 2).mean())), pause_music_db=20 * np.log10(np.sqrt((M[~act] ** 2).mean()) + 1e-9), fx_peak_vs_voice_rms_db=20 * np.log10(np.abs(F).max()))
    run = lambda a: subprocess.run(a, shell=True, capture_output=True, text=True).stderr; L = float(re.findall(r"I:\s+([-\d.]+) LUFS", run("ffmpeg -i pre.wav -af ebur128 -f null -"))[-1]); g_ = -14 - L
    for _ in range(3):
        run(f"ffmpeg -y -i pre.wav -af volume={g_:.2f}dB,aresample=192000,alimiter=limit={db(-1.8):.4f}:attack=6:release=120:level=false,aresample=48000 -c:a pcm_s24le {out}"); r = run(f"ffmpeg -i {out} -af ebur128=peak=true -f null -"); I = float(re.findall(r"I:\s+([-\d.]+) LUFS", r)[-1]); g_ += -14 - I
        if abs(I + 14) < .2: break
    print("LUFS", I, "true peak", re.findall(r"Peak:\s+([-\d.]+)", r)[-1], {k: round(float(q), 1) for k, q in st.items()}); return vs, M, F
if __name__ == "__main__": mix(runpy.run_path(sys.argv[1]), sys.argv[2], sys.argv[3])
