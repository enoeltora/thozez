import json
_w = [(w[0].strip(".,?:").lower(), w[1]) for w in json.load(open("/home/claude/real/narration_words.json"))]
def w(k, i=0): return [t for a, t in _w if a == k][i]
_t = json.load(open("/home/claude/real/ticks.json")); LK = _t["lock"]
DUR = 22.5; NUMBER = 55; LABEL = "Why a watch ticks"
TITLE = (["Why does", "a watch"], "tick?", 1.95)
EMPH = {"spring", "let", "fork", "red", "stones", "swings", "slips", "tick", "eight", "seven"}
CALL = [("spring", "mainspring", 3.35, w("but") - .3, 3), ("fork", "fork", w("fork"), w("with"), 3), ("ruby", "ruby stone", w("two"), w("this") - .1, 1), ("ring", "balance wheel", w("ring") + .1, w("knocks") + .1, 3), ("ruby2", "ruby stone", w("stone") + .1, LK + .5, 1)]
GLIDES = [(1.5, 1.6), (4.9, 1.2), (8.3, 1.2), (10.5, 1.1), (12.9, 1.0), (15.6, 1.5), (18.7, 1.9)]
MORPHS = []
TICKS = [(t, 2.0 if abs(t - LK) < .3 else (.42 if t < 3 else .30), i % 2) for i, t in enumerate(_t["t"])]
HITS = [(1.6, .7), (LK, 1.1), (DUR - 2.0, .8)]
SPARKLES = [(2.6, 2.4, 8, .005), (9.0, 2.4, 9, .005), (16.0, 2.6, 10, .005)]
BELLS = [(w("spring"), (72, 76), .4), (w("stones"), (67, 72, 76), .5), (LK + .05, (72, 76, 79), .7), (w("day"), (72, 76), .5)]
SCANS = []
ENERGY = [(0, .5), (1.8, .75), (5, .8), (8.8, .85), (10.8, .45), (14.8, .4), (15.2, .9), (18.5, 1), (DUR, .55)]
BRIGHT = [(0, 1700), (2, 2500), (5.2, 1900), (10.8, 1100), (15.2, 2900), (18.6, 2600), (DUR, 1800)]
