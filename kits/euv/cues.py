import json
_w = [(w[0].strip(".,?:").lower(), w[1]) for w in json.load(open("/home/claude/euv/narration_words.json"))]
def w(k, i=0): return [t for a, t in _w if a == k][i]
_t = json.load(open("/home/claude/euv/ticks.json")); PRE, MAIN = _t["pre"], _t["main"]
DUR = 25.25; NUMBER = 57; LABEL = "How chips are printed"
TITLE = (["It prints chips", "by blowing up"], "metal.", 3.15)
EMPH = {"tin", "twice", "flat", "explodes", "sun", "see", "mirrors", "pattern", "chip", "glass"}
CALL = [("drop", "liquid tin", w("liquid"), w("fifty") + .3, 1), ("mir", "mirror", w("mirrors") + .1, w("because") + .2, 1), ("wafer", "future chips", w("pattern"), w("chip") + .1, 3)]
COUNT = [("50,000", "drops every second", w("fifty"), w("a") + .1)]
GLIDES = [(2.9, 1.5), (7.3, 1.2), (11.2, 1.4), (14.3, 1.5), (18.5, 1.2), (20.4, 1.4), (23.2, 1.8)]
MORPHS = []
TICKS = [(t, .22 if t < 3 else .30, i % 2) for i, t in enumerate(_t["t"]) if abs(t - MAIN) > .2 and (t < 9 or t > 14) and t < 22][::1]
HITS = [(PRE, .8), (MAIN, 2.0), (MAIN + .06, 1.4), (21.0, .7)]
SPARKLES = [(MAIN + .1, 2.0, 22, .008), (15.0, 2.6, 8, .005), (21.0, 2.8, 14, .006)]
BELLS = [(w("tin"), (72, 76), .4), (w("sun"), (67, 72, 76, 79), .7), (w("mirrors"), (72, 76), .5), (w("chip"), (72, 76, 79), .6)]
SCANS = [(PRE - .1, .8, .5), (21.1, 2.2, .35)]
ENERGY = [(0, .6), (3, .75), (7.6, .7), (9.5, .4), (11.5, .35), (11.75, 1), (14.7, .8), (20.8, .9), (DUR, .6)]
BRIGHT = [(0, 1800), (3, 2400), (9.6, 1000), (11.7, 3000), (14.5, 2200), (20.8, 2700), (DUR, 1900)]
