"""hcomp.py: titles, captions and film finish of the person's main channel look, in Indonesian. Import and call make(cfg) from the video's own folder.
cfg: dir (holds frames/f_00000.png and optional anch/a_00000.json with {"p": {name: [x, y]}}), audio, out, total, number, label, title=([small lines], big word(s), end time), words=[[word, start, end]], emph={words in serif italic},
call=[(anchor, text, t0, t1, side)], end="lanjutannya", fps=24."""
import json, math, os, subprocess, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from film import film
from tden import tden
W, H = 1080, 1920; HERE = os.path.dirname(os.path.abspath(__file__)); ease = lambda x: (lambda x: x * x * x * (x * (6 * x - 15) + 10))(max(0., min(1., x))); eout = lambda x: 1 - (1 - max(0., min(1., x))) ** 3
def _p(n, alt): q = os.path.join(HERE, "fonts", n); return q if os.path.exists(q) else alt
SANS = _p("InterDisplay-SemiBold.otf", "/usr/share/fonts/opentype/inter/InterDisplay-SemiBold.otf"); MED = _p("Inter-Medium.otf", "/usr/share/fonts/opentype/inter/Inter-Medium.otf"); SER = _p("CrimsonText-SemiBoldItalic.ttf", "/usr/share/fonts/truetype/google-fonts/ofl/crimsontext/CrimsonText-SemiBoldItalic.ttf"); _f, _c = {}, {}
def font(p, s): return _f.setdefault((p, int(s)), ImageFont.truetype(p, int(s)))
def mask(tx, serif, s, med=False):
    k = (tx, serif, int(s), med)
    if k not in _c: f = font(SER, s * 1.16) if serif else font(MED if med else SANS, s); l, t, r, b = f.getbbox(tx, anchor="ls"); m = Image.new("L", (r - l + 60, b - t + 60), 0); ImageDraw.Draw(m).text((30 - l, 30 - t), tx, font=f, fill=255, anchor="ls"); _c[k] = (m, l - 30, t - 30, f.getlength(tx))
    return _c[k]
mul = lambda m, a: m.point([int(v * max(0, min(1, a))) for v in range(256)])
def text(im, tx, serif, s, x, y, a=1., blur=0., dy=0., col=(252, 248, 245), med=False, shade=True):
    if a < .01: return
    m, ox, oy, _ = mask(tx, serif, s, med); at = (int(x + ox), int(y + oy + dy))
    if shade: im.paste((10, 9, 12), (at[0], at[1] + 2), mul(m.filter(ImageFilter.GaussianBlur(14)), .9 * a)); im.paste((10, 9, 12), (at[0], at[1] + 2), mul(m.filter(ImageFilter.GaussianBlur(4)), .7 * a))
    im.paste(col, at, mul(m.filter(ImageFilter.GaussianBlur(blur)) if blur > .4 else m, a))
def rr(w, h, r): m = Image.new("L", (w * 3, h * 3), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w * 3 - 1, h * 3 - 1], r * 3, fill=255); return m.resize((w, h), Image.LANCZOS)
def title(im, t, T, x0=72, y0=278):
    small, big, t1 = T; o = ease((t - t1 + .4) / .4); S = 96; lim = W - 2 * x0
    if o >= 1: return
    while max(mask(l, False, S)[3] for l in small) > lim: S -= 4
    B = 185
    while mask(big, True, B)[3] > lim + 20: B -= 5
    for i, l in enumerate(small): text(im, l, False, S, x0, y0 + i * S * 1.08, 1 - o, o * 8, -o * 20)
    text(im, big, True, B, x0 - 8, y0 + (len(small) - 1) * S * 1.08 + B * .90, 1 - o, o * 9, -o * 26)
def chunks(ws, n=4):
    out, cur = [], []
    for w in ws:
        cur.append(w)
        if w[0][-1] in ".,?:!" or len(cur) >= n: out.append(cur); cur = []
    return out + ([cur] if cur else [])
def caption(im, t, CH, T1, emph, total, CY=1500, S=60):
    for k, c in enumerate(CH):
        a0 = c[0][1] - .06; a1 = CH[k + 1][0][1] - .06 if k + 1 < len(CH) else total
        if not a0 <= t < a1 or t < T1: continue
        it = [(w[0], w[0].strip(".,?:!").lower() in emph) for w in c]; s = S
        while sum(mask(x, e, s)[3] for x, e in it) + font(SANS, s).getlength(" ") * (len(it) - 1) > W - 150: s -= 3
        sp = font(SANS, s).getlength(" "); ws = [mask(x, e, s)[3] for x, e in it]; tot = sum(ws) + sp * (len(ws) - 1); x = (W - tot) / 2; out = 1 - ease((t - a1 + .12) / .12); im.paste((14, 10, 12), (int(x - 34), CY - 66), mul(rr(int(tot + 68), 98, 28), .58 * eout((t - a0) / .22) * out))
        for (tx, e), wd, w in zip(it, ws, c): u = eout((t - w[1] + .08) / .28); text(im, tx, e, s, x, CY, u * out, (1 - u) * 7, (1 - u) * 12); x += wd + sp
def callouts(im, t, C, A):
    for key, name, a0, a1, side in C:
        if not a0 <= t <= a1 or key not in A: continue
        x, y = A[key]; u = eout((t - a0) / .4) * (1 - ease((t - a1 + .25) / .25)); ex, ey = {1: (x + 150, y - 110), 2: (x + 90, y + 250), 3: (max(50, x - 190), y - 300), 4: (x - 420, y - 330)}[side]; wd = font(MED, 38).getlength(name) + 26; ex = max(40, min(ex, W - wd - 40)); L = Image.new("L", (W, H), 0); d = ImageDraw.Draw(L); k1, k2 = min(1, u * 2), max(0, u * 2 - 1)
        d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=255); d.line([(x, y), (x + (ex - x) * k1, y + (ey - y) * k1)], fill=255, width=3)
        if k2 > 0: d.line([(ex, ey), (ex + wd * k2, ey)], fill=255, width=3); d.text((ex + 14, ey - 14), name, font=font(MED, 38), fill=int(255 * k2), anchor="ls")
        im.paste((252, 248, 245), (0, 0), mul(L, min(1, u * 1.4)))
def frame(cfg, i, ld):
    fps = cfg.get("fps", 24); t = i / fps; im = Image.fromarray(film(tden(*[ld(j) for j in (i - 1, i, i + 1)]), i)[..., ::-1])
    try: A = json.load(open(f"{cfg['dir']}/anch/a_{i:05d}.json"))["p"]
    except Exception: A = {}
    text(im, f"Thozez ID  /  {cfg['number']}   \u00b7   {cfg['label']}", False, 24, 64, 168, .85, med=True, shade=False); callouts(im, t, cfg.get("call", []), A); title(im, t, cfg["title"]); caption(im, t, cfg["_ch"], cfg["title"][2], cfg.get("emph", set()), cfg["total"])
    a = eout((t - cfg["total"] + 1.35) / .5)
    if a > .01 and cfg.get("end"): w1, w2 = mask("Follow, ", False, 42)[3], mask(cfg["end"], True, 42)[3]; x = (W - w1 - w2) / 2; text(im, "Follow, ", False, 42, x, 1620, a, (1 - a) * 5); text(im, cfg["end"], True, 42, x + w1, 1620, a, (1 - a) * 5)
    text(im, "Ilustrasi", False, 22, 40, 1862, .6, med=True, shade=False); return im
def make(cfg, still=None):
    fps = cfg.get("fps", 24); n = int(cfg["total"] * fps); cfg["_ch"] = chunks(cfg.get("words", [])); C = {}
    def ld(j):
        if not 0 <= j < n: return None
        if j not in C: [C.pop(q) for q in list(C) if q < j - 3]; C[j] = cv2.imread(f"{cfg['dir']}/frames/f_{j:05d}.png")
        return C[j]
    if still is not None: [frame(cfg, int(s * fps), ld).save(f"{cfg['dir']}/c_{s:05.2f}.png") for s in still]; return
    au = ["-i", cfg["audio"], "-c:a", "aac", "-b:a", "192k"] if cfg.get("audio") else ["-an"]; p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", *au, "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-t", str(cfg["total"]), cfg["out"]], stdin=subprocess.PIPE)
    for i in range(n): p.stdin.write(frame(cfg, i, ld).tobytes())
    p.stdin.close(); return p.wait()
