import bpy, sys, os, json, math, random, bmesh; bpy.ops.wm.read_factory_settings(use_empty=True); LOOK_DIR = "/home/claude/gps"; sys.path.insert(0, LOOK_DIR)
for q in ("look.py", "motion.py", "mech.py", "real.py", "tech.py"): exec(open(LOOK_DIR + "/" + q).read())
import dyn; init(); random.seed(2); FPS = 30; TOTAL = dyn.T; NF = int(round(TOTAL * FPS)); R = metals(); MAT.update(rubber=R["rubber"], dark=R["dark"], steel=R["steel"]); F = range(-1, NF + 1); mj = dyn.mj; pi = math.pi; V3 = Vector; ROOT = emp("root"); Z0 = dyn.Z0
x40 = open("ex40_film.py").read(); exec(x40[x40.index("def mesh("):x40.index("ball = [")]); ball = [(math.sin(pi * i / 40), -math.cos(pi * i / 40)) for i in range(41)]; AX = (pi / 2, 0, 0); rng = random.Random(5)
def emis(name, col, e, base=(.02, .02, .02)):
    m = bpy.data.materials.new(name); m.use_nodes = True; q = m.node_tree.nodes["Principled BSDF"]; q.inputs["Base Color"].default_value = (*base, 1); q.inputs["Emission Color"].default_value = (*lin(col), 1); q.inputs["Emission Strength"].default_value = e; return m
def glowm(name, a_="#BFE2FF", b_="#FF1420"):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = N(m.node_tree); b = m.node_tree.nodes["Principled BSDF"]; A = lambda a: t.n("ShaderNodeAttribute", attribute_name=a).outputs["Fac"]; c = t.mix(A("r"), lin(a_), lin(b_)); t.put(b.inputs["Emission Color"], c); b.inputs["Base Color"].default_value = (0, 0, 0, 1); t.put(b.inputs["Emission Strength"], A("e")); return m
wt = emis("wt", "#FFFFFF", .95); rd = emis("rd", "#FF1826", 1.5); warm = emis("warm", "#FFC070", 2.2); ROOTS = {}
# ---------- world 1: pier, sea, car, pin ----------
P1 = emp("pier"); wood = real("wood", "#6A5140", .55, "cast", metal=0., wear=.35, grime=.9, bump=.8); wl = -1.75
n = 44; _joined("planks", [(rng.uniform(-.05, .05), .18 + i * .36, -.05, 3.9 + rng.uniform(-.1, .1), .33, .10) for i in range(n)], wood, P1, .012)
_joined("beams", [(s * 1.5, 8., -.22, .22, 16., .24) for s in (-1, 0, 1)] + [(s * 1.95, 8.6, .09, .14, 14.6, .16) for s in (-1, 1)], wood, P1, .02)
for i in range(6):
    for s in (-1, 1): disc(f"pile{i}{s}", .17, 2.4, wood, P1, (s * 1.62, .35 + i * 2.9, -2.5), n=20)
LP = []
for i in range(4):
    for s in (-1, 1): y = 2.2 + i * 3.7; disc(f"lp{i}{s}", .035, 2.0, R["black"], P1, (s * 1.95, y, .1), n=16); turn(f"lh{i}{s}", [(0, .0), (.15, .0), (.17, .03), (.09, .16), (0, .18)], R["black"], P1, (s * 1.95, y, 2.16), n=24); turn(f"lb{i}{s}", [(.085 * a, .085 * b) for a, b in ball[::4]], warm, P1, (s * 1.95, y, 2.10), n=16)
sea = bpy.data.materials.new("sea"); sea.use_nodes = True; t = N(sea.node_tree); b_ = sea.node_tree.nodes["Principled BSDF"]; b_.inputs["Base Color"].default_value = (.002, .010, .022, 1); b_.inputs["Roughness"].default_value = .10; b_.inputs["Specular IOR Level"].default_value = .8; tc = t.n("ShaderNodeTexCoord").outputs["Object"]
def nz4(sc, sp, det, dis=.4, st=1.): x = t.n("ShaderNodeTexNoise", noise_dimensions="4D"); x.inputs["Scale"].default_value = sc; x.inputs["Detail"].default_value = det; x.inputs["Distortion"].default_value = dis; mp = t.n("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1, st, 1); t.l.new(tc, mp.inputs[0]); t.l.new(mp.outputs[0], x.inputs["Vector"]); t.l.new(t.m("MULTIPLY", _time(t), sp), x.inputs["W"]); return x.outputs[0]
wv = t.m("ADD", t.m("MULTIPLY", nz4(.55, .35, 3., .6, 1.7), 1.), t.m("MULTIPLY", nz4(2.6, .6, 3., .3, 1.5), .22)); bp = t.n("ShaderNodeBump"); bp.inputs["Strength"].default_value = .55; bp.inputs["Distance"].default_value = .30; t.l.new(wv, bp.inputs["Height"]); t.l.new(bp.outputs[0], b_.inputs["Normal"])
out = [n_ for n_ in sea.node_tree.nodes if n_.type == "OUTPUT_MATERIAL"][0]; mx = t.n("ShaderNodeMixShader"); em = t.n("ShaderNodeEmission"); em.inputs[0].default_value = (.0016, .0030, .0062, 1); t.put(mx.inputs[0], t.rng(t.n("ShaderNodeCameraData").outputs["View Distance"], 13., 42.)); t.l.new(b_.outputs[0], mx.inputs[1]); t.l.new(em.outputs[0], mx.inputs[2]); t.l.new(mx.outputs[0], out.inputs[0])
me = bpy.data.meshes.new("sea"); me.from_pydata([(-90, -90, 0), (90, -90, 0), (90, 90, 0), (-90, 90, 0)], [], [(0, 1, 2, 3)]); SEA = _add("sea", me, sea, P1, (0, 0, wl), (0, 0, 0)); bl = []; wi = [[], []]
for i in range(46):
    x = -34 + i * 1.5 + rng.uniform(-.4, .4); y = rng.uniform(30, 48); w = rng.uniform(1.3, 2.6); h = rng.uniform(2.2, 9.5) * (1.25 if abs(x) < 14 else .8); bl.append((x, y, wl + h / 2, w, w, h))
    for a in range(int(w / .36)):
        for c in range(int(h / .46)):
            if rng.random() < .42: wi[rng.random() < .75].append((x - w / 2 + .2 + a * .36, y - w / 2 - .02, wl + .35 + c * .46, .17, .03, .22))
_joined("city", bl, real("cty", "#141821", .6, "cast", metal=.1, wear=.1), P1, 0); _joined("win0", wi[0], emis("wn0", "#BFD8FF", .55), P1, 0); _joined("win1", wi[1], emis("wn1", "#FFB45A", .75), P1, 0)
# car: nose towards -y. CE = pivot at the pier edge, CB = body that slides
CE = emp("cpivot", (0, 0, 0), P1); CB = emp("cbody", (0, 0, 0), CE); crd = real("crd", "#B8040C", .22, "paint", metal=.2, wear=.12, grime=.4, coat=1.); blk = real("cblk", "#07080A", .30, "polish", metal=0., wear=0., grime=0., coat=.6); gl = real("cgl", "#05070B", .05, "polish", metal=0., wear=0., grime=0., coat=1., spec=.8)
def loft(name, ST, m, e=3.6, nr=40, cap=True):                          # stations (y, half width, z0, z1[, exponent])
    K = []; ys = np.linspace(0, len(ST) - 1, 6 * (len(ST) - 1) + 1); S_ = np.array([s[:4] for s in ST], float); vs = []; fs = []
    def cr(c, x): i = min(int(x), len(S_) - 2); f = x - i; a, b, d, g_ = [S_[min(max(i + j, 0), len(S_) - 1), c] for j in (-1, 0, 1, 2)]; return .5 * ((2 * b) + (d - a) * f + (2 * a - 5 * b + 4 * d - g_) * f * f + (3 * b - a - 3 * d + g_) * f ** 3) if c else S_[i, 0] * (1 - f) + S_[i + 1, 0] * f
    for x in ys:
        y, w, z0, z1 = (cr(c, x) for c in range(4))
        for k in range(nr): a = TAU * k / nr; c, s = math.cos(a), math.sin(a); vs.append((w * abs(c) ** (2 / e) * (1 if c > 0 else -1), y, (z0 + z1) / 2 + (z1 - z0) / 2 * abs(s) ** (2 / e) * (1 if s > 0 else -1)))
    for i in range(len(ys) - 1): fs += [(i * nr + k, i * nr + (k + 1) % nr, (i + 1) * nr + (k + 1) % nr, (i + 1) * nr + k) for k in range(nr)]
    fs += [tuple(range(nr)), tuple((len(ys) - 1) * nr + k for k in range(nr))[::-1]]; me = bpy.data.meshes.new(name); me.from_pydata(vs, [], [f[::-1] for f in fs]); return _add(name, me, m, CB, (0, 0, 0), (0, 0, 0), 40)
WB = 2.45; WR = .34                                                     # front axle at y=0, rear at WB
loft("cb", [(-.80, .58, .30, .62), (-.74, .74, .24, .70), (-.45, .86, .20, .79), (.2, .89, .20, .86), (.75, .89, .20, .92), (1.5, .90, .20, .96), (2.3, .90, .20, 1.0), (2.9, .86, .22, 1.0), (3.2, .76, .28, .96), (3.26, .64, .36, .88)], crd)
loft("cc", [(.46, .60, .84, .90), (.80, .70, .84, 1.16), (1.25, .69, .84, 1.42), (1.9, .68, .84, 1.46), (2.5, .67, .84, 1.36), (3.02, .62, .84, .98)], gl, 3.0); loft("cr", [(1.18, .56, 1.34, 1.425), (1.4, .60, 1.36, 1.475), (1.9, .60, 1.36, 1.492), (2.4, .58, 1.28, 1.40)], crd, 3.2)
for s in (-1, 1):
    tube(f"ap{s}", [(s * .675, .62, .93), (s * .655, .92, 1.22), (s * .60, 1.24, 1.415), (s * .59, 1.9, 1.455), (s * .58, 2.45, 1.36), (s * .60, 2.95, 1.02)], .032, crd, CB); tube(f"bp{s}", [(s * .715, 1.78, .94), (s * .655, 1.80, 1.28), (s * .60, 1.82, 1.44)], .030, blk, CB)
    loft(f"mi{s}", [(.66, .03, .98, 1.03), (.70, .09, .95, 1.07), (.80, .09, .95, 1.07), (.83, .04, .98, 1.04)], crd, 2.6, 16).location = (s * .86, .05, .02); tube(f"dl{s}", [(s * .895, .62, .90), (s * .905, .66, .36), (s * .905, 1.70, .34), (s * .905, 1.78, .92)], .006, blk, CB); box(f"dh{s}", (.02, .17, .03), R["chrome"], CB, (s * .905, 1.55, .78), bev=.008)
    for y in (0, WB):
        w = emp(f"w{s}{y}", (s * .79, y, WR), CB); w.rotation_euler = (0, s * pi / 2, 0); sp_ = emp(f"ws{s}{y}", (0, 0, 0), w); disc(f"ar{s}{y}", .42, .16, blk, w, (0, 0, -.055), n=48, ch=.02)
        turn(f"ty{s}{y}", [(.22, -.09), (.31, -.10), (.34, -.07), (.345, 0), (.34, .09), (.31, .13), (.22, .12)], R["rubber"], sp_, n=48); turn(f"ri{s}{y}", [(.235, .0), (.235, .115), (.215, .125), (.205, .10), (.20, .02), (0, .02)], R["steel"], sp_, n=48); disc(f"hb{s}{y}", .055, .05, R["chrome"], sp_, (0, 0, .06), n=24, ch=.012)
        for k in range(5): a = TAU * k / 5; box(f"sk{s}{y}{k}", (.16, .045, .03), R["alu"], sp_, (.13 * math.cos(a), .13 * math.sin(a), .085), (0, 0, a), bev=.01)
hl = emis("hl", "#FFF1D8", 3.2); tl = emis("tl", "#FF1018", 2.2)
for s in (-1, 1): loft(f"hl{s}", [(-.80, .05, .56, .60), (-.77, .15, .53, .655), (-.70, .17, .53, .67), (-.55, .10, .60, .68)], hl, 2.6, 20).location = (s * .54, 0, 0); box(f"tl{s}", (.36, .05, .10), tl, CB, (s * .50, 3.235, .78), bev=.02); box(f"fg{s}", (.20, .03, .035), hl, CB, (s * .55, -.765, .36), bev=.01)
box("gr", (.74, .05, .10), blk, CB, (0, -.795, .44), bev=.02); [box(f"gb{i}", (.70, .03, .012), R["chrome"], CB, (0, -.825, .41 + i * .03), bev=.003) for i in range(3)]; box("np", (.40, .02, .10), R["alu"], CB, (0, 3.27, .55), bev=.01); box("bmp", (1.5, .06, .06), blk, CB, (0, -.74, .25), bev=.02)
for s in (-1, 1): tube(f"wp{s}", [(s * .12 - .1, .56, .945), (s * .30 - .1, .84, 1.20)], .010, blk, CB)
pr = None; WH = [o for o in bpy.data.objects if o.name.startswith("ws")]; roll = 0.
for f in F:
    t = f / FPS; y, p = dyn.car(t); kf(CB, "location", (0, y, -.45 * p), f); kf(CE, "rotation_euler", (p, 0, 0), f); roll += 0 if pr is None or abs(y - pr) > .5 else (pr - y) / WR * (.25 if t < 5 else 1.); pr = y
    for o in WH: kf(o, "rotation_euler", (0, 0, (-1 if "s-1" in o.name else 1) * roll), f)
brd = real("brd", "#D8D9DC", .40, "paint", metal=0., wear=.3)
for s in (-1, 1):                                                        # barrier torn in two
    B = emp(f"bar{s}", (0, 0, 0), P1); box(f"bd{s}", (1.55, .05, .22), brd, B, (0, 0, 0), bev=.01); [box(f"bs{s}{i}", (.24, .056, .225), R["red"], B, (-.55 + i * .5, 0, 0), bev=.008) for i in range(3)]
    for f in F: t = dyn.w0(f / FPS); x = max(0., t + .12) if t < 10 else 9.; kf(B, "location", (s * (.85 + 1.5 * (1 - math.exp(-x * 1.3))), -.35 - 1.5 * (1 - math.exp(-x * 1.6)), .62 + 1.9 * x - 2.6 * x * x), f); kf(B, "rotation_euler", (3.1 * x, s * 1.9 * x, s * 2.3 * x), f)
for i in range(22):                                                     # splinters
    o = box(f"spl{i}", (rng.uniform(.05, .12), rng.uniform(.15, .42), .04), wood, P1, bev=.006); a, v, w, d0 = rng.uniform(-1.2, 1.2), rng.uniform(.5, 2.0), rng.uniform(-6, 6), rng.uniform(.0, .32)
    for f in F: t = dyn.w0(f / FPS); x = max(0., t - d0 + .1) if t < 10 else 9.; kf(o, "location", (a * (1 + .6 * x), -.05 - v * x, -.02 + (1.6 + .2 * v) * x - 3.6 * x * x), f); kf(o, "rotation_euler", (w * x, .7 * w * x, 1.2 * w * x), f)
PN = emp("pin", (0, 0, 0), P1); prd = real("prd", "#D4060F", .16, "paint", metal=.1, wear=0., grime=0., coat=1.); q = [(0, 0)]; r_ = .50; zc = 1.12
for i in range(41): a = -1.0 + (pi / 2 + 1.0) * i / 40; q.append((r_ * math.cos(a), zc + r_ * math.sin(a)))
q.insert(1, (.045, .03)); turn("pb", q, prd, PN, n=72); turn("pw", [(.245 * a, .12 * b) for a, b in ball], R["ceramic"], PN, (0, -.43, zc + .02), AX, n=48); turn("pw2", [(.245 * a, .12 * b) for a, b in ball], R["ceramic"], PN, (0, .43, zc + .02), AX, n=48)
plm = light("pinl", (0, 0, 0), (1., .12, .10), .4); hlp = light("hlp", (0, 0, 0), (1., .9, .75), .2); RG = [turn(f"rip{i}", [(.97, 0), (1.03, 0)], add("ripm", "#FF6A60", .5, .2, 1.) if i == 0 else bpy.data.materials["ripm"], P1, n=72) for i in range(3)]
for f in F:
    t = f / FPS; p, a = dyn.pin(t); kf(PN, "location", p, f); kf(PN, "scale", (1 - .18 * mj((dyn.w0(t) + .3) / 1.05) if dyn.w0(t) < 10 else 1.,) * 3, f); kf(PN, "rotation_euler", (a, .05 * math.sin(t * 2.), .22 * math.sin(t * 1.3) + .2), f); kf(bpy.data.objects["pinl"], "location", (p[0], p[1] - .7, p[2] + .5), f); y, pt = dyn.car(t); kf(bpy.data.objects["hlp"], "location", (0, y - 1.4, .5 - .3 * pt * 4), f)
    for i, o in enumerate(RG): u = (t * .45 + i / 3) % 1; kf(o, "location", (p[0], p[1], wl + .06), f); kf(o, "scale", (.2 + 1.5 * u,) * 2 + (1,), f); kp(o, .8 * (1 - u) * mj(u / .15) * (p[1] < -.8), f)
plm.energy = 30; hlp.energy = 45
# km posts in the sea, with the light that runs past them
font = bpy.data.fonts.load(LOOK_DIR + "/MontBold.ttf")
def txt(s, size, m=wt):
    c = bpy.data.curves.new(s, "FONT"); c.body = s; c.size = size; c.font = font; c.align_x = "CENTER"; c.align_y = "CENTER"; c.extrude = .01; o = bpy.data.objects.new("t", c); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); me.materials.clear(); me.materials.append(m); return me
KM = emp("km", (0, 0, 0), P1); ky = lambda k: .9 - 3. * k; tkm = lambda k: next(i / 300 for i in range(4500, 9000) if dyn.km(i / 300) >= k); kg = add("kgl", "#FF2A30", .8, 1.2, 1.)
for k in range(1, 12):
    for s in (-1, 1):
        y = ky(k); turn(f"kp{k}{s}", [(0, -1.2), (.16, -1.2), (.16, .0), (.07, .12), (.05, 1.25), (0, 1.25)], R["steel"], KM, (s * 1.35, y, wl), n=24); turn(f"kr{k}{s}", [(.165, -.02), (.175, .0), (.175, .12), (.165, .14)], R["red"], KM, (s * 1.35, y, wl + .02), n=24)
        o = turn(f"kl{k}{s}", [(.13 * a, .13 * b) for a, b in ball[::3]], kg, KM, (s * 1.35, y, wl + 1.36), n=20); tk = tkm(min(k, 11.3))
        for f in F: t = f / FPS; kp(o, .10 + 1.5 * mj((t - tk) / .1) * (.45 + .55 * math.exp(-max(0, t - tk) * 2.5)), f)
    pl_ = plate(f"kt{k}", rounded(.78, .50, .08), .04, R["black"], KM, (1.35, ky(k), wl + 1.85), (pi / 2, 0, 0), .01); o = bpy.data.objects.new(f"kn{k}", txt(f"{k} km", .20)); bpy.context.scene.collection.objects.link(o); o.parent = KM; o.location = (1.35, ky(k) - .035, wl + 1.85); o.rotation_euler = (pi / 2, 0, 0)
bm_ = add("beam", "#FFFFFF", .5, 2.2, 1.4, True); BH = turn("bhead", [(.16 * a, .30 * b) for a, b in ball], bm_, KM, n=32); BT = turn("btail", [(.0, 0), (.05, .6), (.10, 1.0)], add("beamt", "#FF4A48", .6, .8, 1., True), KM, n=24); BL = light("bl_", (0, 0, 0), (1., .5, .42), .3)
for f in F:
    t = f / FPS; y = .9 - 3 * dyn.km(t); on = mj((t - dyn.L0 + .1) / .15) * (1 - mj((t - dyn.L1 - .1) / .5)); z = -.35
    kf(BH, "location", (0, y, z), f); kf(BH, "rotation_euler", AX, f); kp(BH, on, f); L = min(7., max(.02, .9 - y)); kf(BT, "location", (0, y + L, z), f); kf(BT, "rotation_euler", (pi / 2, 0, 0), f); kf(BT, "scale", (1, 1, L), f); kp(BT, on * .8, f); BL.energy = 60 * on; BL.keyframe_insert("energy", frame=f); kf(bpy.data.objects["bl_"], "location", (0, y, .2), f)
# ---------- world 2: satellite clock above, phone clock on the Earth ----------
O2 = emp("orbit", (0, 0, Z0)); SA = emp("sat", (0, 0, 2.55), O2); foil = real("foil", "#D8962A", .24, "cast", bump=2.2, wear=.2, grime=.3); box("sb", (1.75, 1.3, 1.75), foil, SA, bev=.05); [box(f"sf{i}", (1.84, 1.38, .10), R["alu"], SA, (0, 0, s * .88), bev=.02) for i, s in enumerate((-1, 1))]; [box(f"sg{a}{b}", (.08, 1.36, 1.7), R["alu"], SA, (a * .87, b * .0, 0), bev=.015) for a in (-1, 1) for b in (0,)]
for i in range(12): a = TAU * i / 12; q = .52 if i % 2 else .26; turn(f"an{i}", [(0, -1.34), (.085, -1.34), (.097, -1.29), (.097, -.9), (0, -.9)], R["steel"], SA, (q * math.cos(a), q * math.sin(a), 0), n=24)
cell = real("cell", "#0C1640", .16, "brushed", metal=.5, wear=0., grime=0., bump=.2, coat=.9); turn("dish", [(0, .95), (.16, .97), (.32, 1.05), (.42, 1.15), (.44, 1.15), (.33, 1.02), (.16, .93), (0, .91)], R["ceramic"], SA, (.35, .1, 0), n=48)
for s in (-1, 1):
    disc(f"arm{s}", .05, .5, R["steel"], SA, (s * .85, .1, 0), (0, s * pi / 2, 0), n=24); W_ = emp(f"wing{s}", (s * 1.25, .1, 0), SA); W_.rotation_euler = (.30, 0, s * -.30)
    for k in range(2): x = s * (.62 + k * 1.26); box(f"pn{s}{k}", (1.20, .05, 1.45), R["alu"], W_, (x, .03, 0), bev=.01); _joined(f"ce{s}{k}", [(x - .44 + a * .293, -.004, -.56 + b * .28, .275, .02, .262) for a in range(4) for b in range(5)], cell, W_, .003)
def quads(name, Q, m): me = bpy.data.meshes.new(name); me.from_pydata([(*p, 0) for q in Q for p in q], [], [tuple(range(4 * i, 4 * i + 4)) for i in range(len(Q))]); me.materials.append(m); return me
def ray(a, r0, r1, w0, w1): c, s = math.sin(a), math.cos(a); return [(c * r0 + s * w0, s * r0 - c * w0), (c * r1 + s * w1, s * r1 - c * w1), (c * r1 - s * w1, s * r1 + c * w1), (c * r0 - s * w0, s * r0 + c * w0)]
def inst(me, p, loc): o = bpy.data.objects.new(me.name + "i", me); bpy.context.scene.collection.objects.link(o); o.parent = p; o.location = loc; o["hi"] = 0.; return o
D = .66; ticks = quads("ticks", [ray(TAU * i / 60, D * (.80 if i % 5 == 0 else .90), D, .014 if i % 5 == 0 else .006, .014 if i % 5 == 0 else .006) for i in range(60)], wt); hand = quads("hand", [ray(0, -.14, D * .93, .026, .013)] + [ray(TAU * i / 12, 0, .05, .0145, .0145) for i in range(12)], rd); ghost = quads("ghost", [ray(0, 0, D * .78, .014, .010)], wt)
SD = emp("sdial", (0, -.70, .06), SA, AX); disc("dbz", .80, .10, R["chrome"], SD, (0, 0, -.02), hole=.70, n=96, ch=.025); disc("dfc", .71, .05, blk, SD, (0, 0, -.02), n=96, ch=.005); inst(ticks, SD, (0, 0, .036)); HS = inst(hand, SD, (0, 0, .060)); HG = inst(ghost, SD, (0, 0, .048)); bolts("dbo", 8, .75, .022, R["dark"], SD, z=.08)
PH = emp("phone", (0, 0, -2.75), O2, AX); PH.scale = (1.42,) * 3; frm = real("frame", "#8E949F", .22, "brushed", wear=.5, grime=.3); plate("body", rounded(1.18, 2.40, .17), .10, frm, PH, (0, 0, -.05), (0, 0, 0), .025); tube("rim", [(x, y, 0) for x, y in rounded(1.18, 2.40, .17)], .034, frm, PH, cyc=True).location = (0, 0, .01)
scr = bpy.data.materials.new("scr"); scr.use_nodes = True; t = N(scr.node_tree); b_ = scr.node_tree.nodes["Principled BSDF"]; b_.inputs["Base Color"].default_value = (.004, .004, .006, 1); b_.inputs["Roughness"].default_value = .14; b_.inputs["Coat Weight"].default_value = 1.; sx = t.n("ShaderNodeSeparateXYZ"); t.l.new(t.n("ShaderNodeTexCoord").outputs["Object"], sx.inputs[0]); t.put(b_.inputs["Emission Color"], lin("#1B2434")); t.put(b_.inputs["Emission Strength"], t.m("MULTIPLY", t.rng(sx.outputs[1], -1.3, 1.2, 1., .35), .22)); plate("scrp", rounded(1.125, 2.345, .15), .03, scr, PH, (0, 0, .065), (0, 0, 0), .006)
DP = emp("pdial", (0, .42, .083), PH); DP.scale = (.72,) * 3; inst(ticks, DP, (0, 0, 0)); HP = inst(hand, DP, (0, 0, .018)); mp_ = [[(-.45, -.95), (-.30, -.95), (-.10, -.30), (-.25, -.30)], [(-.18, -.62), (.45, -.50), (.45, -.43), (-.16, -.55)], [(.10, -.95), (.17, -.95), (.33, -.30), (.26, -.30)]]; inst(quads("mapq", mp_, emis("mapm", "#7C8CA8", .35)), PH, (0, 0, .083)); mpn = emp("mpn", (.06, -.56, .10), PH); mpn.scale = (.20,) * 3; o = turn("mpb", q_ if (q_ := [(r, z) for r, z in [(0, 0), (.045, .03)] + [(r_ * math.cos(-1.0 + (pi / 2 + 1.0) * i / 40), zc + r_ * math.sin(-1.0 + (pi / 2 + 1.0) * i / 40)) for i in range(41)]]) else 0, prd, mpn, (0, 0, 0), (-pi / 2, 0, 0), n=40)
gm = glowm("gm"); b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=1, radius=1.); ico = np.array([v.co for v in b.verts]); fi = [tuple(v.index for v in f.verts) for f in b.faces]; b.free(); np.save("ico.npy", ico); n_ = len(ico)
wm = glowm("wm", "#FF1826", "#FF1826")
for nme, par, z in (("wedS", SD, .042), ("wedP", DP, .009)): o = mesh(nme, np.concatenate([dyn.fan(0, 6.2, .07, D * .78)]), dyn.FF, wm, 80, False); o.parent = par; o.location = (0, 0, z)
mesh("grav", dyn.grav(12., ico)[0], [tuple(q + i * n_ for q in f) for i in range(dyn.NG) for f in fi], gm, 80, False)
KN = emp("knob", (.66, -.66, -.70), SA, AX); turn("knb", [(0, 0), (.15, 0), (.15, .03), (.13, .05), (.13, .16), (.115, .18), (0, .18)], R["red"], KN, n=40); [box(f"kk{i}", (.02, .03, .10), R["red"], KN, (.135 * math.cos(TAU * i / 20), .135 * math.sin(TAU * i / 20), .10), (0, 0, TAU * i / 20), bev=.004) for i in range(20)]; box("kpt", (.02, .10, .01), wt, KN, (0, .06, .183), bev=0)
sgm = add("sigm", "#CFE8FF", .7, .9, 1.); SR = []
for i in range(9): o = turn(f"sr{i}", [(.965, -.0), (1., .03), (1.035, .0), (1., -.03)], sgm, O2, n=72); SR.append(o)
ln = disc("dline", .018, 1., add("dlm", "#FF2A30", .9, 1.2, 1.), O2, n=12, ch=.001); ztop, zbot = 1.10, -1.02
for f in F:
    t = f / FPS; g_ = dyn.G(t); kf(HS, "rotation_euler", (0, 0, -g_ - dyn.diff(t)), f); kf(HG, "rotation_euler", (0, 0, -g_), f); kf(HG, "scale", (max(1e-3, mj((dyn.diff(t) - .03) / .1)),) * 3, f); kf(HP, "rotation_euler", (0, 0, -g_), f); kf(KN, "rotation_euler", (pi / 2, 2.4 * mj((t - 21.75) / 1.0), 0), f)
    for i, o in enumerate(SR):
        if t < 10: u = (t - dyn.E0 - (i - 2) * .11) / (dyn.E1 - dyn.E0) if i < 5 else -1; k = (1. if i == 2 else .35)
        else: u = -1; k = 0
        v = min(1, max(0, u)); kf(o, "location", (0, 0, ztop + (zbot - ztop) * v), f); kf(o, "scale", (.30 + .34 * v,) * 3, f); kp(o, k * 1.5 * mj(u / .08) * (1 - mj((u - .93) / .07)) if 0 < u < 1 else 0, f)
    u = mj((t - 8.3) / .55) * (1 - mj((t - 9.55) / .35)); kf(ln, "location", (0, 0, ztop), f); kf(ln, "rotation_euler", (pi, 0, 0), f); kf(ln, "scale", (1, 1, max(.001, (ztop - zbot) * mj((t - 8.3) / .55))), f); kp(ln, u * 1.2, f)
    kf(SA, "rotation_euler", (.03 * math.sin(t * .9), .04 * math.sin(t * .8 + 1), .05 * math.sin(t * .7)), f)
em_ = bpy.data.materials.new("earth"); em_.use_nodes = True; t = N(em_.node_tree); q = em_.node_tree.nodes["Principled BSDF"]; tc = t.n("ShaderNodeTexCoord").outputs["Object"]; nz = t.n("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = .24; nz.inputs["Detail"].default_value = 9.; nz.inputs["Distortion"].default_value = .9; t.l.new(tc, nz.inputs["Vector"]); n2 = t.n("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = .13; n2.inputs["Detail"].default_value = 8.; t.l.new(tc, n2.inputs["Vector"])
c_ = t.mix(t.rng(n2.outputs[0], .50, .53), (.006, .03, .10), (.035, .075, .03)); c_ = t.mix(t.rng(nz.outputs[0], .54, .74), c_, (.62, .68, .76)); t.put(q.inputs["Base Color"], c_); q.inputs["Roughness"].default_value = .55; t.put(q.inputs["Emission Color"], c_); q.inputs["Emission Strength"].default_value = .25
ER = 14.; EC = (0, .3, -4.42 - ER); turn("earth", [(ER * a, ER * b) for a, b in ball], em_, O2, EC, n=128); at = add("atm", "#4FA8FF", .0, 1.0, 5.); o = turn("atmo", [(1.025 * ER * a, 1.025 * ER * b) for a, b in ball], at, O2, EC, n=128); o["k"] = .55
gst = random.Random(3); _joined("stars", [(gst.uniform(-60, 60), 70, gst.uniform(-2, 75)) + (gst.uniform(.05, .15),) * 3 for i in range(620)], emis("stm", "#DCE8FF", 1.), None, 0)
# ---------- teaser: a face under thousands of dots ----------
HD = emp("head", dyn.H); HD.scale = (.15,) * 3; HD.rotation_euler = (0, 0, pi / 2); Z = np.load("head.npz"); me = bpy.data.meshes.new("hd"); me.from_pydata(Z["v"].tolist(), [], Z["f"][:, ::-1].tolist()); hm = bpy.data.materials.new("hskin"); hm.use_nodes = True; t = N(hm.node_tree); q = hm.node_tree.nodes["Principled BSDF"]; tc = t.n("ShaderNodeTexCoord").outputs["Object"]; sx = t.n("ShaderNodeSeparateXYZ"); t.l.new(tc, sx.inputs[0]); X_, Y_, Z_ = sx.outputs
nz = t.n("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.5; nz.inputs["Detail"].default_value = 8.; t.l.new(tc, nz.inputs["Vector"]); t.put(q.inputs["Base Color"], t.mix(nz.outputs[0], lin("#7A4A34"), lin("#A86C4E"))); q.inputs["Roughness"].default_value = .52; q.inputs["Coat Weight"].default_value = .05; q.inputs["Subsurface Weight"].default_value = 0.; bp = t.n("ShaderNodeBump"); bp.inputs["Strength"].default_value = .12; bp.inputs["Distance"].default_value = .05; t.l.new(nz.outputs[0], bp.inputs["Height"]); t.l.new(bp.outputs[0], q.inputs["Normal"])
dpt = t.m("ADD", X_, 46.); PX = t.m("DIVIDE", t.m("MULTIPLY", Y_, 36.), dpt); PZ = t.m("DIVIDE", t.m("MULTIPLY", t.m("SUBTRACT", Z_, 0.), 36.), dpt); cs = .62; row = t.m("FLOOR", t.m("DIVIDE", PZ, cs)); u_ = t.m("ADD", t.m("DIVIDE", PX, cs), t.m("MULTIPLY", t.m("MODULO", t.m("ADD", row, 100.), 2.), .5)); fr = lambda v: t.m("SUBTRACT", t.m("SUBTRACT", v, t.m("FLOOR", v)), .5); fu, fz = fr(u_), fr(t.m("DIVIDE", PZ, cs)); dd = t.m("SQRT", t.m("ADD", t.m("MULTIPLY", fu, fu), t.m("MULTIPLY", fz, fz)))
sw = t.n("ShaderNodeValue", name="sweep"); dot = t.m("MULTIPLY", t.rng(dd, .17, .27, 1., 0.), t.m("MULTIPLY", t.rng(X_, 1., -2.), t.rng(t.m("ADD", Z_, sw.outputs[0]), 0., 1.5))); t.put(q.inputs["Emission Color"], lin("#FF1A22")); t.put(q.inputs["Emission Strength"], t.m("MULTIPLY", dot, 2.6))
for f in F: t_ = f / FPS; sw.outputs[0].default_value = -14 + 42 * mj((t_ - 25.35) / 1.0); sw.outputs[0].keyframe_insert("default_value", frame=f); kf(HD, "rotation_euler", (0, 0, pi / 2 + .42 - .30 * mj((t_ - 24.8) / 2.9)), f)
ho = _add("hd", me, hm, HD, (0, 0, 0), (0, 0, 0), 80); d = ho.modifiers.new("d", "DECIMATE"); d.ratio = .42
hb = bpy.data.materials.new("hbrow"); hb.use_nodes = True; hb.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.006, .004, .003, 1); hv = []; hf = []; from mathutils.bvhtree import BVHTree; bv = BVHTree.FromPolygons(Z["v"].tolist(), Z["f"].tolist())
def hair(p, d, L, w, m_=None): i = len(hv); p = V3(p); d = V3(d).normalized(); s = d.cross(V3((-1, 0, 0))).normalized() * w; hv.extend([tuple(p - s), tuple(p + s), tuple(p + d * L * .6 + s * .6), tuple(p + d * L)]); hf.append((i, i + 1, i + 2, i + 3))
for s in (-1, 1):
    for i in range(420):
        u = rng.random(); y = 1.15 + 3.7 * u; z = 3.45 + .75 * math.sin(pi * min(1, u * .95)) - .35 * u + rng.uniform(-.36, .36) * (1 - .6 * u); h = bv.ray_cast(V3((-20, s * y, z)), V3((1, 0, 0)))
        if h[0]: hair(h[0] + V3((-.04, 0, 0)), (-.10, s * (.55 + .5 * u), .75 - 1.0 * u), .75, .035)
    for i in range(60):
        u = i / 59; y = 1.9 + 2.4 * u; z = 1.02 - .28 * math.sin(pi * u); h = bv.ray_cast(V3((-20, s * y, z)), V3((1, 0, 0)))
        if h[0]: hair(h[0], (-.8, s * .25 * (u - .2), -.55), .62, .03)
me = bpy.data.meshes.new("brow"); me.from_pydata(hv, [], hf); _add("brow", me, hb, HD, (0, 0, 0), (0, 0, 0))
# ---------- visibility ----------
def hide(ob, seq):
    for o in ob:
        if o.type != "MESH": continue
        for t_, h in seq: o.hide_render = h; o.keyframe_insert("hide_render", frame=int(round(t_ * FPS)))
A1, A2, A3, A4, A5, A6 = 3.85, 16.95, 20.95, 23.35, 24.85, 28.0; kmf = family(KM)
hide([o for o in family(P1) if o not in kmf], [(0, False), (A1 + .1, True), (A2 - .15, False), (A3 + .1, True), (A4 - .15, False)]); hide(kmf, [(0, True), (A2 - .15, False), (A3 + .1, True)]); hide([o for o in family(O2) if o in family(SA) or o.name.startswith("sr") or o.name == "dline"], [(0, True), (A1 - .2, False), (A2 + .15, True), (A3 - .2, False), (A4 + .15, True)]); EA = [o for o in family(O2) if o not in family(SA) and not o.name.startswith("sr") and o.name != "dline"]
for o in EA:
    if o.type == "MESH": o.animation_data_clear() if o.animation_data and o.name in ("earth", "atmo") else None
hide(EA + [bpy.data.objects["grav"]], [(0, True), (4.5, False), (16.3, True), (17.1, True), (20.75, True), (23.5, True)]); hide(family(HD), [(0, True), (24.45, False)])
# ---------- light and camera ----------
darkroom(.36); c = camera(50, None); colour_render(); fast(8); ee = bpy.context.scene.eevee; ee.bloom_threshold = .9; ee.gtao_distance = .25
def area(n, loc, tg, e, col, sx=.5, sy=4.5):
    l = light(n, loc, col, typ="AREA"); l.shape = "RECTANGLE"; l.size = sx; l.size_y = sy; l.energy = e; bpy.data.objects[n].rotation_euler = (V3(tg) - V3(loc)).to_track_quat("-Z", "Y").to_euler()
CO = (.86, .93, 1.); S = V3((0, 0, Z0 + 2.5)); Q = V3((0, 0, Z0 - 2.4)); HQ = V3(dyn.H)
area("p1", (-4.5, -4.5, 3.2), (0, 1, .6), 210, CO, 1., 3.); area("p2", (4.5, 2.5, 3.), (0, 1, .6), 190, (1., .62, .40), .6, 3.); area("p3", (0, 9, 5.), (0, 2, .5), 160, (1., .74, .46), 3., 1.); area("s1", S + V3((-4.5, -5., 3.)), S, 330, (1., .95, .88)); area("s2", S + V3((5., -2.5, -2.)), S, 130, (.5, .72, 1.)); area("q1", Q + V3((-4., -5., 2.)), Q, 150, CO); area("q2", Q + V3((4., -1., 1.5)), Q, 120, (1., .5, .42)); area("h1", HQ + V3((-4.2, -2.6, 2.4)), HQ, 105, CO, .8, 3.); area("h2", HQ + V3((3.8, 1.6, 1.8)), HQ, 210, (.45, .68, 1.), .6, 4.); area("h3", HQ + V3((2.5, -4, -2.2)), HQ, 16, (1., .3, .25), 1., 1.)
Z = V3((0, 0, Z0)); q0 = (V3((2.5, -7.1, .55)), V3((.10, -.2, .95)), 50)
CK = [(0, *q0), (1.5, V3((3.2, -8.9, .9)), V3((.25, -.7, .50)), 50), (3.25, V3((3.3, -9.5, 1.5)), V3((.25, -.6, 1.1)), 50), (4.4, S + V3((1.5, -6.8, -.6)), S + V3((0, 0, .45)), 50), (5.9, S + V3((.4, -6.3, -.1)), S + V3((0, 0, .35)), 50), (7.0, Z + V3((-.6, -14.6, .6)), Z + V3((0, 0, .55)), 50), (9.3, Z + V3((.3, -14.2, .5)), Z + V3((0, 0, .55)), 50), (11.6, Z + V3((1.3, -14.0, .4)), Z + V3((0, 0, .55)), 50), (13.6, Z + V3((.2, -13.2, .9)), Z + V3((0, 0, .8)), 50), (14.9, S + V3((-.5, -5.6, .1)), S + V3((0, 0, .38)), 50), (16.2, S + V3((.2, -5.3, .1)), S + V3((0, 0, .38)), 50),
      (17.3, V3((1.5, -8.6, 2.0)), V3((.1, .5, 1.75)), 50), (18.75, V3((-.7, -26.0, 3.0)), V3((0, -14, 1.35)), 50), (20.2, V3((.9, -44.0, 3.2)), V3((0, -32.0, 1.2)), 50), (21.55, S + V3((.9, -5.8, -.5)), S + V3((.05, 0, .30)), 50), (22.65, S + V3((.3, -5.6, -.3)), S + V3((.0, 0, .35)), 50), (23.85, V3((3.9, -8.6, 2.5)), V3((0, .9, 1.75)), 50), (24.35, V3((3.9, -8.6, 2.3)), V3((.2, 1.2, 1.75)), 50), (25.45, HQ + V3((-.5, -8.4, .1)), HQ + V3((0, 0, .55)), 50), (27.35, HQ + V3((.5, -7.6, .1)), HQ + V3((0, 0, .5)), 50), (TOTAL, *q0)]
path_cam(c, CK, FPS, TOTAL, soft=.15); run(TOTAL); linear(); sc = bpy.context.scene; sc.render.fps = FPS; sc.frame_start = 0; sc.frame_end = NF - 1
for a in bpy.data.actions:
    for fc_ in a.fcurves:
        if fc_.data_path == "hide_render":
            for k_ in fc_.keyframe_points: k_.interpolation = "CONSTANT"
LG = {"pier": ("p1", "p2", "p3", "pinl", "hlp"), "orb": ("s1", "s2", "q1", "q2"), "hd": ("h1", "h2", "h3")}; vis = {"pier": [(0, 0), (A1 + .1, 1), (A2 - .15, 0), (A3 + .1, 1), (A4 - .15, 0)], "orb": [(0, 1), (A1 - .2, 0), (A2 + .15, 1), (A3 - .2, 0), (A4 + .15, 1)], "hd": [(0, 1), (24.45, 0), (28.5, 1)]}
for g_, L in LG.items():
    for n in L:
        o = bpy.data.objects[n]
        for t_, h in vis[g_]: o.hide_render = bool(h); o.keyframe_insert("hide_render", frame=int(round(t_ * FPS)))
for a in bpy.data.actions:
    for fc_ in a.fcurves:
        if fc_.data_path == "hide_render":
            for k_ in fc_.keyframe_points: k_.interpolation = "CONSTANT"
from bpy_extras.object_utils import world_to_camera_view as w2c
PT = dict(sat=lambda f: S + V3((.95, -.8, .5)), satc=lambda f: S + V3((0, -.75, -.95)), ph=lambda f: Q + V3((.85, -.1, .9)), line=lambda f: Z + V3((.1, 0, .1)), knob=lambda f: S + V3((.66, -.8, -.72)), pin=lambda f: V3(dyn.pin(f / FPS)[0]) + V3((0, 0, 1.7)))
LAB = {k_: [] for k_ in PT}
for f in range(NF):
    sc.frame_set(f)
    for k_, g_ in PT.items(): v = w2c(sc, c, g_(f)); LAB[k_].append((round(v.x * 1080, 1), round((1 - v.y) * 1920, 1)))
json.dump(LAB, open("lab.json", "w")); bpy.ops.wm.save_as_mainfile(filepath=LOOK_DIR + "/film.blend"); print("SAVED", len(bpy.data.objects), sum(len(o.data.vertices) for o in bpy.data.objects if o.type == "MESH"))
