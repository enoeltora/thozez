import json, math, sys, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageChops, ImageFilter

W, H = 1080, 1920; FPS = 30; TOTAL = 49.6; NF = int(TOTAL * FPS)
MV = "/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf"
WHITE = (247, 247, 247); GREY = (150, 150, 156); DGREY = (110, 110, 116); RED = (238, 40, 54)
FR = "/home/claude/net/frames"; AN = "/home/claude/net/anch"
WORDS = json.load(open("/home/claude/net/narration_words.json"))
# merge "Chat" + "GPT"
_m = []
for w in WORDS:
    if False: pass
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

# ---------------- headline words (gradient fill, accent = red gradient + glow) ----------------
_WI = {}
def word_img(txt, size, accent):
    k = (txt, size, accent)
    if k in _WI: return _WI[k]
    f = FI(HEAD, size); l, t, r, b = f.getbbox(txt, anchor="ls"); pad = 40
    w, h = r - l + pad * 2, b - t + pad * 2
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).text((-l + pad, -t + pad), txt, font=f, fill=255, anchor="ls")
    yy = np.linspace(0, 1, h)[:, None]
    if accent: c0, c1 = np.array([255, 96, 108]), np.array([214, 18, 40])
    else: c0, c1 = np.array([255, 255, 255]), np.array([196, 198, 206])
    grad = (c0[None, None, :] * (1 - yy[..., None]) + c1[None, None, :] * yy[..., None]).repeat(w, 1)
    rgba = np.dstack([grad, np.asarray(m)]).astype(np.uint8); im = Image.fromarray(rgba, "RGBA")
    if accent:
        g = Image.new("RGBA", (w, h), (255, 40, 60, 0)); g.putalpha(mul(m.filter(ImageFilter.GaussianBlur(12)), 0.7))
        im = Image.alpha_composite(g, im)
    _WI[k] = (im, l - pad, t - pad, f.getlength(txt)); return _WI[k]

def headline(img, lines, cy, t_in, t_out, t, size=80):
    if t < t_in - 0.01 or t > t_out + 0.45: return
    # layout
    lay = []; sp = FI(HEAD, size).getlength(" "); lh = size * 1.12
    for li, ln in enumerate(lines):
        items = [(x, False) if isinstance(x, str) else (x[0], True) for x in ln]
        ws = []
        for txt, ac in items:
            for wd in txt.split(): ws.append((wd, ac))
        tot = sum(word_img(w, size, a)[3] for w, a in ws) + sp * (len(ws) - 1)
        lay.append((ws, tot))
    mx = max(tot for _, tot in lay); sc_ = min(1.0, 960 / mx)
    if sc_ < 1.0: return headline(img, lines, cy, t_in, t_out, t, int(size * sc_))
    y0 = cy - lh * (len(lay) - 1) / 2; k = 0
    out_e = ease((t - t_out) / 0.4)
    for li, (ws, tot) in enumerate(lay):
        x = (W - tot) / 2; base = y0 + li * lh + size * 0.36
        for wd, ac in ws:
            im, ox, oy, adv = word_img(wd, size, ac)
            e = eout((t - t_in - k * 0.05) / 0.5); a = e * (1 - out_e)
            if a > 0.01:
                dy = (1 - e) * 34 - out_e * 22; blur = (1 - e) * 7 + out_e * 6
                w_ = im
                if blur > 0.4: w_ = im.filter(ImageFilter.GaussianBlur(blur))
                if a < 0.995:
                    al = w_.split()[3].point([int(v * a) for v in range(256)]); w_ = w_.copy(); w_.putalpha(al)
                img.paste(w_, (int(x + ox), int(base + oy + dy)), w_)
            x += adv + sp; k += 1

# ---------------- badge (persistent SaaS header pill) ----------------
def tracked(d, xy, txt, f, fill, tr):
    x, y = xy
    for ch in txt:
        d.text((x, y), ch, font=f, fill=fill); x += f.getlength(ch) + tr
def tracked_w(txt, f, tr): return sum(f.getlength(c) + tr for c in txt) - tr
def badge(img, t, txt="BAGAIMANA KALAU  ×  INTERNET", cy=196):
    a = ease((t - 0.1) / 0.6)
    if a <= 0.01: return
    f = FI(SEMI, 25); tw = tracked_w(txt, f, 3.2); w = int(tw + 92); h = 54; x0 = (W - w) // 2; y0 = int(cy - h / 2 + (1 - a) * 12)
    m = rrect_mask(w, h, 27); img.paste((10, 10, 12), (x0, y0), mul(m, 0.72 * a))
    img.paste((255, 255, 255), (x0, y0), mul(rrect_border(w, h, 27, 2), 0.26 * a))
    pulse = 0.6 + 0.4 * math.sin(t * 4.0)
    dot = Image.new("L", (40, 40), 0); ImageDraw.Draw(dot).ellipse([13, 13, 27, 27], fill=255)
    img.paste(RED, (x0 + 14, y0 + 7), mul(dot.filter(ImageFilter.GaussianBlur(5)), 0.8 * a * pulse))
    img.paste(RED, (x0 + 14, y0 + 7), mul(dot, a))
    tl = Image.new("L", (w, h), 0); tracked(ImageDraw.Draw(tl), (58, 13), txt, f, 255, 3.2)
    img.paste((228, 228, 232), (x0, y0), mul(tl, a))

# ---------------- glass stat card ----------------
def card(img, t, t_in, t_out, label, value, cy=1320, w=640, h=250, delta=None, t_delta=99, foot=None):
    if t < t_in or t > t_out + 0.4: return
    e = eout((t - t_in) / 0.55); a = e * (1 - ease((t - t_out) / 0.4))
    if a <= 0.01: return
    s = 0.95 + 0.05 * e; ww, hh = int(w * s), int(h * s); x0 = (W - ww) // 2; y0 = int(cy - hh / 2 + (1 - e) * 26)
    region = img.crop((x0, y0, x0 + ww, y0 + hh)).filter(ImageFilter.GaussianBlur(22))
    region = Image.blend(Image.new("RGB", region.size, (8, 8, 10)), region, 0.42)
    m = rrect_mask(ww, hh, 34); img.paste(region, (x0, y0), mul(m, a))
    hl = Image.new("L", (ww, hh), 0); ImageDraw.Draw(hl).rectangle([0, 0, ww, int(hh * 0.45)], fill=255)
    hl = ImageChops.multiply(hl.filter(ImageFilter.GaussianBlur(30)), m)
    img.paste((255, 255, 255), (x0, y0), mul(hl, 0.05 * a))
    img.paste((255, 255, 255), (x0, y0), mul(rrect_border(ww, hh, 34, 2), 0.22 * a))
    lay = Image.new("L", (ww, hh), 0); d = ImageDraw.Draw(lay)
    fl = FI(SEMI, 24); tracked(d, (44, 34), label.upper(), fl, 255, 2.6)
    img.paste(GREY, (x0, y0), mul(lay, a))
    vl = Image.new("L", (ww, hh), 0); fv = FI(HEAD, 118); ImageDraw.Draw(vl).text((40, 76), value, font=fv, fill=255)
    vim = Image.new("RGB", (ww, hh), WHITE); img.paste(vim, (x0, y0), mul(vl, a))
    if delta and t >= t_delta:
        de = eout((t - t_delta) / 0.45); fd = FI(SEMI, 28); txt = delta; tw = int(fd.getlength(txt)); pw, ph = tw + 48, 50
        px = x0 + ww - pw - 40; py = y0 + 20 + int((1 - de) * 10)
        pm = rrect_mask(pw, ph, 25); img.paste((92, 10, 20), (px, py), mul(pm, 0.95 * a * de))
        img.paste(RED, (px, py), mul(rrect_border(pw, ph, 25, 2), 0.9 * a * de))
        tl = Image.new("L", (pw, ph), 0); ImageDraw.Draw(tl).text((pw / 2, ph / 2), txt, font=fd, fill=255, anchor="mm")
        img.paste((255, 214, 218), (px, py), mul(tl, a * de))
    if foot:
        fl2 = FI(MED, 22); tl = Image.new("L", (ww, 40), 0); ImageDraw.Draw(tl).text((44, 6), foot, font=fl2, fill=255)
        img.paste(GREY, (x0, y0 + hh - 52), mul(tl, 0.85 * a))


# ---------------- Prism gradient: dispersed light beams (red / white, chromatic fringes) ----------------
PW_, PH_ = 135, 240
_py, _px = np.mgrid[0:PH_, 0:PW_].astype(np.float32); _px /= PW_; _py = _py / PH_ * (16 / 9)
def prism(t):
    sx, sy = -0.25, -0.35
    ang = np.arctan2(_py - sy, _px - sx); dist = np.sqrt((_px - sx) ** 2 + (_py - sy) ** 2)
    R = np.zeros_like(ang); G = np.zeros_like(ang); B = np.zeros_like(ang)
    for k, (base, wd, amp, sp, strength) in enumerate(((0.62, 0.035, 0.05, 0.21, 1.0), (0.86, 0.05, 0.06, -0.17, 0.8), (1.08, 0.03, 0.04, 0.27, 0.7))):
        th = base + amp * math.sin(t * sp + k * 1.7); dlt = 0.022 + 0.006 * math.sin(t * 0.4 + k)
        fall = np.clip(1.3 - dist * 0.62, 0, 1) ** 1.6 * strength * (0.75 + 0.25 * math.sin(t * 0.33 + k * 2))
        R += np.exp(-((ang - th - dlt) / wd) ** 2) * fall
        G += np.exp(-((ang - th) / wd) ** 2) * fall
        B += np.exp(-((ang - th + dlt) / wd) ** 2) * fall
    glow = np.exp(-(((_px - 0.95) / 0.45) ** 2 + ((_py - 1.55) / 0.5) ** 2)) * (0.55 + 0.15 * math.sin(t * 0.25))
    rgb = np.stack([R * 120 + G * 30 + glow * 95, G * 70 + B * 12 + glow * 8, B * 80 + G * 10 + glow * 18], -1)
    im = Image.fromarray(np.clip(rgb * 0.6, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2))
    return np.asarray(im.resize((W, H), Image.BICUBIC)).astype(np.float32)
def add_prism(img, t):
    a = prism(t); f = np.asarray(img).astype(np.float32); lum = f.max(axis=2, keepdims=True) / 255.0
    return Image.fromarray(np.clip(f + a * np.clip(1 - lum * 2.2, 0, 1), 0, 255).astype(np.uint8))


# ---------------- Flow gradient: slow liquid ribbons (red / warm white), only in dark areas ----------------
FW, FH = 135, 240
_fy, _fx = np.mgrid[0:FH, 0:FW].astype(np.float32); _fx /= FW; _fy /= FH
def flow(t):
    out = np.zeros((FH, FW, 3), np.float32)
    for k, (base, amp, lam, sp, wd, col) in enumerate(((0.10, 0.05, 0.9, 0.22, 0.028, (1.0, 0.12, 0.14)), (0.17, 0.06, 1.3, -0.17, 0.022, (1.0, 0.85, 0.8)),
                                                       (0.24, 0.045, 0.7, 0.29, 0.03, (0.9, 0.1, 0.12)), (0.86, 0.04, 1.1, -0.2, 0.025, (1.0, 0.2, 0.2)))):
        c = base + amp * np.sin(2 * np.pi * _fx / lam + t * sp + k) + 0.02 * np.sin(2 * np.pi * _fx * 2.3 - t * sp * 1.7 + k * 2)
        band = np.exp(-((_fy - c) / wd) ** 2) * (0.6 + 0.4 * np.sin(2 * np.pi * _fx * 1.1 + t * 0.4 + k)) ** 2
        out += band[..., None] * np.array(col)[None, None, :]
    im = Image.fromarray(np.clip(out * 48, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5))
    return np.asarray(im.resize((W, H), Image.BICUBIC)).astype(np.float32)
def add_flow(img, t):
    a = flow(t); f = np.asarray(img).astype(np.float32); lum = f.max(axis=2, keepdims=True) / 255.0
    return Image.fromarray(np.clip(f + a * np.clip(1 - lum * 3.0, 0, 1), 0, 255).astype(np.uint8))


# ---------------- Mesh gradient: drifting colour control points, smoothly interpolated (red / warm / dark) ----------------
MW_, MH_ = 135, 240
_my, _mx = np.mgrid[0:MH_, 0:MW_].astype(np.float32); _mx /= MW_; _my /= MH_
PTS = [(0.15, 0.12, (1.0, 0.1, 0.12), 1.0), (0.85, 0.2, (0.15, 0.6, 0.95), 0.5), (0.5, 0.05, (0.6, 0.05, 0.08), 0.8),
       (0.1, 0.9, (0.8, 0.08, 0.1), 0.9), (0.9, 0.85, (0.2, 0.65, 1.0), 0.35), (0.55, 0.95, (0.5, 0.04, 0.06), 0.7)]
def mesh(t):
    num = np.zeros((MH_, MW_, 3), np.float32); den = np.full((MH_, MW_, 1), 0.35, np.float32)
    for k, (px, py, col, st) in enumerate(PTS):
        cx = px + 0.08 * math.sin(t * 0.21 + k * 1.3); cy = py + 0.05 * math.cos(t * 0.17 + k * 2.1)
        w = np.exp(-(((_mx - cx) / 0.32) ** 2 + ((_my - cy) / 0.2) ** 2))[..., None] * st
        num += w * np.array(col)[None, None, :]; den += w
    out = num / den * np.clip(den - 0.35, 0, 1)
    im = Image.fromarray(np.clip(out * 75, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))
    return np.asarray(im.resize((W, H), Image.BICUBIC)).astype(np.float32)
def add_mesh(img, t):
    a = mesh(t); f = np.asarray(img).astype(np.float32); lum = f.max(axis=2, keepdims=True) / 255.0
    return Image.fromarray(np.clip(f + a * np.clip(1 - lum * 3.0, 0, 1), 0, 255).astype(np.uint8))


# ---------------- Aurora gradient (curtains of red / white light), only in dark areas ----------------
AW, AH = 135, 240
_ay, _ax = np.mgrid[0:AH, 0:AW].astype(np.float32); _ay /= AH; _ax /= AW
def aurora(t):
    acc_r = np.zeros((AH, AW), np.float32); acc_w = np.zeros((AH, AW), np.float32)
    for k, (base, amp, fq, sp, wd, wcol) in enumerate(((0.25, 0.10, 3.1, 0.23, 0.10, 0), (0.55, 0.13, 2.3, -0.17, 0.13, 0),
                                                       (0.80, 0.08, 3.7, 0.29, 0.08, 0), (0.45, 0.06, 4.6, 0.37, 0.05, 1))):
        cx = base + amp * np.sin(_ay * fq * 3.14 + t * sp + k) + 0.04 * np.sin(_ay * 11 + t * 0.6 + k * 2)
        band = np.exp(-((_ax - cx) / wd) ** 2)
        rays = 0.65 + 0.35 * np.sin(_ax * 70 + t * 0.9 + k * 3) * np.sin(_ax * 23 - t * 0.5)
        vert = np.clip(1.15 - _ay * 1.25, 0, 1) ** 1.4 * (0.6 + 0.4 * np.sin(t * 0.21 + k))
        v = band * rays * vert
        if wcol: acc_w += v
        else: acc_r += v
    rgb = np.stack([acc_r * 150 + acc_w * 150, acc_r * 14 + acc_w * 110, acc_r * 24 + acc_w * 118], -1)
    im = Image.fromarray(np.clip(rgb * 0.55, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))
    return np.asarray(im.resize((W, H), Image.BICUBIC)).astype(np.float32)
def add_aurora(img, t):
    a = aurora(t); f = np.asarray(img).astype(np.float32)
    lum = (f.max(axis=2, keepdims=True) / 255.0)
    out = f + a * np.clip(1 - lum * 2.2, 0, 1)
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))

# ---------------- Prism gradient: dispersed light beams (red / white, chromatic fringes) ----------------
PW_, PH_ = 135, 240
_py, _px = np.mgrid[0:PH_, 0:PW_].astype(np.float32); _px /= PW_; _py = _py / PH_ * (16 / 9)
def prism(t):
    sx, sy = -0.25, -0.35
    ang = np.arctan2(_py - sy, _px - sx); dist = np.sqrt((_px - sx) ** 2 + (_py - sy) ** 2)
    R = np.zeros_like(ang); G = np.zeros_like(ang); B = np.zeros_like(ang)
    for k, (base, wd, amp, sp, strength) in enumerate(((0.62, 0.035, 0.05, 0.21, 1.0), (0.86, 0.05, 0.06, -0.17, 0.8), (1.08, 0.03, 0.04, 0.27, 0.7))):
        th = base + amp * math.sin(t * sp + k * 1.7); dlt = 0.022 + 0.006 * math.sin(t * 0.4 + k)
        fall = np.clip(1.3 - dist * 0.62, 0, 1) ** 1.6 * strength * (0.75 + 0.25 * math.sin(t * 0.33 + k * 2))
        R += np.exp(-((ang - th - dlt) / wd) ** 2) * fall
        G += np.exp(-((ang - th) / wd) ** 2) * fall
        B += np.exp(-((ang - th + dlt) / wd) ** 2) * fall
    glow = np.exp(-(((_px - 0.95) / 0.45) ** 2 + ((_py - 1.55) / 0.5) ** 2)) * (0.55 + 0.15 * math.sin(t * 0.25))
    rgb = np.stack([R * 120 + G * 30 + glow * 95, G * 70 + B * 12 + glow * 8, B * 80 + G * 10 + glow * 18], -1)
    im = Image.fromarray(np.clip(rgb * 0.6, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2))
    return np.asarray(im.resize((W, H), Image.BICUBIC)).astype(np.float32)
def add_prism(img, t):
    a = prism(t); f = np.asarray(img).astype(np.float32); lum = f.max(axis=2, keepdims=True) / 255.0
    return Image.fromarray(np.clip(f + a * np.clip(1 - lum * 2.2, 0, 1), 0, 255).astype(np.uint8))


# ---------------- top caption with "selection box" on the current word (ref style) ----------------
CH = []; cur = []
for w in WORDS:
    cur.append(w)
    if w[0][-1] in ".,?:" or len(cur) >= 4: CH.append(cur); cur = []
if cur: CH.append(cur)
CY = 1600; CS = 54
def caption(img, t):
    chunk = None; ci = -1
    for k, c in enumerate(CH):
        s = c[0][1] - 0.08; e = CH[k + 1][0][1] - 0.08 if k + 1 < len(CH) else TOTAL
        if s <= t < e: chunk = c; ci = k; break
    if not chunk: return
    sp = F(CS, "SemiBold").getlength(" ")
    ws = [F(CS, "Bold").getlength(w[0]) for w in chunk]; tot = sum(ws) + sp * (len(ws) - 1)
    sc_ = min(1.0, 980 / tot); size = int(CS * sc_); sp *= sc_; ws = [x * sc_ for x in ws]; tot *= sc_
    x0 = (W - tot) / 2; xs = []; x = x0
    for wl in ws: xs.append(x); x += wl + sp
    # active word index
    act = -1
    for i, w in enumerate(chunk):
        if t >= w[1] - 0.04: act = i
    # selection box glides between words
    if act >= 0:
        w = chunk[act]; prev = max(0, act - 1); u = ease((t - (w[1] - 0.04)) / 0.14) if act > 0 else 1.0
        bx = xs[prev] + (xs[act] - xs[prev]) * u; bw = ws[prev] + (ws[act] - ws[prev]) * u
        pad = 12; x1, y1 = int(bx - pad), int(CY - size * 0.78 - 8); x2, y2 = int(bx + bw + pad), int(CY + size * 0.2 + 10)
        app = eout((t - chunk[0][1] + 0.08) / 0.2)
        bwid, bhei = max(4, x2 - x1), y2 - y1
        img.paste((70, 10, 16), (x1, y1), mul(rmask(bwid, bhei, 6), 0.92 * app))
        img.paste(RED, (x1, y1), mul(rborder(bwid, bhei, 6, 2), app))
        hd = Image.new("L", (14, 14), 0); ImageDraw.Draw(hd).ellipse([0, 0, 13, 13], fill=255)
        hw = Image.new("L", (14, 14), 0); ImageDraw.Draw(hw).ellipse([3, 3, 10, 10], fill=255)
        for hx, hy in ((x1, y1), (x2, y2)):
            img.paste(RED, (hx - 7, hy - 7), mul(hd, app)); img.paste(WHITE, (hx - 7, hy - 7), mul(hw, app))
    for i, (w, xx) in enumerate(zip(chunk, xs)):
        age = t - w[1] + 0.1
        if age <= 0: continue
        a = ease(age / 0.18); wgt = "Bold" if i == act else "SemiBold"
        col = WHITE if i == act else GREY
        put_text(img, w[0], xx, CY, size, wgt, col, a, (1 - a) * 5, (1 - a) * 10)

# ---------------- section label (underlined, like the reference's location label) ----------------
SECT = []
def section(img, t):
    for num, txt, a0, a1 in SECT:
        if not (a0 <= t <= a1 + 0.4): continue
        e = eout((t - a0) / 0.5); a = e * (1 - ease((t - a1) / 0.4)); x = 64; y = 470
        put_text(img, num, x, y, 30, "Bold", RED, a, 0, (1 - e) * 10)
        nw = F(30, "Bold").getlength(num) + 16
        put_text(img, txt, x + nw, y, 30, "Bold", WHITE, a, 0, (1 - e) * 10)
        lw = int((nw + F(30, "Bold").getlength(txt)) * e)
        ln = Image.new("L", (max(2, lw), 3), 255); img.paste(WHITE, (x, y + 14), mul(ln, 0.75 * a))

# ---------------- stat block (lower-left, big number) ----------------
def fmt_money(v, dec):
    return f"${v:.{dec}f}B"
CARDS = [
 dict(t0=14.0, t1=18.4, label="Bayar digital", big=lambda u: f"{int(round(197 * u))} juta", delta="per hari", td=15.8, foot="18,09 miliar transaksi Q3 2026 ÷ 92 hari · BI"),
 dict(t0=27.1, t1=31.4, label="Data antarbenua", big=lambda u: f"{int(round(99 * u))}%", delta="kabel laut", td=29.9, foot="lewat kabel bawah laut · TeleGeography"),
 dict(t0=39.7, t1=41.4, label="Gangguan AWS", big=lambda u: f"≈{int(round(15 * u))} jam", delta="Okt 2025", td=40.2, foot="20 Okt 2025 · us-east-1, Virginia AS"),
 dict(t0=41.6, t1=45.6, label="Pengguna internet", big=lambda u: f"{int(round(229 * u))} juta", foot="80,66% penduduk Indonesia · APJII 2025"),
]
t_now = [0.0]
def stats(img, t):
    t_now[0] = t
    for c in CARDS:
        if not (c["t0"] <= t <= c["t1"] + 0.4): continue
        u = ease((t - c["t0"]) / 1.1)
        card(img, t, c["t0"], c["t1"], c["label"], c["big"](u), delta=c.get("delta"), t_delta=c.get("td", 99), foot=c.get("foot"))

# ---------------- money banner (ref: "+$996,444,014" on a dark strip) ----------------
def banner(img, t, t0=999, t1=TOTAL):
    if not (t0 <= t <= t1 + 0.4): return
    e = eout((t - t0) / 0.45); a = e * (1 - ease((t - t1) / 0.4)); txt = "MSCI decision · by June 2027"
    f = F(56, "Bold"); tw = f.getlength(txt); bw, bh = int(tw + 80), 120; x0 = (W - bw) // 2; y0 = 1330
    img.paste((14, 12, 12), (x0, y0), mul(rmask(bw, bh, 10), 0.86 * a)); img.paste(RED, (x0, y0), mul(Image.new("L", (8, bh), 255), a))
    put_text(img, txt, x0 + 40, y0 + 80, 56, "Bold", WHITE, a)
    put_text(img, "could move Indonesia out of the emerging-market index", x0 + 4, y0 + bh + 44, 28, "Medium", GREY, a)

# ---------------- light pill tags pinned to 3D anchors ----------------
TAGS = [("tower", "Menara sinyal", 0.3, 2.6, True), ("ojek", "Ojek online", 3.0, 6.3, False), ("map", "Peta tak memuat", 5.4, 6.3, True),
        ("sat", "Satelit GPS", 6.9, 10.7, True), ("gdot", "Lokasimu", 8.4, 10.7, False), ("qr", "QRIS", 11.1, 13.6, True), ("col", "Pembayaran", 15.8, 18.3, False),
        ("bub", "Tidak terkirim", 19.95, 20.7, True), ("mtower", "Jaringan seluler", 20.9, 23.9, False), ("kp", "SMS masuk", 22.5, 23.9, True),
        ("cable", "Kabel serat optik", 28.4, 31.5, True), ("ship", "Kapal kabel", 29.6, 31.5, False), ("btn", "Tombol mati?", 31.8, 34.6, True),
        ("dc", "Pusat data Amazon (AWS)", 36.4, 39.1, True), ("apps", "Ribuan aplikasi", 38.6, 39.7, False), ("clock", "Hampir 15 jam", 40.0, 41.4, True),
        ("tower", "Online lagi", 45.2, 46.8, True)]
def tag(img, anch, key, txt, a0, a1, t, accent):
    if key not in anch or not (a0 <= t <= a1 + 0.35): return
    ax, ay = anch[key]
    if not (-150 < ax < W + 150 and 380 < ay < H - 300): return
    e = eout((t - a0) / 0.45); a = e * (1 - ease((t - a1) / 0.35))
    f = F(30, "Bold"); tw = int(f.getlength(txt)); pw, ph = tw + 76, 56
    L = 70 * e; px = int(max(24, min(W - 24 - pw, ax - pw / 2))); py = int(ay - L - ph)
    if py < 470 or ay > 1180: return
    ln = Image.new("L", (3, max(2, int(L))), 255); img.paste(WHITE, (int(ax - 1), int(ay - L)), mul(ln, 0.8 * a))
    dot = Image.new("L", (18, 18), 0); ImageDraw.Draw(dot).ellipse([2, 2, 15, 15], fill=255); img.paste(RED if accent else WHITE, (int(ax - 9), int(ay - 9)), mul(dot, a))
    img.paste((236, 234, 228), (px, py), mul(rmask(pw, ph, 8), 0.95 * a))
    ic = Image.new("L", (28, 28), 0); ImageDraw.Draw(ic).ellipse([0, 0, 27, 27], outline=255, width=4)
    img.paste(RED if accent else (40, 40, 44), (px + 16, py + 14), mul(ic, a))
    put_text(img, txt, px + 56, py + 39, 30, "Bold", (24, 24, 26), a)

# ---------------- Aurora gradient (curtains of red / white light), only in dark areas ----------------
AW, AH = 135, 240
_ay, _ax = np.mgrid[0:AH, 0:AW].astype(np.float32); _ay /= AH; _ax /= AW
def aurora(t):
    acc_r = np.zeros((AH, AW), np.float32); acc_w = np.zeros((AH, AW), np.float32)
    for k, (base, amp, fq, sp, wd, wcol) in enumerate(((0.25, 0.10, 3.1, 0.23, 0.10, 0), (0.55, 0.13, 2.3, -0.17, 0.13, 0),
                                                       (0.80, 0.08, 3.7, 0.29, 0.08, 0), (0.45, 0.06, 4.6, 0.37, 0.05, 1))):
        cx = base + amp * np.sin(_ay * fq * 3.14 + t * sp + k) + 0.04 * np.sin(_ay * 11 + t * 0.6 + k * 2)
        band = np.exp(-((_ax - cx) / wd) ** 2)
        rays = 0.65 + 0.35 * np.sin(_ax * 70 + t * 0.9 + k * 3) * np.sin(_ax * 23 - t * 0.5)
        vert = np.clip(1.15 - _ay * 1.25, 0, 1) ** 1.4 * (0.6 + 0.4 * np.sin(t * 0.21 + k))
        v = band * rays * vert
        if wcol: acc_w += v
        else: acc_r += v
    rgb = np.stack([acc_r * 150 + acc_w * 150, acc_r * 14 + acc_w * 110, acc_r * 24 + acc_w * 118], -1)
    im = Image.fromarray(np.clip(rgb * 0.55, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))
    return np.asarray(im.resize((W, H), Image.BICUBIC)).astype(np.float32)
def add_aurora(img, t):
    a = aurora(t); f = np.asarray(img).astype(np.float32)
    lum = (f.max(axis=2, keepdims=True) / 255.0)
    out = f + a * np.clip(1 - lum * 2.2, 0, 1)
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))

A_ = lambda s: (s,)
HEADS = [
 ([["Internet mati"], [A_("satu hari"), " penuh?"]], -0.6, 2.75),
 ([["Ojek & peta"], [A_("berhenti")]], 2.8, 6.3),
 ([["GPS tetap jalan"], ["sinyal dari ", A_("satelit")]], 6.35, 10.8),
 ([["Bayar pakai QRIS?"], [A_("Gagal")]], 10.85, 13.6),
 ([["Hampir ", A_("200 juta")], ["pembayaran sehari"]], 13.65, 18.5),
 ([["Pesan chat"], [A_("tidak terkirim")]], 18.55, 20.6),
 ([["Telepon & SMS"], [A_("masih bisa")]], 20.65, 23.9),
 ([["Bisakah internet"], [A_("benar-benar"), " mati?"]], 23.95, 27.0),
 ([[A_("99%"), " data antarbenua"], ["lewat ", A_("dasar laut")]], 27.05, 31.5),
 ([["Tidak ada"], [A_("tombol mati")]], 31.55, 34.7),
 ([["Satu gangguan,"], ["hampir ", A_("15 jam")]], 34.75, 41.4),
 ([[A_("229 juta"), " orang"], ["Indonesia online"]], 41.45, 45.6),
 ([["Siap kalau besok"], ["internet ", A_("mati?")]], 45.65, 99),
]
def end_cta(img, t, t0=46.9):
    if t < t0: return
    a = eout((t - t0) / 0.5); f = F(32, "Bold"); txt = "Ikuti untuk lainnya"; tw = int(f.getlength(txt)); pw, ph = tw + 84, 68
    x0 = (W - pw) // 2; y0 = int(1700 + (1 - a) * 20)
    img.paste((247, 247, 247), (x0, y0), mul(rmask(pw, ph, 34), 0.96 * a)); put_text(img, txt, x0 + 42, y0 + 46, 32, "Bold", (16, 16, 18), a)


# ---------------- numbered step chip ("1/4 · Sel pecah"), from the reference playbook: show the mechanism as numbered steps ----------------
STEPS = []   # list of (n, total, label, t_in, t_out); leave empty to skip
def steps(img, t):
    for n, tot, label, a0, a1 in STEPS:
        if not (a0 <= t <= a1 + 0.4): continue
        e = eout((t - a0) / 0.45); a = e * (1 - ease((t - a1) / 0.35))
        f = F(30, "Bold"); num = f"{n}/{tot}"; nw = int(f.getlength(num)); lw = int(f.getlength(label)); pw, ph = nw + lw + 80, 58
        x0 = int(64 - (1 - e) * 30); y0 = 452
        img.paste((10, 10, 12), (x0, y0), mul(rmask(pw, ph, 29), 0.78 * a)); img.paste(RED, (x0, y0), mul(rborder(pw, ph, 29, 2), 0.9 * a))
        put_text(img, num, x0 + 24, y0 + 40, 30, "Bold", RED, a); put_text(img, label, x0 + 24 + nw + 22, y0 + 40, 30, "Bold", WHITE, a)

SCRIM = (1 - 0.62 * np.clip(1 - np.arange(620) / 620.0, 0, 1) ** 1.3)[:, None, None].astype(np.float32)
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
def frame(fi):
    t = fi / FPS
    base = Image.blend(ld(fi), ld(fi - 1), 0.18)
    base = Image.composite(base.filter(ImageFilter.GaussianBlur(4.5)), base, TSMASK)
    img = base.resize((W, H), Image.BICUBIC)
    img.paste((0, 0, 0), (0, 0), TOPB); img.paste((0, 0, 0), (0, 0), BOTB)
    img = add_mesh(img, t)
    img = ImageChops.multiply(img, VIG)
    try: anch = json.load(open(f"{AN}/a_{min(fi, NF - 1):05d}.json"))
    except Exception: anch = {}
    for key, txt, a0, a1, acc in TAGS: tag(img, anch, key, txt, a0, a1, t, acc)
    _f = np.asarray(img).astype(np.float32); _f[:620] *= SCRIM; img = Image.fromarray(np.clip(_f, 0, 255).astype(np.uint8))
    badge(img, t)
    for lines, a0, a1 in HEADS: headline(img, lines, 345, a0, a1, t)
    steps(img, t); stats(img, t); caption(img, t); end_cta(img, t)
    put_text(img, "Ilustrasi", 40, 1862, 22, "Medium", DGREY, 0.85)
    arr = np.asarray(img).astype(np.int16) + GR[fi % 4]; img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    return img

if __name__ == "__main__":
    if sys.argv[1] == "still":
        for tt in sys.argv[2:]: frame(int(float(tt) * FPS)).save(f"/home/claude/net/test/c_{float(tt):05.2f}.png")
    else:
        a, b, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19", "-preset", "medium", out], stdin=subprocess.PIPE)
        for fi in range(a, b): ff.stdin.write(frame(fi).tobytes())
        ff.stdin.close(); ff.wait()
