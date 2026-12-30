import json
_w = [(w[0].strip(".,?:").lower(), w[1]) for w in json.load(open("/home/claude/cam/narration_words.json"))]
def w(k, i=0): return [t for a, t in _w if a == k][i]
DUR = 24.5; NUMBER = 59; LABEL = "The floating lens in your phone"
TITLE = (["The lens in", "your phone is"], "floating", 1.5)
EMPH = {"springs", "magnets", "coil", "lifts", "focuses", "shakes", "sensor", "sharp", "rattle", "lens"}
CALL = [("spring", "tiny spring", w("springs") - .05, w("magnets") - .3, 3), ("magnet", "magnet", w("magnets") - .1, w("current") + .1, 3), ("coil", "copper coil", w("coil") - .25, w("lifts") + .6, 3), ("sensor", "motion sensor", w("sensor") + .2, w("magnets", 1) + .1, 3), ("lens", "pushed back", w("other") - .2, w("photo") - .4, 1)]
COUNT = []
GLIDES = [(1.0, 1.6), (2.7, 1.2), (5.7, 1.3), (9.9, 1.2), (11.0, 1.1), (12.8, 1.2), (16.6, 1.4), (19.0, 2.0)]
MORPHS = []
TICKS = [(w("shake") + .55 + .24 * i, .45, i % 2) for i in range(10)]
HITS = [(1.1, 1.0), (w("lifts"), .7), (w("shakes"), .6), (w("push"), .9), (20.8, .9)]
SPARKLES = [(2.9, 1.8, 7, .005), (6.0, 2.8, 12, .006), (13.0, 3.0, 12, .006)]
BELLS = [(w("springs"), (72, 76), .4), (w("focuses"), (72, 76, 79), .6), (w("sensor"), (67, 72), .5), (w("sharp"), (67, 72, 76, 79), .7), (w("lens", 3), (72, 76, 79), .6)]
SCANS = [(1.0, 1.4, .8), (w("current"), 1.2, .5), (w("sensor"), 1.2, .5), (19.2, 1.6, .8)]
ENERGY = [(0, .8), (2.4, .6), (5.7, .8), (8.9, .6), (10.4, .9), (13.0, 1), (16.4, .6), (19.0, .8), (DUR, .7)]
BRIGHT = [(0, 1900), (2.4, 1500), (6, 2400), (9, 1600), (10.5, 2400), (13, 3000), (16.5, 1700), (19.2, 2300), (DUR, 1700)]
