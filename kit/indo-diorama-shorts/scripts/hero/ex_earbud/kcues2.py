T = 6.05; BPM = 84; KEY = 38; MODE = "min"; FX_DB = -6.0
PROG = [(0, (7, 12, 15, 19)), (-4, (7, 12, 16, 19))]
SECTIONS = [(0, .9, .5), (.9, 2.9, .7), (2.9, 6.2, .6)]
CUES = [("whoosh", .85, {"d": 1.9, "peak": .5, "db": -6, "lo": 140, "hi": 620}), ("land", 2.75, {"n": 4, "db": -9})]
CUES += [("tick", t, {"n": n, "db": -13}) for t, n in ((2.40, 4), (2.66, 5), (3.30, 6), (4.42, 4), (4.80, 6))]                       # small words: one quiet note each
CUES += [c for t, n in ((3.50, 7), (4.98, 9)) for c in (("whoosh", t - .22, {"d": .75, "peak": .5, "db": -9, "lo": 200, "hi": 900}), ("chime", t + .22, {"n": n, "db": -11}))]   # big words sweep
