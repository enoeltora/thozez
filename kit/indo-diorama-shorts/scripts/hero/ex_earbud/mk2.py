import cv2, json, math, subprocess, sys, numpy as np
from PIL import Image
import os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import hcomp as hc, kinetic as K
from film import film
from tden import tden
W = json.load(open("words.json")); w = lambda i: W[i][1] - .05; T = 6.05; n = int(T * 24)
# words: 0-4 title, 5 Di 6 dalamnya 7 ada 8 mikrofon, 9 yang 10 ikut 11 mendengar.
SC = [dict(t0=0, t1=2.42, x=72, y=330, cover=True, lines=[("Kenapa earphone", False, 72), ("bisa bikin", False, 72), ("sunyi?", True, 158)]),
      dict(t0=w(5), t1=w(9) + .25, x=72, y=430, at=[w(5), w(6), w(7), w(8) - .12], tilt=(14, -30, 4), lines=[("Di dalamnya ada", False, 66), ("mikrofon", True, 176)]),
      dict(t0=w(9) + .1, t1=9, x=72, y=440, at=[w(9) + .1, w(10) + .1, w(11) - .12], tilt=(-10, 28, -3), lines=[("yang ikut", False, 66), ("mendengar.", True, 158)])]
E = lambda u: K.mj(u)
def cam(t): u = E((t - .1) / 3.3); return (10 * math.sin(t * .9) - 16 * u, 6 * math.sin(t * .7 + 1), -2.2 + 5.5 * u + 1.2 * math.sin(t * .8), 1.5 * math.sin(t * .6))
C = {}
def ld(j):
    if not 0 <= j < n: return None
    if j not in C: [C.pop(q) for q in list(C) if q < j - 3]; C[j] = cv2.imread(f"frames/f_{j:05d}.png")
    return C[j]
def frame(i):
    t = i / 24; a = film(tden(*[ld(j) for j in (i - 1, i, i + 1)]), i)[..., ::-1]; m = cv2.imread(f"mask/m_{i:05d}.png", -1)[..., 3].astype(np.float32) / 255; m = cv2.GaussianBlur(cv2.resize(m, (1080, 1920), interpolation=cv2.INTER_CUBIC), (0, 0), 1.6).clip(0, 1); im = Image.fromarray(K.draw(a, t, SC, cam, m)); hc.text(im, "Thozez ID  /  50   \u00b7   Cara Kerja 9", False, 24, 64, 168, .85, med=True, shade=False); hc.text(im, "Ilustrasi", False, 22, 40, 1862, .6, med=True, shade=False); return im
if sys.argv[1:] == ["cov"]:
    from cov import check
    def mk(i): m = cv2.imread(f"mask/m_{i:05d}.png", -1); return None if m is None else cv2.resize(m[..., 3].astype(np.float32) / 255, (1080, 1920))
    check(SC, cam, mk)
elif sys.argv[1:]: [frame(int(float(s) * 24)).resize((360, 640), Image.LANCZOS).save(f"k_{float(s):05.2f}.png") for s in sys.argv[1:]]
else:
    p = subprocess.Popen("ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 24 -i - -i kmix.wav -c:a aac -b:a 192k -c:v libx264 -crf 17 -preset medium -pix_fmt yuv420p -movflags +faststart -t 6.04 hero_look_test.mp4".split(), stdin=subprocess.PIPE)
    for i in range(n): p.stdin.write(frame(i).tobytes())
    p.stdin.close(); print(p.wait())
