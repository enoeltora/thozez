# kin.py: moving product-film text. Big words spring in one by one on a plane that has its own camera (slow push, tilt, fly-through), glass labels, button ending.
import math, json, re, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H = 1080, 1920; I_ = "/usr/share/fonts/opentype/inter/InterDisplay-"
_f = {}
def F(w, s):
    k = (w, int(s)); 
    if k not in _f: _f[k] = ImageFont.truetype(I_ + w + ".otf", int(s))
    return _f[k]
def cl(x): return max(0., min(1., x))
def ez(x): x = cl(x); return x * x * x * (x * (6 * x - 15) + 10)
def out(x): x = cl(x); return 1 - (1 - x) ** 4
def spring(x, z=.62, w=11.): # soft overshoot, settles by about 0.55 s
    if x <= 0: return 0.
    wd = w * math.sqrt(1 - z * z); return 1 - math.exp(-z * w * x) * (math.cos(wd * x) + z * w / wd * math.sin(wd * x))
TRK = -.028  # tight letters
def width(s, w, z): return sum(F(w, z).getlength(c) for c in s) + TRK * z * (len(s) - 1)
_g = {}
def glyph(s, w, z):
    """mask of one word with tight tracking; returns mask, left pad, baseline"""
    k = (s, w, z)
    if k not in _g:
        f = F(w, z); p = int(z * .35); m = Image.new("L", (int(width(s, w, z)) + 2 * p, int(z * 1.25) + 2 * p), 0); d = ImageDraw.Draw(m); x = p
        for i, c in enumerate(s):
            g = Image.new("L", m.size, 0); ImageDraw.Draw(g).text((x, p + z), c, font=f, fill=255, anchor="ls"); m = Image.fromarray(np.maximum(np.asarray(m), np.asarray(g))); x += f.getlength(c) + TRK * z
        _g[k] = (np.asarray(m, np.float32) / 255, p, p + z)
    return _g[k]
def grad(h, w, a, b, ang=.35):
    y, x = np.mgrid[0:h, 0:w].astype(np.float32); u = np.clip((x / max(1, w) * math.cos(ang) + y / max(1, h) * math.sin(ang)) / (math.cos(ang) + math.sin(ang)), 0, 1)[..., None]; return np.float32(a) * (1 - u) + np.float32(b) * u
WA, WB = (255, 255, 255), (206, 216, 236); HA, HB = (255, 176, 120), (255, 62, 70)
class Layer: # premultiplied colour + alpha
    def __init__(s, w, h): s.c = np.zeros((h, w, 3), np.float32); s.a = np.zeros((h, w), np.float32)
    def add(s, m, col, x, y, al=1.):
        h, w = m.shape; x, y = int(round(x)), int(round(y)); x0, y0, x1, y1 = max(0, x), max(0, y), min(s.a.shape[1], x + w), min(s.a.shape[0], y + h)
        if x1 <= x0 or y1 <= y0: return
        q = m[y0 - y:y1 - y, x0 - x:x1 - x] * al; c = col[y0 - y:y1 - y, x0 - x:x1 - x] if isinstance(col, np.ndarray) and col.ndim == 3 else np.float32(col); s.c[y0:y1, x0:x1] = s.c[y0:y1, x0:x1] * (1 - q[..., None]) + c * q[..., None]; s.a[y0:y1, x0:x1] = s.a[y0:y1, x0:x1] * (1 - q) + q
def word(L, s, w, z, x, base, u, al, hot, blur):
    m, p, b = glyph(s, w, z); h, wd = m.shape; k = .84 + .16 * u
    if abs(k - 1) > .004: m = cv2.warpAffine(m, np.float32([[k, 0, wd / 2 * (1 - k)], [0, k, b * (1 - k)]]), (wd, h), flags=cv2.INTER_LINEAR)
    if blur > .5: m = cv2.GaussianBlur(m, (0, 0), sigmaX=blur * .35 + .1, sigmaY=blur)
    L.add(m, grad(h, wd, *((HA, HB) if hot else (WA, WB)), .9 if not hot else .2), x - p, base - b + (1 - u) * z * .75, al)
def project(img, L, cx, cy, yaw=0., pit=0., rol=0., sc=1., al=1., blur=0., shadow=.75, f=1500., occ=None):
    """the text plane seen by its own camera"""
    if al < .01: return
    h, w = L.a.shape; a, b, c = map(math.radians, (yaw, pit, rol)); R = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]]) @ np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]]) @ np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
    P = []
    for x, y in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)): v = R @ np.array([x * sc, y * sc, 0.]); q = f / (f + v[2]); P.append((cx + v[0] * q, cy + v[1] * q))
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), np.float32(P)); A = cv2.warpPerspective(L.a, M, (W, H), flags=cv2.INTER_AREA); C = cv2.warpPerspective(L.c, M, (W, H), flags=cv2.INTER_AREA)
    if blur > .6: A = cv2.GaussianBlur(A, (0, 0), blur); C = cv2.GaussianBlur(C, (0, 0), blur)
    if occ is not None: A = A * (1 - occ); C = C * (1 - occ[..., None])
    if shadow: s = cv2.resize(cv2.GaussianBlur(cv2.resize(A, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 9), (W, H)) * shadow * al; s = np.roll(s, 10, 0); s = s if occ is None else s * (1 - occ); img *= 1 - np.clip(s[..., None], 0, .8)
    img *= 1 - A[..., None] * al; img += C * al
def wrap(ws, w, z, mx):
    sp = z * .235; ln = [[]]; x = 0
    for q in ws:
        d = width(q, w, z)
        if ln[-1] and x + d > mx: ln.append([]); x = 0
        ln[-1].append((q, x)); x += d + sp
    return ln
def rr(w, h, r, ss=3): m = Image.new("L", (w * ss, h * ss), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w * ss - 1, h * ss - 1], r * ss, fill=255); return np.asarray(m.resize((w, h), Image.LANCZOS), np.float32) / 255
def glass(img, x, y, w, h, r, al, k=1.):
    """frosted glass panel"""
    cx, cy = x + w / 2, y + h / 2; w2, h2 = max(8, int(w * k)), max(8, int(h * k)); x, y = int(cx - w2 / 2), int(cy - h2 / 2); x = max(4, min(W - w2 - 4, x)); y = max(4, min(H - h2 - 4, y)); R = img[y:y + h2, x:x + w2]; m = rr(w2, h2, min(int(r * k), h2 // 2))[..., None] * al
    b = cv2.GaussianBlur(img[max(0, y - 60):y + h2 + 60, max(0, x - 60):x + w2 + 60], (0, 0), 16); yy, xx = y - max(0, y - 60), x - max(0, x - 60); b = b[yy:yy + h2, xx:xx + w2] * .62 + np.float32((16, 20, 30)); g = np.linspace(20, 0, h2)[:, None, None]; R[:] = R * (1 - m) + np.minimum(255, b + g) * m
    e = m[..., 0] - cv2.erode(m[..., 0], np.ones((3, 3))); R += (e[..., None] * np.linspace(120, 34, h2)[:, None, None]); np.clip(R, 0, 255, out=R); return x, y, w2, h2
def text(img, s, w, z, x, base, col, al):
    m, p, b = glyph(s, w, z); h, wd = m.shape; L = Layer(wd, h); L.add(m, col, 0, 0); x0, y0 = int(x - p), int(base - b); X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x0 + wd), min(H, y0 + h)
    if X1 <= X0 or Y1 <= Y0: return
    R = img[Y0:Y1, X0:X1]; A = L.a[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0][..., None] * al; R[:] = R * (1 - A) + np.float32(col) * A
class Kin:
    def __init__(s, words, cues, total, anch, fps=24, mask=None):
        s.md = mask; s._m = {}; s._pl = {}
        s.c = cues; s.T = total; s.an = anch; s.fps = fps; s.ph = []; cur = []
        for q in words:
            cur.append(q)
            if q[0][-1] in ".?:!" or (q[0][-1] == "," and len(cur) >= 3) or len(cur) >= 7: s.ph.append(cur); cur = []
        if cur: s.ph.append(cur)
        i = 1
        while i < len(s.ph): # no lonely single words
            if len(s.ph[i]) == 1 and s.ph[i - 1][-1][0][-1] not in ".?!": s.ph[i - 1] += s.ph.pop(i)
            else: i += 1
        y = np.arange(H, dtype=np.float32); s.scr = (.60 * np.exp(-((y - 1450) / 260) ** 2))[:, None, None]; s.scT = (.50 * np.exp(-((y - 380) / 270) ** 2))[:, None, None]
        t1 = s.c.TITLE[2] - .15   # decide every position now, so that all parts of the video agree
        for k, p in enumerate(s.ph):
            a0 = p[0][1] - .10; a1 = s.ph[k + 1][0][1] - .10 if k + 1 < len(s.ph) else s.T + 1
            if not (a0 < t1 - .5 and a1 < t1 + .6): s.place(k, max(a0, t1), min(a1, s.T - .1), [q[0] for q in p])
    def raw(s, t):
        i = max(0, min(int(s.T * s.fps) - 1, int(round(t * s.fps))))
        if i not in s._m:
            if len(s._m) > 60: s._m.clear()
            q = cv2.imread(f"{s.md}/m_{i:05d}.png", -1) if s.md else None; s._m[i] = q[..., 3] if q is not None else np.zeros((480, 270), np.uint8)
        return s._m[i]
    def occ(s, t):
        m = cv2.GaussianBlur(cv2.resize(s.raw(t), (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255, (0, 0), 1.6); return np.maximum(m, s.glow) if s.glow is not None else m
    def lab(s, key, name, side, t): # where a label sits
        q = s.P(t, key)
        if not q: return None
        x, y = q; w = int(width(name, "SemiBold", 35)) + 54; h = 70; ex, ey = (x + 70, y - 190) if side == 1 else (x - 40, y + 130) if side == 2 else (x - w * .7, y - 250); return x, y, max(36, min(W - w - 36, ex)), max(200, min(1240, ey)), w, h
    def place(s, k, a0, a1, qs, wt="Bold"):
        """largest size and the calmest open spot for this phrase; a small part may go behind the object"""
        if k in s._pl: return s._pl[k]
        if k in getattr(s.c, 'POS', {}): cx, cy, Z, mx = s.c.POS[k]; s._pl[k] = (0, cx, cy, Z, wrap(qs, wt, Z, mx), 1., 0); return s._pl[k]  # fixed spot, in front
        S_ = np.float32([cv2.resize(s.raw(t), (135, 240), interpolation=cv2.INTER_AREA) for t in np.linspace(a0, a1, 7)]) / 255; M = .65 * S_.mean(0) + .35 * S_.max(0); B = np.zeros_like(M)
        def no(x, y, w, h): B[max(0, int(y / 8)):int((y + h) / 8) + 1, max(0, int(x / 8)):int((x + w) / 8) + 1] = 1
        no(0, 0, W, 196); no(0, 1640, W, 300); no(980, 1000, 100, 700)
        for big, small, b0, b1 in s.c.COUNT:
            if b0 < a1 and b1 > a0: no(40, 190, max(width(big, "Bold", 84), width(small, "Medium", 34)) + 130, 222)
        for key, name, b0, b1, side in s.c.CALL:
            for t in np.linspace(max(a0, b0), min(a1, b1), 3) if b0 < a1 and b1 > a0 else []:
                q = s.lab(key, name, side, t)
                if q: no(q[2] - 16, q[3] - 16, q[4] + 32, q[5] + 32); no(q[0] - 24, q[1] - 24, 48, 48)
        IM = np.pad(np.cumsum(np.cumsum(M, 0), 1), ((1, 0), (1, 0))); IB = np.pad(np.cumsum(np.cumsum(B, 0), 1), ((1, 0), (1, 0))); best = None; pv = s._pl.get(k - 1) if isinstance(k, int) else None
        def su(I, x0, y0, x1, y1): x0, x1 = [int(np.clip(round(v / 8), 0, 135)) for v in (x0, x1)]; y0, y1 = [int(np.clip(round(v / 8), 0, 240)) for v in (y0, y1)]; return (I[y1, x1] - I[y0, x1] - I[y1, x0] + I[y0, x0]) / max(1, (x1 - x0) * (y1 - y0))
        for Z in (88, 80, 72, 66, 60):
            for mx in (760, 560, 400):
                ln = wrap(qs, wt, Z, mx); ws = [l[-1][1] + width(l[-1][0], wt, Z) for l in ln]; bw = max(ws); hh = Z * 1.04 * len(ln)
                if bw > 950 or len(ln) > 4: continue
                for cx in sorted({540, int(70 + bw / 2), int(1010 - bw / 2)}):
                    for cy in range(int(210 + hh / 2), int(1630 - hh / 2), 24):
                        o = b = mo = 0.
                        for j, q in enumerate(ws): y0 = cy - hh / 2 + j * Z * 1.04 + Z * .18; x0 = cx - q / 2; ov = su(IM, x0, y0, x0 + q, y0 + Z * .78); mo = max(mo, ov); o += ov * q; b += su(IB, x0 - 14, y0, x0 + q + 14, y0 + Z * .78) * q
                        o /= sum(ws); b /= sum(ws); sco = Z * .55 - 420 * max(0, o - .012) - 260 * max(0, mo - .04) - 500 * b - abs(cx - 540) * .02 - 5 * abs(len(ln) - 2) - (abs(cy - pv[2]) * .012 if pv else abs(cy - 1000) * .006)
                        if best is None or sco > best[0]: best = (sco, cx, cy, Z, ln, o, b)
        if best[5] > .45: Z = 70; ln = wrap(qs, wt, Z, 760); best = (0, 540, 1470, Z, ln, best[5], 0)   # nothing open: low and in front
        s._pl[k] = best; return best
    def key(s, q): return q.strip(".,?:!").lower() in s.c.EMPH
    def captions(s, img, t, Z=96, CY=1470):
        t1 = s.c.TITLE[2] - .15
        for k, p in enumerate(s.ph):
            a0 = p[0][1] - .10; a1 = s.ph[k + 1][0][1] - .10 if k + 1 < len(s.ph) else s.T + 1
            if t < a0 or t > a1 + .24 or a0 < t1 - .5 and a1 < t1 + .6: continue
            a0 = max(a0, t1); 
            if t < a0: continue
            life = cl((t - a0) / max(.5, a1 - a0)); ex = ez((t - a1 + .05) / .27) if k + 1 < len(s.ph) else 0; en = out((t - a0) / .7); d = 1 if k % 2 else -1
            _, cx, cy, Z, ln, o_, _b = s.place(k, a0, min(a1, s.T - .1), [q[0] for q in p]); hid = o_ <= .45; wd = 1060; hh = int(Z * 1.04 * len(ln) + Z * 1.7); L = Layer(wd, hh); i = 0
            for j, l in enumerate(ln):
                x0 = (wd - (l[-1][1] + width(l[-1][0], "Bold", Z))) / 2
                for q, x in l:
                    u = t - max(p[i][1] - .10, a0 - .02 + .03 * i * (p[i][1] < a0)); v = spring(u); i += 1
                    if u > 0: word(L, q, "Bold", Z, x0 + x, Z * .85 + Z * .87 + j * Z * 1.04, v, cl(u / .16), s.key(q), 15 * (1 - cl(u / .30)) ** 1.5)
            if not hid: img *= 1 - s.scr * min(en, 1 - ex)
            if any(x0 <= t <= x1 for x0, x1 in getattr(s.c, 'SCRIM', [])): yy = np.arange(H, dtype=np.float32); img *= 1 - (.62 * np.exp(-((yy - cy) / (hh * .62)) ** 2) * min(en, 1 - ex))[:, None, None]
            project(img, L, cx, cy - 50 * ex, d * (15 * (1 - en) + 7 - 12 * life), -9 * (1 - en) + 4 - 5 * life, d * 1.2 * (1 - en), (.90 + .10 * en) * (1 + .045 * life) * (1 + .42 * ex), 1 - ex, 13 * ex, .75, 1500., s.occ(t) if hid else None)
    def title(s, img, t):
        sm, big, t1 = s.c.TITLE; ex = ez((t - t1 + .42) / .42)
        if ex >= 1: return
        Z = 84; B = 142; 
        while width(big, "ExtraBold", B) > 940: B -= 6
        while max(width(q, "Bold", Z) for q in sm) > 930: Z -= 4
        wd = 1060; hh = int(Z * 1.06 * len(sm) + B * 1.5 + 90); L = Layer(wd, hh); life = t / t1; n = 0
        for j, l in enumerate(sm):
            x = 46
            for q in l.split(" "): v = spring(t + .62 - .05 * n); word(L, q, "Bold", Z, x, Z * 1.15 + j * Z * 1.06, v, 1, False, 0); x += width(q, "Bold", Z) + Z * .235; n += 1
        v = spring(t + .50 - .05 * n); word(L, big, "ExtraBold", B, 40, Z * 1.15 + (len(sm) - 1) * Z * 1.06 + B * .98, min(1.03, v), 1, True, 0)
        oc = s.occ(t) * (1 - ex); img *= 1 - s.scT * (1 - ex) * (1 - oc[..., None]); project(img, L, W / 2 + 4, 178 + hh / 2 - 30 * ex, -9 + 15 * ez(life), 5 - 7 * ez(life), 0, (1 + .05 * life) * (1 + .75 * ex ** 1.5), 1 - ex, 20 * ex, .75, 1500., oc)
    def P(s, t, k):
        try: return json.load(open(f"{s.an}/a_{min(int(round(t * s.fps)), int(s.T * s.fps) - 1):05d}.json"))["p"][k]
        except Exception: return None
    def labels(s, img, t):
        for key, name, a0, a1, side in s.c.CALL:
            if not a0 <= t <= a1: continue
            q = s.P(t, key)
            if not q: continue
            x, y = q; u = spring(t - a0); o = ez((t - a1 + .25) / .25); al = cl((t - a0) / .18) * (1 - o); w = int(width(name, "SemiBold", 35)) + 54; h = 70; ex, ey = (x + 70, y - 190) if side == 1 else (x - 40, y + 130) if side == 2 else (x - w * .7, y - 250); ex = max(36, min(W - w - 36, ex)); ey = max(200, min(1240, ey)); bx = max(ex + 30, min(ex + w - 30, x)); by = ey + h if ey < y else ey
            ov = img.copy(); k = cl((t - a0) / .3); cv2.line(ov, (int(x), int(y)), (int(x + (bx - x) * k), int(y + (by - y) * k)), (255, 255, 255), 3, cv2.LINE_AA); pr = (t - a0) % 1.2 / 1.2; cv2.circle(ov, (int(x), int(y)), 9, (255, 255, 255), -1, cv2.LINE_AA); img[:] = img * (1 - al) + ov * al; ov = img.copy(); cv2.circle(ov, (int(x), int(y)), int(10 + 26 * pr), (255, 255, 255), 2, cv2.LINE_AA); q2 = al * (1 - pr) * .7; img[:] = img * (1 - q2) + ov * q2
            X, Y, w2, h2 = glass(img, ex, ey + 22 * (1 - u), w, h, 42, al, .75 + .25 * u); text(img, name, "SemiBold", 35, X + (w2 - (w - 54)) / 2, Y + h2 / 2 + 12, (255, 255, 255), al * cl((t - a0 - .08) / .2))
    def cards(s, img, t):
        for big, small, a0, a1 in s.c.COUNT:
            u = t - a0; o = ez((t - a1 + .28) / .28); al = cl(u / .18) * (1 - o)
            if u < 0 or al < .01: continue
            m = re.match(r"^([\d,]+)(.*)$", big); sh = big
            if m: n = int(m.group(1).replace(",", "")); sh = f"{int(n * out(u / .9)):,}" + m.group(2)
            Z = 84; w = int(max(width(big, "Bold", Z), width(small, "Medium", 34)) + 84); h = 180; v = spring(u); X, Y, w2, h2 = glass(img, 60, 212 - 26 * (1 - v) - 30 * o, w, h, 46, al, .8 + .2 * v); L = Layer(w, h)
            x = 42
            m2, p, b = glyph(sh, "Bold", Z); L.add(m2, grad(*m2.shape, WA, WB, .9), x - p, 100 - b); m2, p, b = glyph(small, "Medium", 34); L.add(m2, (206, 214, 230), x - p + 3, 148 - b); project(img, L, X + w2 / 2, Y + h2 / 2, 0, 0, 0, .8 + .2 * v, al, 0, 0)
    def tag(s, img, t):
        z = 27; a = f"Thozez  {s.c.NUMBER}"; text(img, a, "SemiBold", z, 64, 150, (255, 255, 255), .92); text(img, s.c.LABEL, "Medium", z, 64 + width(a, "SemiBold", z) + 24, 150, (220, 226, 238), .62); text(img, "Illustration", "Medium", 23, 44, 1872, (255, 255, 255), .55)
    def button(s, img, t):
        u = t - (s.T - 1.35)
        if u <= 0: return
        v = spring(u); n = "Follow for more"; w = int(width(n, "SemiBold", 38)) + 80; h = 84; k = .7 + .3 * v; w2, h2 = int(w * k), int(h * k); x, y = (W - w2) // 2, int(1668 - h2 / 2 + 40 * (1 - v)); m = rr(w2, h2, h2 // 2)[..., None] * cl(u / .15); sh = np.zeros((H, W), np.float32); R = img[y:y + h2, x:x + w2]; R[:] = R * (1 - m) + np.float32((250, 250, 252)) * m; text(img, n, "SemiBold", 38, W / 2 - (w - 80) / 2, y + h2 / 2 + 13, (14, 16, 24), cl((u - .08) / .2))
    def draw(s, im, t):
        img = np.asarray(im).astype(np.float32); s.glow = cv2.GaussianBlur(np.clip((img[..., 0] - img[..., 2] - 70) / 70, 0, 1), (0, 0), 2.) * s.c.GLOW if getattr(s.c, 'GLOW', 0) else None; s.tag(img, t); s.cards(img, t); s.labels(img, t); s.title(img, t); s.captions(img, t); s.button(img, t); return Image.fromarray(np.uint8(np.clip(img, 0, 255)))
