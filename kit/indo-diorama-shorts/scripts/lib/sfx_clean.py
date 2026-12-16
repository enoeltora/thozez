import json, numpy as np, soundfile as sf, sys
from scipy.signal import butter, sosfilt, fftconvolve
SR = 48000
W = json.load(open(sys.argv[1])); DUR = float(sys.argv[2]); OUT = sys.argv[3]
N = int(SR * DUR); L = np.zeros(N); R = np.zeros(N); rng = np.random.default_rng(11)
words = [(w[0].lower().strip(".,?:!"), w[1], w[2]) for w in W]
def find(word, nth=0):
    hits = [w for w in words if w[0] == word]; return hits[nth][1] if len(hits) > nth else None
SCENE_WORDS = [("on", 0), ("europa", 0), ("its", 0), ("flying", 0), ("so", 0), ("earth", 1), ("as", 0), ("and", 1), ("it's", 0), ("next", 0)]
S = [find(w, n) for w, n in SCENE_WORDS]
BIG = [find("stole"), find("europa", 1), find("fuel"), find("assist"), find("drags"), find("faster"), find("jupiter", 0), find("slingshot")]
SOFT = [find("thousand"), find("thirty"), find("tiny"), find("mars")]
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], "band", fs=SR, output="sos"), x)
def lp(x, f, o=2): return sosfilt(butter(o, f, "low", fs=SR, output="sos"), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, "high", fs=SR, output="sos"), x)
def put(sig_l, sig_r, t0, g=1.0):
    if t0 is None: return
    i = int(t0 * SR); i = max(0, i)
    j = min(N, i + len(sig_l)); L[i:j] += sig_l[:j - i] * g; R[i:j] += sig_r[:j - i] * g
def whoosh(d=0.7):
    n = int(d * SR); tt = np.linspace(0, 1, n); x = rng.normal(0, 1, n)
    low = bp(x, 250, 900); high = bp(x, 900, 3200)
    sweep = np.sin(np.pi * tt) ** 2
    y = low * (1 - sweep) + high * sweep * 0.8
    env = np.sin(np.pi * tt) ** 2.2
    y = y * env / (np.abs(y).max() + 1e-9)
    pan = np.linspace(-0.8, 0.8, n)
    return y * np.sqrt(0.5 * (1 - pan)), y * np.sqrt(0.5 * (1 + pan))
def impact(strength=1.0):
    n = int(0.9 * SR); tt = np.arange(n) / SR
    f = 42 + 38 * np.exp(-tt * 14); body = np.sin(2 * np.pi * np.cumsum(f) / SR)
    env = np.minimum(1, tt / 0.004) * np.exp(-tt * 5.5)
    air = lp(rng.normal(0, 1, n), 1800) * np.minimum(1, tt / 0.006) * np.exp(-tt * 18) * 0.5
    y = (body * env + air) * strength; y /= np.abs(y).max() + 1e-9
    return y, y
def riser(d=1.8):
    n = int(d * SR); tt = np.linspace(0, 1, n); x = rng.normal(0, 1, n)
    nz = lp(hp(x, 400), 2500) * tt ** 2.5
    tone = np.sin(2 * np.pi * np.cumsum(180 + 420 * tt ** 2) / SR) * 0.25 * tt ** 2
    y = nz / (np.abs(nz).max() + 1e-9) + tone
    y *= np.minimum(1, (1 - tt) / 0.03)  # no abrupt end
    return y * 0.95, y
for s in S[1:]: put(*whoosh(0.7), s - 0.38, 0.32)
for b in BIG: put(*impact(1.0), b, 0.55)
for b in SOFT: put(*impact(0.6), b, 0.32)
put(*riser(1.8), find("drags") - 1.8, 0.28)
put(*riser(2.0), find("slingshot") - 2.0, 0.3)
put(*whoosh(1.1), 0.0, 0.3)
# light shared room for cohesion
irn = int(0.9 * SR); it = np.arange(irn) / SR; ir = lp(rng.normal(0, 1, irn), 5000) * np.exp(-it * 7); ir /= np.sqrt((ir ** 2).sum())
L = L + 0.25 * fftconvolve(L, ir)[:N]; R = R + 0.25 * fftconvolve(R, ir)[:N]
y = np.stack([hp(L, 35), hp(R, 35)], 1); y = y / (np.abs(y).max() + 1e-9) * 0.7
sf.write(OUT, y, SR); json.dump({"S": S, "BIG": BIG, "SOFT": SOFT}, open(OUT + ".json", "w")); print("S", [round(x, 2) for x in S])
