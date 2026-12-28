import cv2, numpy as np, glob, subprocess
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + "/.."); from grade import grade
from PIL import Image, ImageDraw, ImageFont
W, H = 1080, 1920; F = __import__("os").path.dirname(__import__("os").path.abspath(__file__)) + "/../MontBold.ttf"; RED, GD, WH, DK = "#E3121F", "#F0A422", "#FFFFFF", "#1A1A1F"
def txt(lines, y, sh=0):                 # lines = [(text, size, colour)]
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for t, s, c in lines: f = ImageFont.truetype(F, s); d.text(((W - d.textlength(t, font=f)) / 2, y), t, font=f, fill=c); y += int(s * 1.12)
    return im
def lab(t, x, y, px, py, c):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); f = ImageFont.truetype(F, 38); w = d.textlength(t, font=f); d.rounded_rectangle((x, y, x + w + 36, y + 62), 14, fill=(12, 12, 15, 215)); d.text((x + 18, y + 7), t, font=f, fill=c); d.line((x + (w + 36 if px > x else 0), y + 31, px, py), fill=c, width=4); d.ellipse((px - 7, py - 7, px + 7, py + 7), fill=c); return im
L = [(.0, 3.4, txt([("Kok rice cooker", 62, WH), ("TAHU MATANG?", 118, "#FF2A35")], 170)), (5.2, 6.33, lab("ferit", 110, 640, 500, 838, "#FFB02E")), (5.2, 6.33, lab("magnet", 760, 1180, 590, 985, "#FF5560")), (6.36, 8.1, txt([("Ferit kepanasan, magnetnya", 58, WH), ("LEPAS!", 150, "#FF2A35")], 170))]
A = [(a, b, np.array(i)) for a, b, i in L]; A = [(a, b, x[..., 2::-1].astype(np.float32), x[..., 3:].astype(np.float32) / 255) for a, b, x in A]
fs = sorted(glob.glob("f6/*.jpg"))[:240]; p = subprocess.Popen("ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -i mix.wav -c:v libx264 -preset medium -crf 17 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart -t 8 premium_cooker_test.mp4".split(), stdin=subprocess.PIPE)
for i, q in enumerate(fs):
    m = grade(cv2.resize(cv2.imread(q), (W, H), interpolation=cv2.INTER_LANCZOS4)); t = i / 30
    for a, b, c, al in A:
        if a <= t < b:
            o = min(1, (t - a) / .15 if a else 1, (b - t) / .15); ys = np.where(al.max((1, 2)) > 0)[0]; s = slice(ys[0], ys[-1] + 1); m[s] = (m[s] * (1 - al[s] * o) + c[s] * al[s] * o).astype(np.uint8)
    p.stdin.write(cv2.cvtColor(m, cv2.COLOR_BGR2RGB).tobytes())
p.stdin.close(); print(p.wait(), len(fs))
