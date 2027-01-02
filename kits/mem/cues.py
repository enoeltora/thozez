import json
_w = [(w[0].strip(".,?:").lower(), w[1]) for w in json.load(open("/home/claude/mem/narration_words.json"))]
def w(k, i=0): return [t for a, t in _w if a == k][i]
WAIT = w("it's") - .25; SO = w("so") - .20; STK = w("stack") - .15; THO = w("thousands") - .20; NEX = w("and", 1) - .15; LAN = w("a", 3) - .25; BIG = w("this") - .05; END = w("so", 2) - .15
DUR = 28.25; NUMBER = 66; LABEL = "Why AI needs towers of memory"
TITLE = (["This AI chip", "is often just"], "waiting.", 2.6)
EMPH = {"waiting", "memory", "thinner", "tower", "thousands", "through", "right", "millimeters", "four", "thousand", "less", "faster"}
CALL = [("cpu", "processor", 2.5, WAIT + .5, 1), ("mem", "memory", w("memory") - .2, SO + .2, 1), ("via", "tiny wires", w("wires") - .1, NEX, 1)]
COUNT = [("64 lanes", "a normal memory stick", w("sixty") - .2, BIG), ("1,024 lanes", "one memory tower", BIG + .15, END + .1)]; FLASH = []; BARS = (90, 0, 95)
GLIDES = [(WAIT, 1.4), (SO, 1.4), (THO - .2, 1.3), (NEX, 1.3), (LAN, 1.3), (END, 1.6)]
MORPHS = []; TICKS = [(STK + .58 + .10 * k, .45, k % 2) for k in range(8)]
HITS = [(SO + .5, .7), (STK + 1.35, .9), (w("wires") - .1, 1.0), (BIG + .5, 1.3), (END + 1.0, 1.3)]
SPARKLES = [(w("wires"), 2.2, 14, .006), (BIG + .3, 2.0, 16, .006)]
BELLS = [(w("memory"), (67, 72), .5), (w("thinner"), (72, 76), .5), (w("up") , (67, 72, 76), .5), (w("thousand"), (72, 76, 79), .7), (w("faster"), (67, 72, 76, 79), .7)]
SCANS = [(.1, 1.8, .7), (THO, 2.0, .7), (BIG, 1.8, .8), (END, 2.4, 1.0)]
ENERGY = [(0, .8), (WAIT, .55), (SO, .7), (STK, .8), (THO + .6, 1), (NEX, .7), (LAN, .6), (BIG + .4, 1), (END + 1, 1), (DUR, .9)]
BRIGHT = [(0, 2300), (WAIT + .4, 1400), (SO, 1900), (THO + .6, 2800), (NEX + .8, 1900), (LAN, 1500), (BIG + .4, 3000), (DUR, 2700)]
SCRIM = [(LAN, END + .05)]
POS = {3: (540, 1590, 64, 820), 4: (540, 1590, 64, 820)}
