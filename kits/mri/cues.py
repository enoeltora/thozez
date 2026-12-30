import json
_w = [(w[0].strip(".,?:").lower(), w[1]) for w in json.load(open("/home/claude/mri/narration_words.json"))]
def w(k, i=0): return [t for a, t in _w if a == k][i]
CUR = w("current") - .1; PSH = w("every") - .1; TUB = w("whole") - .3; END = w("so", 1) - .35
DUR = 23.5; NUMBER = 61; LABEL = "Why an MRI is so loud"
TITLE = (["Why is an", "MRI scanner"], "so loud?", 2.2)
EMPH = {"loud", "wires", "magnet", "current", "pushes", "shake", "loudspeaker", "picture", "noise"}
CALL = [("magnet", "the magnet", 5.25, 6.1, 1)]
COUNT = []
GLIDES = [(w("noise") - .7, 1.8), (w("they") - .4, 1.8), (CUR - .2, 1.3), (PSH + .2, 1.2), (TUB, 1.4), (END, 1.9)]
MORPHS = []
def _p():
    o = [(.35 + .34 * i, .55, i % 2) for i in range(9)]
    for a, b, f in ((CUR, PSH, 1.35), (PSH, TUB, 1.55), (TUB, END, 3.2)):
        n = 0
        while CUR + n / f < b:
            t = CUR + n / f
            if t >= a: o.append((t, .8 if f < 2 else .6, n % 2))
            n += 1
    return sorted(o)
TICKS = _p()
HITS = [(w("noise"), .9), (w("pushes"), .9), (TUB + .2, 1.0), (w("picture"), .7)]
SPARKLES = [(w("sound"), 2.0, 14, .006)]
BELLS = [(w("wires"), (72, 76), .5), (w("shake"), (67, 72, 76), .5), (w("picture"), (72, 76, 79), .6)]
SCANS = [(w("noise") - .7, 1.6, .7), (w("they") - .4, 1.6, .6), (END, 1.7, .8)]
ENERGY = [(0, .9), (4.2, .6), (8.7, .8), (12, 1), (15.3, 1), (18.6, .65), (DUR, .75)]
BRIGHT = [(0, 2100), (4.2, 1600), (9, 2500), (12.2, 2800), (15.4, 3000), (18.8, 1800), (DUR, 2000)]
