import bpy, math, sys, random
bpy.ops.wm.read_factory_settings(use_empty=True); import os; LOOK_DIR = os.path.dirname(os.path.abspath(sys.argv[sys.argv.index("-P") + 1])); exec(open(LOOK_DIR + "/look.py").read()); M = init(); exec(open(LOOK_DIR + "/motion.py").read()); random.seed(2)
FPS = 30; TOTAL = 6.0; X2 = 46
world("#E3121F", "#8A0711"); M["tile"] = surface("tile", "#7A0F14", .22, .25, grain=.5); M["let"] = surface("let", "#F4EFE8", .38, 0., grain=.15, coat=.25); M["cream"] = surface("cream", "#D49A70", .55, 0., grain=.15); M["tred"] = surface("tred", "#D7151F", .28, 0., grain=.2, coat=.6)
# world 1: ball falls, floor ripples, the word rises
W1 = emp("w1"); TL = Tiles("tiles", M["tile"], 110, 44, .62, parent=W1, loc=(0, 6, 0)); root, L = letters("kata", "KENAPA?", 1.35, M["let"], (0, .9, 0), W1, width_max=5.0); H0 = 14; rise(L, H0 + 3, 1.35)
B = emp("ball"); disc_ = turn("bl", [(.62 * math.sin(math.pi * j / 48), -.62 * math.cos(math.pi * j / 48)) for j in range(49)], M["polish"], B, n=96); turn("bd", [(.60, -.10), (.632, -.10), (.632, .10), (.60, .10)], M["tred"], B, n=96); G = 30.
def bz(t):
    t0 = H0 / FPS
    if t < t0: return .62 + .5 * G * (t0 - t) * (t0 + .20 - t + .0)
    for v, d in ((9.2, 2 * 9.2 / G), (4.6, 2 * 4.6 / G), (2., 4 / G)):
        if t - t0 < d: q = t - t0; return .62 + v * q - .5 * G * q * q
        t0 += d
    return .62
for f in range(-1, int(TOTAL * FPS) + 2):
    t = f / FPS; u = max(0, t - H0 / FPS); x = 0 if u == 0 else .45 * eout(u / 1.2); y = -.2 - 2.9 * eout(u / 1.2); z = bz(t); s = 1 - .28 * math.exp(-u * 16) if 0 < u < .5 else 1.
    R = .68; kf(B, "location", (x, y, (z - .62) + .62 * R * s), f); kf(B, "scale", (R / s ** .5, R / s ** .5, R * s), f); kf(B, "rotation_euler", (1.1 - 1.4 * eout(u / 1.2), -1.8 * eout(u / 1.2), .3), f)
TL.hit(H0, 0, -6.2, .85, 9.5, .95, 1.6); TL.hit(H0 + 18, -1.6, -7.4, .22, 7, .6, .9)
# world 2: rice cooker draws itself, then turns solid, in striped window light
W2 = emp("w2", (X2, 0, 0)); fl = disc("fl", 14, .4, M["cream"], W2, (0, 0, -.4)); wall = box("wall", (40, .3, 24), M["cream"], W2, (0, 5.2, 8), bev=0); st = turn("st", [(0, 0), (1.95, 0), (2.02, .06), (2.02, .42), (1.94, .5), (0, .5)], M["let"], W2, (0, 0, 0), bev=.0); RC = emp("rc", (0, 0, .5), W2)
turn("body", [(0, 0), (1.10, 0), (1.22, .08), (1.34, .5), (1.38, 1.1), (1.36, 1.55), (1.33, 1.62), (0, 1.62)], M["tred"], RC, n=72); turn("rim", [(1.30, 1.60), (1.42, 1.62), (1.45, 1.69), (1.40, 1.76), (1.2, 1.76)], M["polish"], RC, n=72); turn("lid", [(1.36, 1.76), (1.28, 1.92), (1.0, 2.10), (.6, 2.21), (.2, 2.25), (0, 2.25)], M["let"], RC, n=72); turn("knob", [(0, 2.22), (.12, 2.22), (.12, 2.34), (.26, 2.40), (.27, 2.50), (.2, 2.56), (0, 2.57)], M["black"], RC, n=48)
for s in (-1, 1): plate(f"hd{s}", rounded(.34, .72, .15), .16, M["black"], RC, (s * 1.50, 0, 1.18), (math.pi / 2, 0, 0), .04)
plate("pan", rounded(1.0, .86, .12), .10, M["black"], RC, (0, -1.33, .62), (math.pi / 2, 0, 0), .03); box("lev", (.30, .16, .12), M["let"], RC, (0, -1.43, .48), bev=.03); [disc(f"led{i}", .055, .04, M[m], RC, (-.2 + .4 * i, -1.37, .84), (math.pi / 2, 0, 0), ch=.01, n=32) for i, m in enumerate(("tred", "let"))]
F2 = int(2.9 * FPS); draw_solid(RC, F2, .55, .2, .4, .014); slats((-5.5, -6, 6.5), (X2, 1.5, 2.2), M["black"], 11, .5, .62)
sun((-5.5, -6, 6.5), 2.15, 1.2); sun((7, 5, 4), 1.1, 4, (1, .75, .65), False)
c = camera(40, 4.5, emp("tg")); T = bpy.data.objects["tg"]; colour_render()
path_cam(c, [(0, (.7, -12.6, 4.4), (0, 0, 2.6), 40), (.47, (.5, -11.6, 3.0), (0, 0, 1.0), 40), (1.0, (.2, -9.9, 2.6), (0, .3, .75), 40), (2.35, (-.7, -9.3, 2.3), (0, .3, .75), 40), (2.85, (X2 + 2.6, -11.2, 2.2), (X2, 0, 1.75), 42), (4.3, (X2 + .2, -9.9, 2.7), (X2, 0, 1.7), 42), (TOTAL, (X2 - 1.7, -8.9, 3.0), (X2, 0, 1.65), 42)], FPS, TOTAL, [(H0 / FPS, .10)])
for t, x, y in ((0, 0, .3), (2.35, 0, .3), (2.85, X2, -1.2), (TOTAL, X2, -1.2)): kf(T, "location", (x, y, 1.5), t * FPS)
recolour(0, "#E3121F", "#8A0711"); recolour(2.55 * FPS, "#E3121F", "#8A0711"); recolour(2.68 * FPS, "#D9A07A", "#A8623E")
linear(); sc = bpy.context.scene; sc.render.fps = FPS; sc.frame_start = 0; sc.frame_end = int(TOTAL * FPS) - 1; bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath("motion_demo.blend")); print("SAVED")
