import json
_w = [(w[0].strip(".,?:").lower(), w[1]) for w in json.load(open("/home/claude/belt/narration_words.json"))]
def w(k, i=0): return [t for a, t in _w if a == k][i]
DUR = 23.6; NUMBER = 53; LABEL = "Why a seat belt locks"
TITLE = (["Why does a", "seat belt"], "lock?", 2.62); TL = w("hooks") + .22; T3 = w("no") - .1
EMPH = {"spool", "spring", "weight", "slowly", "free", "yank", "outward", "tooth", "stops", "speed", "metal"}
CALL = [("spool", "spool", w("spring") + .1, w("on") - .1, 2), ("spring", "spring", w("spring") + .1, w("on") - .1, 1), ("weight", "hinged weight", w("small"), w("slowly"), 1), ("tooth", "fixed tooth", w("fixed") - .1, w("everything") + .1, -1)]
GLIDES = [(2.4, 1.2), (4.1, 1.2), (6.05, 1.2), (12.2, 1.6), (16.6, 1.2), (17.8, 1.4)]
MORPHS = []
TICKS = [(.36, 1.1, 0), (1.66, 1.1, 0), (TL, 1.4, 0), (TL + .07, .7, 1), (T3 + .59, 1.1, 0)] + [(w("pull", 1) + .3 + i * .32, .22, i % 2) for i in range(10)]
HITS = [(.36, .6), (1.66, .6), (6.7, .4), (TL, 1.2), (T3 + .59, .7)]
SPARKLES = [(3.2, 2.6, 7, .005), (13.4, 1.8, 9, .005), (19.4, 3.4, 9, .006)]
BELLS = [(w("spool"), (72, 76), .5), (w("free"), (67, 72, 76), .6), (w("stops"), (67, 72, 76, 79), .8), (w("metal"), (72, 76), .6)]
SCANS = []
ENERGY = [(0, .55), (2.7, .75), (6.7, .85), (11.9, .8), (12.3, 1), (13.4, .55), (15.3, .6), (15.6, 1), (18, .9), (DUR, .6)]
BRIGHT = [(0, 1700), (2.8, 2600), (6.8, 1700), (12.3, 2700), (13.4, 1300), (15.6, 2900), (DUR, 1800)]
