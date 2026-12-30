import json
_w = [(w[0].strip(".,?:").lower(), w[1]) for w in json.load(open("/home/claude/egg/narration_words.json"))]
def w(k, i=0): return [t for a, t in _w if a == k][i]
X1 = w("touch") - .30; X2 = w("so") - .12
DUR = 24.0; NUMBER = 60; LABEL = "How a robot hand feels"
TITLE = (["This robot hand", "can hold an egg."], "It feels", 2.9)
EMPH = {"egg", "feel", "gel", "camera", "bends", "slip", "squeezes", "more", "touch", "dots"}
CALL = [("gel", "soft gel", w("gel") - .1, w("lights") - .1, 1), ("led", "colored lights", w("lights") - .05, w("tiny") - .1, 1), ("cam", "tiny camera", w("camera") - .1, X1 - .15, 1), ("dot", "the camera's view", w("bends") - .2, w("if") + .1, 1)]
COUNT = []
GLIDES = [(.6, 1.6), (3.0, 1.5), (6.2, 1.2), (X1 - .2, .8), (X2 - .2, .8), (16.8, 1.5), (18.5, 1.9)]
MORPHS = []
TICKS = []
HITS = [(.55, .8), (X1, .9), (w("bends"), .8), (w("slip"), .7), (X2, .9), (w("squeezes"), 1.0), (20.5, .7)]
SPARKLES = [(5.2, 1.6, 8, .005), (9.4, 1.8, 10, .006), (13.2, 1.3, 10, .006)]
BELLS = [(w("feel"), (72, 76), .5), (w("camera"), (72, 76), .4), (w("bends"), (67, 72, 76), .5), (w("squeezes"), (72, 76, 79), .6), (w("touch", 1), (72, 76, 79), .6)]
SCANS = [(.5, 1.6, .7), (3.3, 1.2, .5), (8.8, 1.2, .5), (18.7, 1.8, .7)]
ENERGY = [(0, .8), (3.3, .6), (7.3, .75), (11.6, .9), (14.7, 1), (17, .65), (DUR, .75)]
BRIGHT = [(0, 1900), (3.3, 1600), (7.4, 2300), (12, 2800), (14.8, 2500), (17, 1800), (DUR, 2000)]
