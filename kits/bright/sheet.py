import sys, glob
from PIL import Image, ImageDraw
fs = sorted(glob.glob("test/t_*.png")); w, h = 270, 480; n = 6; r = -(-len(fs) // n); s = Image.new("RGB", (w * n, h * r))
for i, f in enumerate(fs):
    im = Image.open(f).convert("RGB").resize((w, h)); ImageDraw.Draw(im).text((6, 6), f[7:12], fill=(0, 0, 0)); s.paste(im, ((i % n) * w, i // n * h))
s.save("test/sheet.png")
