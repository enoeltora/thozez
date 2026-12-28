import json
_w = [(w[0].strip(".,?:").lower(), w[1]) for w in json.load(open("/home/claude/pen/narration_words.json"))]
def w(k, i=0): return [t for a, t in _w if a == k][i]
DUR = 21.2; NUMBER = 52; LABEL = "Why a pen clicks"
TITLE = (["Why does", "your pen"], "click?", 2.55)
EMPH = {"turns", "twist", "ledge", "out", "gap", "spring", "gone", "every", "further"}
CALL = [("cam", "turning part", 3.55, 4.85, 1), ("ledge", "ledge", w("catches") + .1, w("tip") - .3, 1), ("gap", "gap", w("finds"), w("throws") - .45, 1), ("spring", "spring", w("throws") - .02, w("tip", 1) - .15, 1)]
GLIDES = [(2.27, 1.2), (4.5, 1.2), (9.6, 1.2), (10.5, 1.2), (14.1, 1.1), (15.9, 1.5)]
MORPHS = []
C5 = w("click", 1); C6 = w("little", 1)
TICKS = [(.56, 1, 0), (.78, .7, 1), (1.69, 1, 0), (2.0, .8, 1), (w("twist") + .1, .7, 0), (w("catches") + .35, 1, 1), (w("more"), .6, 0), (w("throws") + .28, 1.1, 1), (C5 + .09, 1, 0), (C5 + .31, .7, 1), (C6 + .09, 1, 0), (C6 + .40, .8, 1)]
HITS = [(5.0, .5), (w("catches") + .35, .8), (w("throws") + .28, 1.0), (16.6, .6)]
SPARKLES = [(3.0, 1.8, 7, .005), (12.6, 1.4, 8, .005), (17.2, 3.4, 10, .006)]
BELLS = [(w("turns"), (72, 76), .5), (w("out"), (67, 72, 76), .7), (w("gone"), (72, 76, 79), .7), (w("further") + .2, (72, 76), .5)]
SCANS = []
ENERGY = [(0, .55), (2.6, .75), (5, .85), (9.5, .75), (11, .9), (14.3, 1), (16.7, .9), (DUR, .6)]
BRIGHT = [(0, 1700), (2.8, 2600), (5.2, 1600), (9.6, 2200), (14.4, 2800), (DUR, 1800)]
