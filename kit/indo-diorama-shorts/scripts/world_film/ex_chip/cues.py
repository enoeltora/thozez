import sys, os; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.dirname(os.path.abspath(__file__)) + "/.."]
T = 7.0; BPM = 96; KEY = 38; MODE = "min"; FX_DB = -5.0
PROG = [(0, (7, 12, 15, 19)), (-4, (7, 12, 16, 19))]
SECTIONS = [(0, 1.9, .45), (1.9, 3.6, .3), (3.6, 7.1, .8)]
CUES = [("whoosh", 1.95, {"d": 1.7, "peak": .55, "db": -6, "lo": 140, "hi": 620}), ("land", 2.02, {"n": 2, "db": -8}), ("rumble", 3.5, {"d": 3.2, "db": -10}), ("swell", 3.5, {"d": 1.5, "db": -5}), ("impact", 4.3, {"db": -6})]
CUES += [("tick", 3.75 + .16 * i, {"n": 4 + (i * 3) % 7, "db": -13 + .4 * i}) for i in range(9)] + [("tick", .25 + .42 * i, {"n": 3 + (i * 2) % 5, "db": -14}) for i in range(4)] + [("chime", 5.3, {"n": 7, "db": -8})]
