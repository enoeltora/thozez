import json
_w = [(w[0].strip(".,?:").lower(), w[1]) for w in json.load(open("/home/claude/mag/narration_words.json"))]
def w(k, i=0): return [t for a, t in _w if a == k][i]
WH = w("at") - .30; INS = w("but") - .15; WAL = w("and") - .10; RUSH = w("as") - .15; LIFT = w("lift") - .25; SLOW = w("too", 1) - .10; FAST = w("so") - .10
DUR = 26.0; NUMBER = 65; LABEL = "How a train can float"
TITLE = (["This train", "doesn't touch"], "the ground.", 1.9)
EMPH = {"touch", "wheels", "cold", "magnets", "coils", "current", "lift", "ten", "slow", "sinks", "floats", "fast"}
CALL = [("wheel", "wheels", w("wheels") - .2, INS - .1, 1), ("mag", "super cold magnet", w("super") + .1, WAL + .1, 1), ("coil", "coil of wire", w("simple") - .1, RUSH, 1), ("gap", "floating", w("about") + .3, SLOW + .1, 1)]
COUNT = [("about 10 cm", "off the ground", w("ten") - .2, SLOW + .1)]; FLASH = []; BARS = (90, 0, 95)
GLIDES = [(WH, 1.2), (INS, 1.3), (WAL, 1.2), (w("now") - .1, 1.3), (LIFT + 1, 1.3), (FAST, 1.5)]
MORPHS = []; TICKS = [(WH + .6 + .38 * i, .4, i % 2) for i in range(7)] + [(SLOW + 1.35, .8, 0)]
HITS = [(w("magnets") - .2, .7), (w("wake") - .1, 1.0), (LIFT + .3, 1.3), (SLOW + 1.4, .8), (FAST + .5, 1.3)]
SPARKLES = [(w("wake"), 2.6, 16, .006), (LIFT, 1.6, 10, .006)]
BELLS = [(w("magnets"), (72, 76), .5), (w("current"), (67, 72, 76), .5), (w("lift") + .1, (72, 76, 79), .7), (w("fast"), (67, 72, 76, 79), .7)]
SCANS = [(.1, 1.8, 1.0), (RUSH, 2.4, .7), (LIFT, 1.6, .8), (FAST, 2.4, 1.0)]
ENERGY = [(0, 1), (WH, .6), (INS, .6), (RUSH, .85), (w("wake"), 1), (LIFT, 1), (SLOW + .6, .5), (FAST, .8), (FAST + 1.2, 1), (DUR, .9)]
BRIGHT = [(0, 2900), (WH + .4, 1500), (INS, 1500), (RUSH, 2200), (w("wake"), 2900), (LIFT + .6, 3000), (SLOW + 1, 1300), (FAST + 1, 3000), (DUR, 2700)]
