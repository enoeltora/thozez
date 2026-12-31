import json
_w = [(w[0].strip(".,?:").lower(), w[1]) for w in json.load(open("/home/claude/cry/narration_words.json"))]
def w(k, i=0): return [t for a, t in _w if a == k][i]
MLT = w("first") - .25; X1 = w("freezes") - .25; X2 = w("the", 2) - .10; CUT = w("then", 1) + .05; WAF = w("and", 2) - .15
DUR = 25.25; NUMBER = 63; LABEL = "Every chip starts as a crystal"
TITLE = (["Every chip starts", "as one giant"], "crystal", 2.6)
EMPH = {"crystal", "melted", "fourteen", "hundred", "seed", "rises", "freezes", "atom", "neck", "slices", "chips"}
CALL = [("seed", "seed crystal", w("seed") - .1, w("it", 1) - .1, 1), ("neck", "the neck", w("neck") - .2, w("few") - .05, 1)]
COUNT = []; FLASH = [(X1, .30, .45), (X2, .30, .45)]; BARS = (90, 0, 95)
GLIDES = [(MLT, 1.4), (w("then") - .5, 1.4), (w("turns"), 1.3), (w("few") - .2, 1.1), (CUT - .1, 1.1), (WAF, 1.2)]
MORPHS = []; TICKS = [(X1 + .5 + .16 * i, .35, i % 2) for i in range(8)] + [(w("hundreds") - .3 + .09 * i, .28, i % 2) for i in range(20)]
HITS = [(MLT + .55, .8), (w("touches") + .15, .8), (X1, .9), (CUT, .8), (w("chips", 0) if False else w("hundreds"), .7)]
SPARKLES = [(X1 + .3, 1.7, 14, .006), (w("hundreds") - .2, 2.0, 14, .006)]
BELLS = [(w("crystal"), (72, 76), .5), (w("touches") + .1, (72, 76, 79), .5), (w("atom", 1), (67, 72, 76), .5), (w("slices"), (72, 76), .5), (w("printed"), (72, 76, 79), .7)]
SCANS = [(MLT, 1.2, .6), (w("rises") - .3, 2.0, .5), (CUT, 1.6, .7), (WAF, 1.1, .6)]
ENERGY = [(0, .8), (3, .7), (5, .9), (7.5, .55), (10.3, .85), (12.7, 1), (15.3, .55), (19, .85), (21, .7), (DUR, .8)]
BRIGHT = [(0, 2000), (4.6, 2600), (7.5, 1600), (10.4, 2300), (12.7, 3000), (15.4, 1500), (19.1, 2500), (DUR, 2300)]
