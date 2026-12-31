import json
_w = [(w[0].strip(".,?:").lower(), w[1]) for w in json.load(open("/home/claude/spin/narration_words.json"))]
def w(k, i=0): return [t for a, t in _w if a == k][i]
S1 = .95; B = w("you") - .15; C = w("at") - .35; S2 = w("ground", 1) - .1; WND = w("that") - .1; POL = w("only") - .15; GO = w("luckily") - .1
DUR = 23.75; NUMBER = 64; LABEL = "What if Earth stopped?"
TITLE = (["What if Earth", "stopped for"], "one second?", 2.6)
EMPH = {"stop", "stops", "equator", "sixteen", "hundred", "you", "keep", "four", "times", "faster", "poles", "gust"}
CALL = [("you", "you", w("stop") - .5, C + .3, 1), ("you", "you", w("keep") - .3, WND - .1, 1), ("pole", "near the pole", w("poles") - .1, GO - .2, 1)]
COUNT = [("1,670 km/h", "at the equator", w("sixteen") - .1, w("with") + .5)]; FLASH = []; BARS = (w("wind") - .1, 0, w("measured") + .6)
GLIDES = [(B - .3, 1.2), (C - .1, 1.3), (S2 - .3, 1.1), (WND, 1.4), (POL, 1.5), (GO, 1.8)]
MORPHS = []; TICKS = [(S1 - .02, .9, 0), (S2 - .02, .9, 0), (GO - .1, .6, 1)]
HITS = [(S1, 1.4), (S2, 1.4), (w("four") - .1, .8), (GO + .1, .8)]
SPARKLES = [(S1 + .3, 1.8, 8, .005), (S2 + .3, 2.2, 10, .005)]
BELLS = [(w("stop"), (67, 72), .5), (w("sixteen"), (72, 76), .4), (w("faster"), (67, 72, 76), .5), (w("notice"), (72, 76), .5), (w("that", 1), (72, 76, 79), .6)]
SCANS = [(S1 + .1, 1.8, 1.0), (S2 + .1, 2.2, 1.0), (WND, 3.2, .9), (POL, 1.4, .5), (GO, 1.6, .7)]
ENERGY = [(0, .9), (S1, .5), (S1 + .4, .85), (C, .7), (S2, .5), (S2 + .4, 1), (WND, 1), (POL + .4, .5), (GO, .8), (DUR, .8)]
BRIGHT = [(0, 2300), (S1, 1300), (S1 + .5, 2600), (C, 1900), (S2, 1300), (S2 + .5, 3000), (WND, 3200), (POL + .4, 1500), (GO, 2300), (DUR, 2100)]
