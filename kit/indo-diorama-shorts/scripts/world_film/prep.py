# land mask texture for the globe + Indonesia outlines (Natural Earth 50m, public domain)
import json, math
from PIL import Image, ImageDraw
g = json.load(open("geo/ne50.geojson")); W, H = 4096, 2048
im = Image.new("L", (W, H), 0); d = ImageDraw.Draw(im); idn = []; nb = []
def rings(f):
    c = f["geometry"]["coordinates"]; return c if f["geometry"]["type"] == "MultiPolygon" else [c]
def area(r): return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(r, r[1:] + r[:1]))) / 2
for f in g["features"]:
    n = f["properties"]["ADMIN"]
    for poly in rings(f):
        r = poly[0]; d.polygon([((x + 180) / 360 * W, (90 - y) / 180 * H) for x, y in r], fill=255)
        for h in poly[1:]: d.polygon([((x + 180) / 360 * W, (90 - y) / 180 * H) for x, y in h], fill=0)
        if n == "Indonesia" and area(r) > .02: idn.append([[round(x, 3), round(y, 3)] for x, y in r])
        elif n in ("Malaysia", "Brunei", "Papua New Guinea", "East Timor", "Singapore") and area(r) > .3: nb.append([[round(x, 3), round(y, 3)] for x, y in r])
im.resize((2048, 1024), Image.LANCZOS).save("land.png"); json.dump({"idn": idn, "nb": nb}, open("idn.json", "w")); print(len(idn), len(nb))
