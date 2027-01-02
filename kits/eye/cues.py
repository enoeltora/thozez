import json
_r = json.load(open("/home/claude/eye/narration_words.json")); _w = [(w[0].strip(".,?:").lower(), w[1]) for w in _r]
def w(k, i=0): return [t for a, t in _w if a == k][i]
EVE = w("even") - .2; SO = w("so") - .15; INV = w("invisible") - .2; WHN = w("when", 1) - .2; FOL = w("laser", 1) - .15; EAC = w("each") - .2; TOO = w("too") - .05; PAU = w("paused") - .25; IT = [x[1] for x in _r if x[0] == "It"][0] - .2
DUR = 27.75; NUMBER = 68; LABEL = "How a laser follows your eye"
TITLE = (["You can't hold", "your eye"], "still.", 2.5)
EMPH = {"still", "jumps", "laser", "invisible", "pupil", "thousands", "mirrors", "follows", "less", "thousandth", "far", "paused", "faster"}
CALL = [("ring", "infrared light", w("light") - .1, w("pupil") + .5, 3), ("pupil", "pupil", w("pupil") - .1, WHN + .2, 1), ("m2", "moving mirrors", w("mirrors") - .3, FOL + .3, 2), ("eye", "too far", TOO + .1, IT - .1, 1)]
COUNT = [("< 0.001 mm", "removed by each pulse", w("less") - .2, TOO - .7)]; FLASH = []; BARS = (90, 0, 95)
GLIDES = [(EVE + .3, 1.3), (SO, 1.5), (INV + .2, 1.3), (WHN, 1.4), (FOL, 1.2), (EAC, 1.3), (TOO - .9, 1.2), (IT + .1, 1.4)]
MORPHS = []; TICKS = [(WHN + .6 + .5 * k, .35, k % 2) for k in range(4)]
HITS = [(INV + .5, .8), (WHN + .4, 1.0), (TOO + .05, 1.1), (PAU, .7), (IT + .4, 1.0)]
SPARKLES = [(EAC + .5, 2.4, 14, .005), (IT + .6, 1.6, 10, .005)]
BELLS = [(w("jumps"), (67, 72), .5), (w("pupil"), (72, 76), .5), (w("follows"), (67, 72, 76), .6), (w("paused"), (64, 67), .5), (w("faster"), (67, 72, 76, 79), .7)]
SCANS = [(.1, 1.6, .6), (INV, 2.2, .8), (WHN, 1.8, .7), (IT, 2.0, .8)]
ENERGY = [(0, .7), (SO, .75), (INV + .5, .85), (WHN + .5, 1), (EAC, .8), (TOO, .9), (PAU, .45), (IT + .5, 1), (DUR, .85)]
BRIGHT = [(0, 1900), (SO + .5, 2200), (INV + .6, 2500), (WHN + .5, 2900), (EAC + .5, 2400), (PAU, 1000), (IT + .5, 2800), (DUR, 2500)]
GLOW = .35  # bright red light shines in front of the words
