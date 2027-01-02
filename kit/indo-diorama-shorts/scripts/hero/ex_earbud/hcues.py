import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
T = 6.05; BPM = 84; KEY = 38; MODE = "min"; FX_DB = -6.0
PROG = [(0, (7, 12, 15, 19)), (-4, (7, 12, 16, 19))]
SECTIONS = [(0, .9, .5), (.9, 2.9, .7), (2.9, 6.2, .6)]
CUES = [("whoosh", .85, {"d": 1.9, "peak": .5, "db": -5, "lo": 140, "hi": 620}), ("swell", 1.0, {"d": 1.6, "db": -8})] + [("tick", 1.15 + .13 * i, {"n": 3 + (i * 2) % 6, "db": -12}) for i in range(8)] + [("land", 2.75, {"n": 4, "db": -7}), ("chime", 3.0, {"n": 7, "db": -9})]
