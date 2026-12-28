import json
_w = [(w[0].strip(".,?:").lower(), w[1]) for w in json.load(open("/home/claude/candle/narration_words.json"))]
def w(k, i=0): return [t for a, t in _w if a == k][i]
DUR = 24.8; NUMBER = 51; LABEL = "Where wax goes"
TITLE = ([[("Where", False), ("does", False)], [("the", False), ("wax", True), ("go?", True)]], 2.75)
EMPH = {"pool", "drinks", "gas", "burns", "smoke", "wax", "jumps", "shrinks", "nothing", "water", "carbon", "floating"}
GLIDES = [(2.5, 1.5), (5.8, 1.5), (9.95, 1.4), (13.1, 1.4), (16.1, 1.6), (19.5, 1.6)]
MORPHS = []
HITS = [(.08, .5), (w("pool") + .1, .35), (11.0, .6), (15.75, 1.0), (w("lost") + .1, .5), (19.95, .7)]
SPARKLES = [(3.3, 2.6, 7, .005), (7.0, 2.6, 12, .006), (20.3, 3.4, 14, .007)]
BELLS = [(.1, (69, 76), .6), (w("gas"), (72, 76), .6), (15.75, (67, 72, 76, 79), .8), (w("water"), (72, 76, 79), .7)]
SCANS = [(11.3, 3.4, .55)]
ENERGY = [(0, .6), (2.6, .7), (6, .85), (10.4, .9), (11, .45), (15.2, .6), (15.8, 1), (19.5, .9), (DUR, .6)]
BRIGHT = [(0, 1700), (6, 2300), (11, 1400), (15.7, 3000), (20, 2700), (DUR, 1800)]
