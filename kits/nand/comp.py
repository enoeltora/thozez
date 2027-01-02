import json, math, sys, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageChops, ImageFilter

W, H = 1080, 1920; FPS = 24; TOTAL = 28.5; NF = int(TOTAL * FPS)
MV = "/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf"
WHITE = (247, 247, 247); GREY = (150, 150, 156); DGREY = (110, 110, 116); RED = (238, 40, 54)
FR = "/home/claude/nand/frames"; AN = "/home/claude/nand/anch"
WORDS = json.load(open("/home/claude/nand/narration_words.json"))
# merge "Chat" + "GPT"
_m = []
for w in WORDS:
    if _m and _m[-1][0] == "Chat" and w[0] == "GPT": _m[-1] = ["ChatGPT", _m[-1][1], w[2]]
    else: _m.append(list(w))
WORDS = _m

def ease(x): x = max(0.0, min(1.0, x)); return x * x * x * (x * (6 * x - 15) + 10)
def eout(x): x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3
_F = {}
def F(size, wgt="Bold"):
    k = (int(size), wgt)
    if k not in _F:
        f = ImageFont.truetype(MV, int(size)); f.set_variation_by_name(wgt); _F[k] = f
    return _F[k]
def mul(m, a): return m.point([int(v * a) for v in range(256)])
def rmask(w, h, r, ss=3):
    m = Image.new("L", (w * ss, h * ss), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w * ss - 1, h * ss - 1], r * ss, fill=255)
    return m.resize((w, h), Image.LANCZOS)
def rborder(w, h, r, bw=2, ss=3):
    m = Image.new("L", (w * ss, h * ss), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w * ss - 1, h * ss - 1], r * ss, outline=255, width=bw * ss)
    return m.resize((w, h), Image.LANCZOS)
_TM = {}
def tmask(txt, size, wgt):
    k = (txt, size, wgt)
    if k not in _TM:
        f = F(size, wgt); l, t, r, b = f.getbbox(txt, anchor="ls"); m = Image.new("L", (r - l + 30, b - t + 30), 0)
        ImageDraw.Draw(m).text((-l + 15, -t + 15), txt, font=f, fill=255, anchor="ls"); _TM[k] = (m, l - 15, t - 15)
    return _TM[k]
def put_text(img, txt, x, base, size, wgt, col, a=1.0, blur=0.0, dy=0.0):
    m, ox, oy = tmask(txt, size, wgt)
    if blur > 0.3: m = m.filter(ImageFilter.GaussianBlur(blur))
    img.paste(col, (int(x + ox), int(base + oy + dy)), mul(m, a))

D_ = "/usr/share/fonts/opentype/inter/"
HEAD = D_ + "InterDisplay-SemiBold.otf"; SEMI = D_ + "Inter-SemiBold.otf"; MED = D_ + "Inter-Medium.otf"
_FI = {}
def FI(p, s):
    k = (p, int(s))
    if k not in _FI: _FI[k] = ImageFont.truetype(p, int(s))
    return _FI[k]
def rrect_mask(w, h, r, ss=3):
    m = Image.new("L", (w * ss, h * ss), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w * ss - 1, h * ss - 1], r * ss, fill=255)
    return m.resize((w, h), Image.LANCZOS)
def rrect_border(w, h, r, bw=2, ss=3):
    m = Image.new("L", (w * ss, h * ss), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w * ss - 1, h * ss - 1], r * ss, outline=255, width=bw * ss)
    return m.resize((w, h), Image.LANCZOS)


# ================= clean captions: small sans + one serif-italic word, no boxes =================
SER = "/usr/share/fonts/truetype/google-fonts/ofl/crimsontext/CrimsonText-SemiBoldItalic.ttf"
from cues import EMPH, TITLE, LABEL, NUMBER, CALL, COUNT, FLASH, BARS
def fnt(serif, s): return FI(SER, s * 1.16) if serif else FI(HEAD, s)
_CM = {}
def cmask(txt, serif, s):
    k = (txt, serif, s)
    if k not in _CM: f = fnt(serif, s); l, t, r, b = f.getbbox(txt, anchor="ls"); m = Image.new("L", (r - l + 60, b - t + 60), 0); ImageDraw.Draw(m).text((-l + 30, -t + 30), txt, font=f, fill=255, anchor="ls"); _CM[k] = (m, l - 30, t - 30, f.getlength(txt))
    return _CM[k]
def ctext(img, txt, serif, s, x, y, a, blur=0, dy=0, dark=False, col=None):
    m, ox, oy, _ = cmask(txt, serif, s)
    if not dark: sh = m.filter(ImageFilter.GaussianBlur(4)); s2 = m.filter(ImageFilter.GaussianBlur(14)); img.paste((16, 9, 10), (int(x + ox), int(y + oy + dy + 2)), mul(s2, 0.95 * a)); img.paste((16, 9, 10), (int(x + ox), int(y + oy + dy + 2)), mul(sh, 0.8 * a))
    if blur > 0.4: m = m.filter(ImageFilter.GaussianBlur(blur))
    img.paste(col or (((176, 12, 20) if serif else (28, 23, 27)) if dark else (252, 248, 245)), (int(x + ox), int(y + oy + dy)), mul(m, a))
CH = []; cur = []
for w in WORDS:
    cur.append(w)
    if w[0][-1] in ".,?:" or len(cur) >= 5: CH.append(cur); cur = []
if cur: CH.append(cur)
_DK = {}
def is_dark(k, a0, a1, cy):
    """dark text when the picture behind the caption is bright"""
    if k not in _DK:
        try: b = np.asarray(Image.open(f"{FR}/f_{int((a0 * 0.4 + a1 * 0.6) * FPS):05d}.png").convert("L").resize((108, 192)))[int(cy / 10) - 7:int(cy / 10) + 3, 26:82]; _DK[k] = np.median(b) > 128
        except Exception: _DK[k] = False
    return _DK[k]
def caption(img, t, CY=1500, S=60):
    for k, c in enumerate(CH):
        a0 = c[0][1] - 0.06; a1 = CH[k + 1][0][1] - 0.06 if k + 1 < len(CH) else TOTAL
        if not a0 <= t < a1 or t < TITLE[2]: continue
        end = False and c[0][1] > 22.2
        if end: S, CY = 60, 420
        sp = FI(HEAD, S).getlength(" "); it = [(w[0], w[0].strip(".,?:").lower() in EMPH) for w in c]; ws = [cmask(x, e, S)[3] for x, e in it]; tot = sum(ws) + sp * (len(ws) - 1); x = (W - tot) / 2; out = 1 - ease((t - a1 + 0.12) / 0.12)
        if True: pa_ = eout((t - a0) / .22) * out; img.paste((14, 10, 12), (int(x - 34), CY - 66), mul(rrect_mask(int(tot + 68), 98, 28), .58 * pa_))
        for (tx, e), wd, w in zip(it, ws, c):
            u = eout((t - w[1] + 0.08) / 0.28)
            if u > 0.01: ctext(img, tx, e, S, x, CY, u * out, (1 - u) * 7, (1 - u) * 12, False)
            x += wd + sp
def title(img, t):
    small, big, t1 = TITLE; o = ease((t - t1 + 0.4) / 0.4)
    if o >= 1: return
    for i, ln in enumerate(small): ctext(img, ln, False, 96, 72, 278 + i * 104, 1 - o, o * 8, -o * 20)
    ctext(img, big, True, 185, 64, 278 + len(small) * 104 + 62, 1 - o, o * 9, -o * 26)
def callouts(img, t):
    """thin line and small name beside the part, follows it"""
    for key, name, a0, a1, side in CALL:
        if not a0 <= t <= a1: continue
        try: x, y = json.load(open(f"{AN}/a_{min(int(round(t * FPS)), NF - 1):05d}.json"))["p"][key]
        except Exception: continue
        u = eout((t - a0) / 0.4) * (1 - ease((t - a1 + 0.25) / 0.25)); bright = np.asarray(img.crop((int(max(0, min(W - 200, x + 120))), int(y - 60), int(max(200, min(W, x + 320))), int(y + 20))).convert("L")).mean() > 135; col = (252, 248, 245)
        ex, ey = (x + 150, y - 110) if side == 1 else (x + 90, y + 250) if side == 2 else (max(50, x - 190), y - 300) if side == 3 else (x - 420, y - 330); ex = min(ex, W - 330); L = Image.new("L", (W, H), 0); d = ImageDraw.Draw(L); k1 = min(1, u * 2); k2 = max(0, u * 2 - 1); wd = FI(MED, 38).getlength(name) + 26
        d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=255); d.line([(x, y), (x + (ex - x) * k1, y + (ey - y) * k1)], fill=255, width=3)
        if k2 > 0: d.line([(ex, ey), (ex + wd * k2, ey)], fill=255, width=3); d.text((ex + 14, ey - 14), name, font=FI(MED, 38), fill=int(255 * k2), anchor="ls")
        img.paste((6, 7, 12), (0, 2), mul(L.filter(ImageFilter.GaussianBlur(9)).point([min(255, int(v * 2.6)) for v in range(256)]), .75 * min(1, u * 1.4)))
        img.paste(col, (0, 0), mul(L, min(1, u * 1.4)))
def gauge(img, t):
    """small pressure tube that empties before the pop"""
    a = eout((t - GAUGE[0]) / .5) * (1 - ease((t - GAUGE[1]) / .4))
    if a < .01: return
    try: v = json.load(open(f"{AN}/a_{min(int(round(t * FPS)), NF - 1):05d}.json"))["p"]["press"][0]
    except Exception: v = 1
    x, y, w, h = 78, 330, 34, 360; f = int((h - 12) * v)
    img.paste((14, 10, 12), (x - 22, y - 70), mul(rrect_mask(200, h + 100, 26), .55 * a)); img.paste((250, 246, 242), (x, y), mul(rrect_border(w, h, 17, 3), a)); k = max(0, min(1, (v - .15) / .5))
    img.paste((int(226 + 20 * k), int(24 + 210 * k), int(24 + 200 * k)), (x + 6, y + 6 + h - 12 - f), mul(rrect_mask(w - 12, max(22, f), 11), a)); L = Image.new("L", (W, H), 0); ImageDraw.Draw(L).text((x - 2, y - 22), "pressure", font=FI(MED, 34), fill=255, anchor="ls"); img.paste((250, 246, 242), (0, 0), mul(L, a))
def fireflash(img, t):
    """the camera passes through the fire"""
    for tc, a0, a1 in FLASH:
        a = ease((t - tc + a0) / a0) if t < tc else 1 - ease((t - tc) / a1)
        if a < .01: continue
        R = np.random.RandomState(4); n = np.zeros((H // 8, W // 8), np.float32); q = t * 5
        for o, (g, am) in enumerate([(5, .5), (10, .3), (22, .2)]): b = R.rand(g * 3, g).astype(np.float32); b = np.roll(b, 0, 0); m_ = cv2.resize(b, (W // 8, H // 8 * 2), interpolation=cv2.INTER_CUBIC); y0 = int((q * (o + 1) * 9) % (H // 8)); n += am * m_[y0:y0 + H // 8]
        n = np.clip((n - .25) * 1.9, 0, 1); c = np.dstack([np.clip(120 + 200 * n, 0, 255), 14 + 185 * n ** 1.5, 4 + 90 * n ** 3]); im2 = Image.fromarray(np.uint8(c)).resize((W, H), Image.BICUBIC); m = cv2.resize(np.float32(np.clip(a * 1.6 - .6 * (1 - n), 0, 1)), (W, H)); img.paste(im2, (0, 0), Image.fromarray(np.uint8(m * 200)))
def bars(img, t):
    """speed and height run out together"""
    a = eout((t - BARS[0]) / .5) * (1 - ease((t - BARS[2] - .55) / .4))
    if a < .01: return
    u = max(0, min(1, (BARS[2] - t) / (BARS[2] - BARS[0] - .3))); x, y, w = 64, 222, 430
    img.paste((8, 9, 13), (x, y), mul(rrect_mask(w + 60, 214, 30), .62 * a)); L = Image.new("L", (W, H), 0); d = ImageDraw.Draw(L)
    for k, (n, v, c) in enumerate((("speed", u, (236, 38, 34)), ("height", u * u, (120, 190, 255)))):
        yy = y + 58 + 88 * k; d.text((x + 30, yy), n, font=FI(MED, 36), fill=255, anchor="ls")
        if v <= .004: d.text((x + w + 28, yy), "0", font=FI(HEAD, 42), fill=255, anchor="rs")
        img.paste((70, 76, 92), (x + 30, yy + 16), mul(rrect_mask(w, 14, 7), .7 * a))
        if v > .004: img.paste(c, (x + 30, yy + 16), mul(rrect_mask(max(14, int(w * v)), 14, 7), a))
    img.paste((244, 246, 252), (0, 0), mul(L, a))
def tempbox(img, t):
    """big number card, top left"""
    for big, small, a0, a1 in COUNT:
        a = eout((t - a0) / .4) * (1 - ease((t - a1 + .3) / .3))
        if a < .01: continue
        x, y = 64, 214; f1, f2 = FI(HEAD, 84), FI(MED, 34); w0 = int(max(f1.getlength(big), f2.getlength(small)) + 60); h = 172; img.paste((8, 9, 13), (x, y), mul(rrect_mask(w0, h, 30), .62 * a)); img.paste((150, 170, 205), (x, y), mul(rrect_border(w0, h, 30, 2), .45 * a))
        L = Image.new("L", (W, H), 0); d = ImageDraw.Draw(L); d.text((x + 28, y + 92), big, font=f1, fill=255, anchor="ls"); d.text((x + 30, y + 142), small, font=f2, fill=215, anchor="ls"); img.paste((240, 244, 252), (0, 0), mul(L, a))
def BR(img): return np.asarray(img.crop((0, 120, 500, 200)).convert('L')).mean()
def label(img, t):
    f = FI(MED, 24)
    l = Image.new("L", (W, 60), 0); ImageDraw.Draw(l).text((64, 40), f"Thozez  /  {NUMBER}   \u00b7   {LABEL}", font=f, fill=255, anchor="ls"); img.paste((255, 246, 242) if BR(img) < 150 else (40, 34, 38), (0, 128), mul(l, 0.85))
def end_cta(img, t):
    a = eout((t - (TOTAL - 1.35)) / 0.5)
    if a > 0.01: w1 = cmask("Follow for ", False, 42)[3]; w2 = cmask("more", True, 42)[3]; x = (W - w1 - w2) / 2; dk = False; ctext(img, "Follow for ", False, 42, x, 1590, a, (1 - a) * 5, dark=dk); ctext(img, "more", True, 42, x + w1, 1590, a, (1 - a) * 5, dark=dk)
_cache = {}
def ld(j):
    j = max(0, min(j, NF - 1))
    if j not in _cache:
        if len(_cache) > 6: _cache.clear()
        _cache[j] = Image.open(f"{FR}/f_{j:05d}.png").convert("RGB")
    return _cache[j]
y_, x_ = np.mgrid[0:H, 0:W]; dd = np.sqrt(((x_ - W / 2) / (W / 2)) ** 2 + ((y_ - H / 2) / (H / 2)) ** 2)
VIG = Image.fromarray((np.clip(1.08 - 0.3 * dd ** 2, 0.55, 1)[..., None].repeat(3, 2) * 255).astype(np.uint8))
GR = [np.random.default_rng(i).normal(0, 1.6, (H, W, 1)).astype(np.int16) for i in range(4)]
_yy = np.arange(H)[:, None].astype(float)
_ty = np.arange(1280)[:, None].astype(float) / 1280
TSMASK = Image.fromarray((np.repeat(np.clip(np.maximum((0.3 - _ty) / 0.22, (_ty - 0.74) / 0.2), 0, 1) ** 1.3, 720, 1) * 255).astype(np.uint8), "L")
TOPB = Image.fromarray((np.repeat(np.clip(0.7 * np.clip(1 - np.abs(_yy - 290) / 300, 0, 1) ** 1.0, 0, 0.72), W, 1) * 255).astype(np.uint8), "L")
BOTB = Image.fromarray((np.repeat(np.clip(0.72 * np.clip((_yy - 1180) / 420, 0, 1) ** 1.3, 0, 0.75), W, 1) * 255).astype(np.uint8), "L")
import cv2
from film import film
from tden import tden
def mblur(im, v):
    """camera motion blur along the on-screen motion (180-degree shutter)"""
    vx, vy = v[0] * 0.5 * 720 / 1080, v[1] * 0.5 * 720 / 1080; L = math.hypot(vx, vy)
    if L < 2: return im
    if L > 90: vx, vy, L = vx * 90 / L, vy * 90 / L, 90
    n = int(L) | 1; k = np.zeros((n + 2, n + 2), np.float32); m = (n + 1) / 2
    cv2.line(k, (int(round(m - vx / 2)), int(round(m - vy / 2))), (int(round(m + vx / 2)), int(round(m + vy / 2))), 1.0, 1); k /= k.sum()
    return Image.fromarray(cv2.filter2D(np.asarray(im), -1, k, borderType=cv2.BORDER_REPLICATE))
def frame(fi):
    t = fi / FPS
    try: v = json.load(open(f"{AN}/a_{min(fi, NF - 1):05d}.json"))["v"]
    except Exception: v = (0, 0)
    img = Image.fromarray(film(tden(*[np.ascontiguousarray(np.asarray(ld(j))[..., ::-1]) if 0 <= j < NF else None for j in (fi - 1, fi, fi + 1)]), fi)[..., ::-1])
    fireflash(img, t); label(img, t); bars(img, t); tempbox(img, t); callouts(img, t); title(img, t); caption(img, t); end_cta(img, t)
    put_text(img, "Illustration", 40, 1862, 22, "Medium", (255, 255, 255) if np.asarray(img.crop((30, 1830, 190, 1880)).convert("L")).mean() < 150 else (60, 54, 58), 0.65)
    return img

if __name__ == "__main__":
    if sys.argv[1] == "still":
        for tt in sys.argv[2:]: frame(int(float(tt) * FPS)).save(f"/home/claude/nand/test/c_{float(tt):05.2f}.png")
    else:
        a, b, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "21", "-preset", "medium", out], stdin=subprocess.PIPE)
        for fi in range(a, b): ff.stdin.write(frame(fi).tobytes())
        ff.stdin.close(); ff.wait()
