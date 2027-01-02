import json
_w = [(w[0].strip(".,?:").lower(), w[1]) for w in json.load(open("/home/claude/nand/narration_words.json"))]
def w(k, i=0): return [t for a, t in _w if a == k][i]
BEC = w("because") - .25; IN = w("tiny") - .20; SAV = w("to") - .30; PUL = w("pulls") - .15; SLP = w("slip") - .20; OFF = w("off") - .10; BUT = w("but") - .15; AGN = w("save", 1) - .10; SO = w("so") - .15
DUR = 28.5; NUMBER = 67; LABEL = "How a memory card remembers"
TITLE = (["No power.", "How does it"], "remember?", 1.6)
EMPH = {"remembers", "trapped", "electrons", "skyscraper", "pulls", "strange", "through", "wall", "off", "stuck", "years", "wears", "second", "copy"}
CALL = [("chip", "memory chip", w("photos") - .1, IN - .5, 1), ("gate", "strong voltage", w("strong") - .2, SLP - .4, 2), ("wall", "solid wall", SLP + .1, w("wall") + .5, 3), ("trap", "trapped", w("stuck") - .1, BUT - .05, 1), ("worn", "worn wall", w("wears") - .1, SO - .5, 1)]
COUNT = [("200+ floors", "in many new chips", w("two") - .2, SAV + .5)]; FLASH = []; BARS = (90, 0, 95)
GLIDES = [(BEC, 1.3), (IN - .7, 1.0), (SAV, 1.7), (SLP - .5, 1.2), (BUT, 1.2), (SO - .6, 1.1)]
MORPHS = []; TICKS = [(.22, .8, 0), (.62, .5, 1)]
HITS = [(IN + .1, 1.0), (PUL + .1, 1.0), (SLP + .5, 1.1), (OFF + .1, .8), (AGN, .8), (SO + .1, .9)]
SPARKLES = [(SLP, 1.8, 16, .006), (w("wears") - .3, 1.4, 10, .005)]
BELLS = [(w("electrons"), (67, 72), .5), (w("skyscraper"), (72, 76), .5), (w("wall"), (67, 72, 76), .6), (w("years"), (72, 76, 79), .6), (w("copy"), (67, 72, 76, 79), .7)]
SCANS = [(BEC, 1.6, .7), (IN + .2, 2.2, .8), (PUL, 1.5, .8), (AGN - .1, 1.2, .7)]
ENERGY = [(0, .8), (BEC, .7), (IN + .3, 1), (SAV, .7), (PUL + .3, .9), (SLP + .6, 1), (OFF + .4, .45), (BUT + .5, .8), (SO + .5, .9), (DUR, .8)]
BRIGHT = [(0, 2200), (BEC + .6, 2400), (IN + .3, 2900), (SAV + 1, 1600), (PUL + .3, 2700), (SLP + .8, 3000), (OFF + .5, 1000), (AGN, 2400), (SO + .5, 2500), (DUR, 2300)]
SCRIM = [(SAV + .2, SO)]
POS = {2: (540, 1590, 64, 820)}
