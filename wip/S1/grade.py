"""final colour: grade(img) and check(img). Targets measured on the person's references (Dec 29): median L 3-20 on dark stages, 5th percentile L under 3, 95th 60-85, vivid area 7-25 % in at most 3 hue families, warm against cool."""
import cv2, numpy as np
_v = {}
def grade(im, black=.02, con=1.0, sat=1.16, vig=.42):
    h, w = im.shape[:2]
    if (h, w) not in _v: y, x = np.mgrid[0:h, 0:w].astype(np.float32); r = ((x / w - .5) / .62) ** 2 + ((y / h - .47) / .66) ** 2; _v[h, w] = (1 - vig * np.clip(r - .25, 0, 1.2) / 1.2)[..., None]
    f = im.astype(np.float32) / 255 * _v[h, w]; f = np.clip((f - black) / (1 - black), 0, 1); s = f * f * (3 - 2 * f); f = f * (1 - .55 * con) + s * .55 * con
    g = f @ np.float32([.114, .587, .299]); g = g[..., None]; f = g + (f - g) * sat; k = np.clip(1 - g * 2.2, 0, 1) * .012; f = f + k * np.float32([1.5, .4, .0]); return (np.clip(f, 0, 1) * 255).astype(np.uint8)   # shadows lean a little to blue
def check(im):
    im = cv2.resize(im, (240, 427), interpolation=cv2.INTER_AREA); h = cv2.cvtColor(im, cv2.COLOR_BGR2HSV).astype(float); L = cv2.cvtColor(im, cv2.COLOR_BGR2LAB).astype(float)[..., 0] / 2.55; q = (h[..., 1] > 140) & (h[..., 2] > 89); hu = h[..., 0] * 2; n = hu.size / 100
    return dict(L5=int(np.percentile(L, 5)), L50=int(np.percentile(L, 50)), L95=int(np.percentile(L, 95)), vivid=round(q.sum() / n), warm=round((q & ((hu < 70) | (hu > 330))).sum() / n), cool=round((q & (hu > 160) & (hu < 260)).sum() / n, 1))
if __name__ == "__main__":
    import sys; [print(p, check(grade(cv2.imread(p)))) for p in sys.argv[1:]]
