import json
_w = [(w[0].strip(".,?:").lower(), w[1]) for w in json.load(open("/home/claude/quant/narration_words.json"))]
def w(k, i=0): return [t for a, t in _w if a == k][i]
DUR = 25.25; NUMBER = 56; LABEL = "Quantum computer"
TITLE = (["Most of this", "computer is a"], "fridge.", 3.0)
EMPH = {"gold", "colder", "helium", "heat", "space", "chip", "coin", "ruins", "fridge", "future"}
CALL = [("up", "heat goes up", w("heat") - .1, w("at") - .35, 1)]
TEMP = (w("each") + .3, w("all", 1) + .1); SPACE = w("deep") - .25
GLIDES = [(2.9, 1.8), (7.2, 1.3), (10.3, 1.6), (13.9, 1.4), (16.2, 1.2), (20.0, 2.0)]
MORPHS = []
TICKS = [(4.7, .5, 0), (5.9, .5, 1), (7.0, .5, 0), (11.2, .5, 1), (12.2, .6, 0)]
HITS = [(3.4, .7), (w("bottom") + .3, 1.0), (w("ruins"), .9), (21.1, .8)]
SPARKLES = [(3.6, 3.0, 9, .006), (7.7, 2.6, 10, .006), (14.6, 1.8, 9, .006), (18.4, 1.0, 14, .006), (21.4, 3.4, 9, .006)]
BELLS = [(w("colder"), (72, 76), .5), (w("space"), (67, 72, 76, 79), .7), (w("coin"), (72, 76), .6), (w("fridge", 1), (72, 76, 79), .6)]
SCANS = [(17.4, 1.2, .4)]
ENERGY = [(0, .55), (2.9, .8), (7.7, .85), (10.6, .75), (13.6, .55), (14.6, .8), (18.3, .6), (19.7, 1), (DUR, .6)]
BRIGHT = [(0, 1700), (3, 2600), (7.7, 2200), (13, 1200), (14.6, 2600), (18.3, 1200), (20, 2800), (DUR, 1800)]
