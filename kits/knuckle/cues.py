import json
_w = [(w[0].strip(".,?:").lower(), w[1]) for w in json.load(open("/home/claude/knuckle/narration_words.json"))]
def w(k, i=0): return [t for a, t in _w if a == k][i]
DUR = 24.0; NUMBER = 54; LABEL = "Why knuckles pop"; TP = w("opens") - .02
TITLE = (["Why do", "knuckles"], "pop?", 2.15)
EMPH = {"sealed", "fluid", "apart", "grows", "drops", "suddenly", "gas", "pop", "melts", "never"}
CALL = [("bag", "sealed pocket", w("sealed"), w("pull", 1) - .25, 3), ("fluid", "joint fluid", w("slippery") - .1, w("pull", 1) - .25, 1), ("gas", "gas bubble", w("bubble") + .1, w("then") - .25, 1)]
GAUGE = (w("extra") - .3, w("then") - .4)
GLIDES = [(2.0, 1.2), (4.75, 1.2), (10.4, 1.3), (13.7, 1.1), (15.0, 1.2), (20.0, 1.4)]
MORPHS = []
TICKS = [(.95, 1.5, 0), (.965, 1.0, 1), (TP, 1.9, 0), (TP + .015, 1.2, 1), (w("never") + .02, 1.5, 0), (w("never") + .035, 1.0, 1)]
HITS = [(.95, .7), (TP, 1.4), (w("never") + .02, .7)]
SPARKLES = [(2.8, 2.0, 7, .005), (15.4, 3.0, 16, .007), (21.0, 2.6, 8, .005)]
BELLS = [(w("fluid"), (72, 76), .5), (w("pop", 1), (67, 72, 76, 79), .7), (w("pop", 2), (72, 76), .5), (w("bones", 1), (72, 76, 79), .6)]
SCANS = [(10.4, 2.4, .5)]
ENERGY = [(0, .55), (2.2, .7), (5, .85), (10.2, .7), (11.5, .45), (13.1, .5), (13.3, 1), (15.3, .85), (20.2, .9), (DUR, .6)]
BRIGHT = [(0, 1700), (2.5, 2500), (5.2, 1900), (11, 1100), (13.3, 3000), (16, 2400), (DUR, 1800)]
