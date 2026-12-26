# video 30 (knuckles). KEY = midi of the tonic (40 = E); PROG = (root offset, chord tones above it); SECTIONS = (from, to, energy 0-1)
T = 33.8; BPM = 88; KEY = 40; MODE = "min"
PROG = [(0, (7, 12, 15, 19)), (-4, (7, 12, 16, 19)), (3, (7, 12, 16, 19)), (-2, (7, 12, 16, 19))]
SECTIONS = [(0, .8, .35), (.8, 7.4, .75), (7.4, 11.0, .2), (11.0, 17.2, .8), (17.2, 23.2, .35), (23.2, 30.2, .85), (30.2, 34, .45)]
CUES = [("crack", .02), ("chime", .10, {"n": 7, "db": -3})]
CUES += [("whoosh", l, {"db": -1}) for l in (3.3, 13.25, 18.5, 23.0, 31.4)] + [("impact", l, {"db": -3}) for l in (3.3, 13.25, 18.5, 23.0, 31.4)]
CUES += [("tick", 3.6 + .7 * i, {"n": 5 + i, "db": -3}) for i in range(3)]
CUES += [("rumble", 8.4, {"d": 2.4}), ("swell", 11.0, {"d": 2.4, "db": -2}), ("crack", 11.04, {"db": 1}), ("impact", 11.05), ("chime", 11.12, {"n": 9})]
CUES += [("tick", 13.65, {"n": 5}), ("rumble", 15.2, {"d": 1.6}), ("bubbles", 15.6, {"d": 1.7, "n": 18, "db": -4})]
CUES += [("tick", 18.75 + .25 * i, {"n": 3 + i, "db": -7, "pan": .2}) for i in range(10)] + [("chime", 21.3, {"n": 8, "db": -1}), ("tick", 22.65, {"n": 5, "db": -2}), ("tick", 22.85, {"n": 7, "db": -2})]
CUES += [("crack", 24.0 + .52 * i, {"db": -5 - .4 * i, "pan": -.3}) for i in range(7)]
CUES += [("whoosh", 28.6, {"d": 1.7, "peak": .5, "db": -2}), ("chime", 29.17, {"n": 7, "pan": -.3}), ("chime", 29.42, {"n": 9, "pan": .3}), ("tick", 31.7, {"n": 5}), ("whoosh", 33.6, {"d": 1.0, "peak": .8, "db": -4})]
