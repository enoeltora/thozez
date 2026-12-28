import sys, os; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.dirname(os.path.abspath(__file__)) + "/.."]
from sound import sfx_assemble
T = 8.0; BPM = 88; KEY = 40; MODE = "min"; FX_DB = -5.0
PROG = [(0, (7, 12, 15, 19)), (-4, (7, 12, 16, 19))]
SECTIONS = [(0, 3.1, .6), (3.1, 6.3, .3), (6.3, 8.1, .65)]
CUES = sfx_assemble([.34, .70, 1.12, 1.56, 1.98, 2.44])
CUES += [("whoosh", 3.95, {"d": 1.7, "peak": .5, "db": -5, "lo": 150, "hi": 700}), ("rumble", 4.3, {"d": 2.0, "db": -8}), ("swell", 6.33, {"d": 1.6, "db": -6}), ("crack", 6.35, {"db": -1}), ("impact", 6.36, {"db": -8}), ("chime", 6.6, {"n": 7, "db": -5})]
