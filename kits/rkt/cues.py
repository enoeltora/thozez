import json
_w = [(w[0].strip(".,?:").lower(), w[1]) for w in json.load(open("/home/claude/rkt/narration_words.json"))]
def w(k, i=0): return [t for a, t in _w if a == k][i]
FALL = w("it", 1) - .55; IGN = w("lights") - .05; ERL = w("too") - .35; LATE = w("too", 1) - .05; CR = w("crashes") + .12; SO = w("so", 1) - .1; TD = w("stands") - .45; LEGT = w("legs") - .1
DUR = 24.5; NUMBER = 62; LABEL = "How a rocket lands standing up"
TITLE = (["This rocket", "can't hover."], "So how?", 2.6)
EMPH = {"hover", "standing", "falls", "fins", "engine", "harder", "early", "late", "crashes", "zero", "speed", "height", "stands", "legs"}
CALL = [("fin", "steering fins", w("fins") - .1, w("steer") - .15, 1), ("up", "engine, lowest power", w("lowest") - .1, w("harder") - .05, 3), ("dn", "weight", w("weighs") - .6, ERL - .02, 3)]
COUNT = []; FLASH = [(CR, .10, .55)]; BARS = (SO + .15, 0, TD)
GLIDES = [(FALL, 1.2), (w("small") - .2, 1.2), (w("engine", 1) - .5, 1.2), (w("lowest") - .9, 1.4), (ERL, 1.1), (SO - .1, 1.0), (LEGT, 1.4)]
MORPHS = []; TICKS = [(LEGT + .85, .8, 0)]
HITS = [(IGN, 1.4), (CR, 1.5), (TD, 1.2), (w("harder"), .6)]
SPARKLES = [(17.6, 3.5, 12, .005)]
BELLS = [(w("hover"), (72, 76), .4), (w("fins"), (72, 76), .4), (w("speed"), (67, 72), .5), (w("height"), (67, 72, 76), .6), (w("stands"), (67, 72, 76, 79), .8)]
SCANS = [(FALL, 1.4, .9), (IGN - .3, 1.2, .8), (ERL - .2, 1.2, .6), (LATE, 1.0, .9), (SO, 1.6, .5)]
ENERGY = [(0, .95), (3.4, .7), (8.9, 1), (13.6, .9), (16.8, 1), (17.4, .7), (21, 1), (22.6, .55), (DUR, .6)]
BRIGHT = [(0, 2500), (3.4, 1700), (8.9, 3000), (13.6, 2300), (16.8, 3200), (17.5, 1700), (21.6, 2900), (22.8, 1500), (DUR, 1700)]
