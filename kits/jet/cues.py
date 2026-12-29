import json
_w = [(w[0].strip(".,?:").lower(), w[1]) for w in json.load(open("/home/claude/jet/narration_words.json"))]
def w(k, i=0): return [t for a, t in _w if a == k][i]
X1 = w("the", 2) - .12; X2 = w("so", 1) - .02
DUR = 26.0; NUMBER = 58; LABEL = "Why jet engines don't melt"
TITLE = (["Why doesn't a", "jet engine"], "melt?", 2.3)
EMPH = {"hotter", "melting", "hollow", "cool", "holes", "blanket", "fire", "crystal", "air", "alive"}
CALL = [("fire", "burning gas", w("gas") + .5, w("melting") - .1, 3), ("blades", "turbine blades", w("melting") + .1, X1 - .35, 3), ("hole", "cooling holes", w("holes") - .1, w("wraps") - .1, 1), ("film", "cool air layer", w("blanket") - .2, w("fire") + .3, 1)]
COUNT = [("1 crystal", "the whole blade", w("one") - .1, w("with") + .7)]
FLASH = [(X1, .38, .55), (X2, .38, .55)]
GLIDES = [(2.1, 1.5), (4.4, 1.3), (8.7, 1.2), (11.8, 1.2), (16.7, 1.3), (21.2, 2.4)]
MORPHS = []
TICKS = []
HITS = [(X1, 1.4), (w("hollow"), .7), (w("crystal"), .8), (X2, 1.3)]
SPARKLES = [(9.6, 2.4, 9, .005), (12.6, 3.6, 12, .005), (17.4, 3.0, 20, .007)]
BELLS = [(w("hollow"), (72, 76), .5), (w("holes"), (72, 76), .4), (w("blanket"), (67, 72, 76), .6), (w("crystal"), (67, 72, 76, 79), .7), (w("air", 1), (72, 76, 79), .6)]
SCANS = [(X1 - .6, 1.0, .9), (12.3, 4.0, .35), (X2 - .4, 1.2, .9)]
ENERGY = [(0, .8), (2.4, .85), (6.4, 1), (7.0, .5), (9.1, .65), (12.3, .85), (16.9, .5), (21.0, .9), (DUR, .8)]
BRIGHT = [(0, 1900), (2.4, 2300), (6.5, 3000), (7.2, 1300), (12.4, 2300), (17, 1500), (21.3, 2900), (DUR, 2000)]
