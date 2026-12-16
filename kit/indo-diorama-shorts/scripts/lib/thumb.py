# Reusable thumbnail maker for the channel (vertical 1080x1920 Shorts cover + 1280x720 landscape).
# Usage: python3 thumb.py config.json
import json, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops, ImageEnhance
MV = "/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf"
WHITE = (248, 248, 248); RED = (236, 36, 52); GREY = (175, 175, 182)
def F(size, w="Black"):
    f = ImageFont.truetype(MV, int(size)); f.set_variation_by_name(w); return f
def fit(txt, w, maxsize, wgt="Black"):
    s = maxsize
    while F(s, wgt).getlength(txt) > w and s > 20: s -= 2
    return s
def grad_mask(W, H, kind):
    y = np.linspace(0, 1, H)[:, None]; x = np.linspace(0, 1, W)[None, :]
    if kind == "top": m = np.clip(1 - y / 0.48, 0, 1) ** 1.2 * 0.92 + np.clip((y - 0.86) / 0.14, 0, 1) * 0.6
    else: m = np.clip(1 - x / 0.62, 0, 1) ** 1.1 * 0.9 + 0 * y
    return Image.fromarray((np.broadcast_to(m, (H, W)) * 255).astype(np.uint8), "L")
def glow_text(img, xy, txt, f, fill, glow=None, anchor="la", radius=14, strength=0.7):
    if glow:
        lay = Image.new("L", img.size, 0); ImageDraw.Draw(lay).text(xy, txt, font=f, fill=255, anchor=anchor)
        img.paste(glow, (0, 0), lay.filter(ImageFilter.GaussianBlur(radius)).point(lambda v: int(v * strength)))
    sh = Image.new("L", img.size, 0); ImageDraw.Draw(sh).text((xy[0] + 4, xy[1] + 6), txt, font=f, fill=255, anchor=anchor)
    img.paste((0, 0, 0), (0, 0), sh.filter(ImageFilter.GaussianBlur(6)).point(lambda v: int(v * 0.65)))
    ImageDraw.Draw(img).text(xy, txt, font=f, fill=fill, anchor=anchor)
def select_box(img, x, y, txt, size, pad=22):
    f = F(size, "Black"); d = ImageDraw.Draw(img); l, t, r, b = d.textbbox((x, y), txt, font=f)
    box = (l - pad, t - pad * 0.75, r + pad, b + pad * 0.75)
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    od.rounded_rectangle(box, 10, fill=(110, 8, 20, 235), outline=RED + (255,), width=5)
    for hx, hy in ((box[0], box[1]), (box[2], box[3])):
        od.ellipse((hx - 13, hy - 13, hx + 13, hy + 13), fill=RED + (255,)); od.ellipse((hx - 6, hy - 6, hx + 6, hy + 6), fill=WHITE + (255,))
    img.paste(ov, (0, 0), ov); d = ImageDraw.Draw(img); d.text((x, y), txt, font=f, fill=WHITE)
    return box
def pill(img, x, y, txt, size=34):
    f = F(size, "Bold"); w = int(f.getlength(txt)); h = int(size * 1.9)
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    od.rounded_rectangle((x, y, x + w + 86, y + h), h // 2, fill=(12, 12, 14, 215), outline=(255, 255, 255, 90), width=2)
    od.ellipse((x + 24, y + h / 2 - 9, x + 42, y + h / 2 + 9), fill=RED + (255,)); img.paste(ov, (0, 0), ov)
    ImageDraw.Draw(img).text((x + 58, y + h / 2), txt, font=f, fill=WHITE, anchor="lm")
def arrow_down(img, cx, top, h, w):
    d = ImageDraw.Draw(img); d.rectangle((cx - w * 0.18, top, cx + w * 0.18, top + h * 0.62), fill=RED)
    d.polygon([(cx - w / 2, top + h * 0.55), (cx + w / 2, top + h * 0.55), (cx, top + h)], fill=RED)
def finish(img):
    img = ImageEnhance.Contrast(img).enhance(1.06); img = ImageEnhance.Color(img).enhance(1.08)
    return img.filter(ImageFilter.UnsharpMask(2, 60, 2))

def vertical(cfg):
    img = Image.open(cfg["v_raw"]).convert("RGB").resize((1080, 1920), Image.LANCZOS)
    img.paste((0, 0, 0), (0, 0), grad_mask(1080, 1920, "top"))
    glow = Image.new("L", (1080, 1920), 0); ImageDraw.Draw(glow).ellipse((-200, -300, 900, 700), fill=255)
    img.paste((120, 10, 20), (0, 0), glow.filter(ImageFilter.GaussianBlur(160)).point(lambda v: int(v * 0.55)))
    pill(img, 70, 150, cfg["kicker"], 44)
    s1 = fit(cfg["line1"], 940, 210); glow_text(img, (64, 250), cfg["line1"], F(s1), WHITE, (255, 60, 70), radius=24, strength=0.35)
    y2 = 250 + int(s1 * 1.08) + 20
    s2 = fit(cfg["line2"], 860, 120); select_box(img, 92, y2, cfg["line2"], s2)
    y3 = y2 + int(s2 * 1.25) + 50
    if cfg.get("number"):
        s3 = fit(cfg["number"], 760, 150); glow_text(img, (80, y3), cfg["number"], F(s3), RED, (255, 40, 50), radius=18, strength=0.6)
        if cfg.get("arrow"): arrow_down(img, 80 + F(s3).getlength(cfg["number"]) + 80, y3 + 10, s3 * 0.95, s3 * 0.75)
        if cfg.get("sub"): ImageDraw.Draw(img).text((84, y3 + s3 * 1.12), cfg["sub"], font=F(38, "SemiBold"), fill=GREY)
    return finish(img)

def landscape(cfg):
    img = Image.open(cfg["h_raw"]).convert("RGB").resize((1280, 720), Image.LANCZOS)
    img.paste((0, 0, 0), (0, 0), grad_mask(1280, 720, "left"))
    glow = Image.new("L", (1280, 720), 0); ImageDraw.Draw(glow).ellipse((-300, -200, 600, 600), fill=255)
    img.paste((120, 10, 20), (0, 0), glow.filter(ImageFilter.GaussianBlur(120)).point(lambda v: int(v * 0.5)))
    pill(img, 48, 48, cfg["kicker"], 24)
    s1 = fit(cfg["line1"], 640, 150); glow_text(img, (42, 112), cfg["line1"], F(s1), WHITE, (255, 60, 70), radius=18, strength=0.35)
    y2 = 112 + int(s1 * 1.08) + 14
    s2 = fit(cfg["line2"], 560, 84); select_box(img, 62, y2, cfg["line2"], s2, 16)
    y3 = y2 + int(s2 * 1.25) + 40
    if cfg.get("number"):
        s3 = fit(cfg["number"], 470, 100); glow_text(img, (54, y3), cfg["number"], F(s3), RED, (255, 40, 50), radius=14, strength=0.6)
        if cfg.get("arrow"): arrow_down(img, 54 + F(s3).getlength(cfg["number"]) + 56, y3 + 8, s3 * 0.95, s3 * 0.75)
        if cfg.get("sub"): ImageDraw.Draw(img).text((58, y3 + s3 * 1.14), cfg["sub"], font=F(26, "SemiBold"), fill=GREY)
    return finish(img)

if __name__ == "__main__":
    cfg = json.load(open(sys.argv[1]))
    vertical(cfg).save(cfg["out"] + "_thumbnail_vertical.png"); landscape(cfg).save(cfg["out"] + "_thumbnail_1280x720.png")
    v = Image.open(cfg["out"] + "_thumbnail_vertical.png").resize((405, 720)); h = Image.open(cfg["out"] + "_thumbnail_1280x720.png")
    s = Image.new("RGB", (1705, 720), (30, 30, 30)); s.paste(v, (0, 0)); s.paste(h, (425, 0)); s.save("/home/claude/idlib/preview.png"); print("ok")
