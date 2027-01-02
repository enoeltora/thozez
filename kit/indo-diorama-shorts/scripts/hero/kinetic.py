"""kinetic.py: SaaS-style moving text (person, Jan 2, 2027: "can we make the text like SaaS text, with motion animation, motion camera"). Language-free: works for the Indonesian and the main channel.
Words live on a plane in 3D space: each word rises out of a hidden line with blur, big serif words sweep in letter by letter, the whole plane tilts, pushes and drifts with the camera, and can pass BEHIND the object (needs a silhouette).
SC = [dict(t0, t1, x, y, lines=[(text, serif?, size)], at=[start time of every word, in order], tilt=(rx, ry, rz) degrees at the start, behind=True, cover=True if it must already stand on frame 0)]"""
import os, math, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); W, H = 1080, 1920; PAD = 140; _f, _g = {}, {}
def _p(n, alt): q = os.path.join(HERE, "fonts", n); return q if os.path.exists(q) else alt
SANS = _p("InterDisplay-SemiBold.otf", "/usr/share/fonts/opentype/inter/InterDisplay-SemiBold.otf"); SER = _p("CrimsonText-SemiBoldItalic.ttf", "/usr/share/fonts/truetype/google-fonts/ofl/crimsontext/CrimsonText-SemiBoldItalic.ttf")
def font(p, s): return _f.setdefault((p, int(s)), ImageFont.truetype(p, int(s)))
cl = lambda x: max(0., min(1., x)); mj = lambda u: (lambda u: u * u * u * (10 - 15 * u + 6 * u * u))(cl(u)); out = lambda u: 1 - (1 - cl(u)) ** 4          # quick start, long soft landing: the SaaS feel
def glyph(ch, serif, s):
    k = (ch, serif, int(s))
    if k not in _g: f = font(SER if serif else SANS, s); a, d = int(s * 1.0), int(s * .42); w = int(f.getlength(ch)) + int(s * .6); m = Image.new("L", (max(4, w), a + d), 0); ImageDraw.Draw(m).text((int(s * .3), a), ch, font=f, fill=255, anchor="ls"); _g[k] = (np.asarray(m, np.float32) / 255, int(s * .3), a, f.getlength(ch))
    return _g[k]
def _put(L, g, x, y, a, blur):                                               # add a grey glyph to layer L (max), sub-pixel
    m = g if blur < .4 else cv2.GaussianBlur(g, (0, 0), blur); M = np.float32([[1, 0, x % 1], [0, 1, y % 1]]); m = cv2.warpAffine(m, M, (m.shape[1] + 1, m.shape[0] + 1)); x, y = int(x // 1), int(y // 1); x0, y0 = max(0, x), max(0, y); x1, y1 = min(L.shape[1], x + m.shape[1]), min(L.shape[0], y + m.shape[0])
    if x1 > x0 and y1 > y0: L[y0:y1, x0:x1] = np.maximum(L[y0:y1, x0:x1], m[y0 - y:y1 - y, x0 - x:x1 - x] * a)
def layer(sc, t):
    """flat picture of the phrase with every word at its own moment"""
    L = np.zeros((H + 2 * PAD, W + 2 * PAD), np.float32); y = sc["y"] + PAD; wi = 0; gone = (t - sc["t1"] + .42)
    for tx, ser, s in sc["lines"]:
        x = sc["x"] + PAD - (s * .04 if ser else 0); f = font(SER if ser else SANS, s); sp = f.getlength(" ")
        for w in tx.split(" "):
            t0 = -9. if sc.get("cover") else sc["at"][wi]; units = [(c, f.getlength(w[:i])) for i, c in enumerate(w)] if ser else [(w, 0.)]
            for i, (c, dx) in enumerate(units):
                u = out((t - t0 - i * .032) / (.62 if ser else .46)); v = mj((gone - wi * .035 - i * .012) / .34)                                                  # in: rise; out: lift away
                if u <= 0 or v >= 1: continue
                g, ox, a, _ = glyph(c, ser, s); dy = (1 - u) * s * (.80 if ser else .95) - v * s * .55; r = (1 - u) * (26 if ser else 0); gg = g
                if not ser and u < .999: gg = g.copy(); cut = int(a + s * .30 - dy); gg[max(0, cut):] = 0                                                         # sans words come out of a hidden line
                _put(L, gg, x + dx - ox + r, y - a + dy, cl(u * 1.6) * (1 - v), (1 - u) * s * .055 + v * s * .05)
            x += f.getlength(w) + sp; wi += 1
        nx = sc["lines"][sc["lines"].index((tx, ser, s)) + 1:][:1]; y += (nx[0][2] * (.86 if nx[0][1] else 1.06)) if nx else 0
    return L
def plane(sc, t, cam):
    """3D tilt and push. cam(t) -> (x, y, yaw, pitch) of the real camera, small numbers; the text plane answers with parallax"""
    u = out((t - sc["t0"]) / 1.25); v = mj((t - sc["t1"] + .42) / .42); rx, ry, rz = [math.radians(a * (1 - u)) for a in sc.get("tilt", (10, -24, 3))]
    if sc.get("cover"): rx = ry = rz = 0.; u = 1.
    X, Y, yaw, pit = cam(t); ry += math.radians(yaw) - v * .16; rx += math.radians(pit) + v * .10; Rx = np.array([[1, 0, 0], [0, math.cos(rx), -math.sin(rx)], [0, math.sin(rx), math.cos(rx)]]); Ry = np.array([[math.cos(ry), 0, math.sin(ry)], [0, 1, 0], [-math.sin(ry), 0, math.cos(ry)]]); Rz = np.array([[math.cos(rz), -math.sin(rz), 0], [math.sin(rz), math.cos(rz), 0], [0, 0, 1]])
    R = Ry @ Rx @ Rz; F = 1900.; z = F + (1 - u) * (0 if sc.get("cover") else 420) - v * 260 - 26 * (t - sc["t0"]); px, py = sc["x"] + 260, sc["y"] + 120; src = np.float32([[0, 0], [W, 0], [W, H], [0, H]]); q = []
    for a, b in src: p = R @ np.array([a - px, b - py, 0.]); d = z + p[2]; q.append(((p[0] + X) * F / d + px, (p[1] + Y) * F / d + py))
    return cv2.getPerspectiveTransform(src + PAD, np.float32(q))
def draw(img, t, SC, cam=lambda t: (0, 0, 0, 0), sil=None, fps=24, col=(252, 248, 245)):
    """img: float/uint8 RGB 1080x1920. sil: 0-1 silhouette of the object at 1080x1920 or None."""
    I = img.astype(np.float32)
    for sc in SC:
        if not sc["t0"] - .05 <= t <= sc["t1"] + .1: continue
        fast = t - sc["t0"] < .5 or sc["t1"] - t < .5; A = np.zeros((H, W), np.float32); ts = [t - .25 / fps, t, t + .25 / fps] if fast and not (sc.get("cover") and t < .3) else [t]                     # motion blur
        for q in ts: A += cv2.warpPerspective(layer(sc, q), plane(sc, q, cam), (W, H), flags=cv2.INTER_AREA if len(ts) == 1 else cv2.INTER_LINEAR) / len(ts)
        hide = 1 - mj((t - sc["at"][-1] - .18) / .42) if sc.get("behind") and sil is not None else 0.      # the big word starts behind the object, then comes forward so it can always be read
        if hide > 0: A *= 1 - sil * hide
        A = np.clip(A, 0, 1); S = cv2.resize(cv2.GaussianBlur(cv2.resize(A, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 6), (W, H)) * .62
        if hide > 0: S *= 1 - sil * hide
        I = I * (1 - S[..., None]) ; I = I * (1 - A[..., None]) + np.float32(col) * A[..., None]
    return np.clip(I, 0, 255).astype(np.uint8)
