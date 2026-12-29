import sys, os; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.dirname(os.path.abspath(__file__)) + "/.."]
T = 7.0; BPM = 84; KEY = 38; MODE = "min"; FX_DB = -4.0
PROG = [(0, (7, 12, 15, 19)), (-4, (7, 12, 16, 19))]
SECTIONS = [(0, 3.4, .35), (3.4, 5.2, .6), (5.2, 7.1, .75)]
FIRE = [0.27, 3.97, 5.43, 6.57]; TDC = [2.13, 4.83, 6.0]                      # ignition strokes and idle strokes, from the crank angle
CUES = [c for t in FIRE for c in (("impact", t, {"db": -2}), ("whoosh", t + .22, {"d": .7, "peak": .3, "db": -7, "lo": 110, "hi": 520}))] + [("land", t, {"n": 4, "db": -10}) for t in TDC]
CUES += [("rumble", 0.0, {"d": 6.6, "db": -9}), ("whoosh", 4.4, {"d": 1.9, "peak": .5, "db": -8, "lo": 140, "hi": 640}), ("chime", 6.0, {"n": 7, "db": -7})]
