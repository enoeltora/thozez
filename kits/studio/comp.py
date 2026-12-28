import json, math, sys, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageChops, ImageFilter

W, H = 1080, 1920; FPS = 30; TOTAL = 24.8; NF = int(TOTAL * FPS)
MV = "/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf"
WHITE = (247, 247, 247); GREY = (150, 150, 156); DGREY = (110, 110, 116); RED = (238, 40, 54)
FR = "/home/claude/candle/frames"; AN = "/home/claude/candle/anch"
WORDS = json.load(open("/home/claude/candle/narration_words.json"))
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
from cues import EMPH, TITLE, LABEL, NUMBER
def fnt(serif, s): return FI(SER, s * 1.16) if serif else FI(HEAD, s)
_CM = {}
def cmask(txt, serif, s):
    k = (txt, serif, s)
    if k not in _CM: f = fnt(serif, s); l, t, r, b = f.getbbox(txt, anchor="ls"); m = Image.new("L", (r - l + 60, b - t + 60), 0); ImageDraw.Draw(m).text((-l + 30, -t + 30), txt, font=f, fill=255, anchor="ls"); _CM[k] = (m, l - 30, t - 30, f.getlength(txt))
    return _CM[k]
def ctext(img, txt, serif, s, x, y, a, blur=0, dy=0, dark=False):
    m, ox, oy, _ = cmask(txt, serif, s)
    if not dark: sh = m.filter(ImageFilter.GaussianBlur(4)); s2 = m.filter(ImageFilter.GaussianBlur(14)); img.paste((40, 2, 5), (int(x + ox), int(y + oy + dy + 2)), mul(s2, 0.95 * a)); img.paste((40, 2, 5), (int(x + ox), int(y + oy + dy + 2)), mul(sh, 0.8 * a))
    if blur > 0.4: m = m.filter(ImageFilter.GaussianBlur(blur))
    img.paste((70, 4, 9) if dark else (252, 248, 245), (int(x + ox), int(y + oy + dy)), mul(m, a))
CH = []; cur = []
for w in WORDS:
    cur.append(w)
    if w[0][-1] in ".,?:" or len(cur) >= 5: CH.append(cur); cur = []
if cur: CH.append(cur)
_DK = {}
def is_dark(k, a0, a1, cy):
    """dark text when the picture behind the caption is bright"""
    if k not in _DK:
        try: b = np.asarray(Image.open(f"{FR}/f_{int((a0 * 0.4 + a1 * 0.6) * FPS):05d}.png").convert("L").resize((108, 192)))[int(cy / 10) - 7:int(cy / 10) + 3, 26:82]; _DK[k] = np.percentile(b, 12) > 165
        except Exception: _DK[k] = False
    return _DK[k]
def caption(img, t, CY=1500, S=60):
    for k, c in enumerate(CH):
        a0 = c[0][1] - 0.06; a1 = CH[k + 1][0][1] - 0.06 if k + 1 < len(CH) else TOTAL
        if not a0 <= t < a1 or t < TITLE[1]: continue
        sp = FI(HEAD, S).getlength(" "); it = [(w[0], w[0].strip(".,?:").lower() in EMPH) for w in c]; ws = [cmask(x, e, S)[3] for x, e in it]; tot = sum(ws) + sp * (len(ws) - 1); x = (W - tot) / 2; out = 1 - ease((t - a1 + 0.12) / 0.12)
        for (tx, e), wd, w in zip(it, ws, c):
            u = eout((t - w[1] + 0.08) / 0.28)
            if u > 0.01: ctext(img, tx, e, S, x, CY, u * out, (1 - u) * 7, (1 - u) * 12, is_dark(k, a0, a1, CY))
            x += wd + sp
def title(img, t):
    lines, t1 = TITLE; o = ease((t - t1 + 0.45) / 0.45)
    if o >= 1: return
    for i, ln in enumerate(lines):
        S = 104; sp = FI(HEAD, S).getlength(" ") * 0.9; tot = sum(cmask(x, e, S)[3] for x, e in ln) + sp * (len(ln) - 1); x = (W - tot) / 2
        for x_, e in ln: ctext(img, x_, e, S, x, 1440 + i * 118, 1 - o, o * 9, -o * 24); x += cmask(x_, e, S)[3] + sp
def label(img, t):
    f = FI(MED, 24)
    for tx, x, an in ((f"Thozez  /  {NUMBER}", 64, "ls"), (LABEL, W - 64, "rs")): l = Image.new("L", (W, 60), 0); ImageDraw.Draw(l).text((x, 40), tx, font=f, fill=255, anchor=an); img.paste((255, 246, 242), (0, 128), mul(l, 0.82))
def end_cta(img, t):
    a = eout((t - (TOTAL - 1.35)) / 0.5)
    if a > 0.01: w1 = cmask("Follow for ", False, 42)[3]; w2 = cmask("more", True, 42)[3]; x = (W - w1 - w2) / 2; ctext(img, "Follow for ", False, 42, x, 1590, a, (1 - a) * 5); ctext(img, "more", True, 42, x + w1, 1590, a, (1 - a) * 5)
_cache = {}
def ld(j):
    j = max(0, min(j, NF - 1))
    if j not in _cache:
        if len(_cache) > 4: _cache.clear()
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
    base = mblur(ld(fi), v)
    img = base.resize((W, H), Image.LANCZOS)
    img = Image.fromarray(cv2.addWeighted(np.asarray(img), 1.35, cv2.GaussianBlur(np.asarray(img), (0, 0), 1.6), -0.35, 0))
    label(img, t); title(img, t); caption(img, t); end_cta(img, t)
    put_text(img, "Illustration", 40, 1862, 22, "Medium", (255, 255, 255), 0.6)
    return img

if __name__ == "__main__":
    if sys.argv[1] == "still":
        for tt in sys.argv[2:]: frame(int(float(tt) * FPS)).save(f"/home/claude/candle/test/c_{float(tt):05.2f}.png")
    else:
        a, b, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19", "-preset", "medium", out], stdin=subprocess.PIPE)
        for fi in range(a, b): ff.stdin.write(frame(fi).tobytes())
        ff.stdin.close(); ff.wait()
