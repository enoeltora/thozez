import sys, os, json
src = open("/home/claude/cook/cooker.py").read()
# --- kit cooker with a corrected seesaw: switch down = cooking, up = off
src = src.replace('LOOK_DIR = os.path.dirname(os.path.dirname(os.path.abspath(sys.argv[sys.argv.index("-P") + 1])))', 'LOOK_DIR = "/home/claude/cook"').replace("TOTAL = 8.0", "TOTAL = 26.5")
src = src.replace('lev = emp("lev", (0, .55, .13), C)', 'lev = emp("lev", (0, -1.0, .125), C)').replace('lev, (0, -1.02, 0), bev=0', 'lev, (0, .03, 0), bev=0').replace('lev, (0, -2.10, .02), bev=0', 'lev, (0, -1.02, .02), bev=0')
src = src.replace('.13, .12, M["rubber"], feet, (1.0 * math.cos(math.radians(a)), 1.0 * math.sin(math.radians(a)), 0)', '.13, .22, M["rubber"], feet, (1.0 * math.cos(math.radians(a)), 1.0 * math.sin(math.radians(a)), .12)')
src = src.replace('(.172, .598), (0, .598)', '(.172, .598), (0, .598)').replace('(0, .598)], GD[0], th, n=64)', '(0, .598)], FER, th, n=64)').replace('C = emp("cook")', 'FER = pal("gold", .3, .35)[0].copy(); C = emp("cook")')
i0 = src.index('cutturn("ld", ['); i1 = src.index('], WH, lid)')
_o = [(1.42 * __import__("math").sin(q * __import__("math").pi / 28), 1.80 + .48 * __import__("math").cos(q * __import__("math").pi / 28) ** .8) for q in range(14)] + [(1.42, 1.80)]
_i = [(1.38 * __import__("math").sin(q * __import__("math").pi / 28), 1.76 + .44 * __import__("math").cos(q * __import__("math").pi / 28) ** .8) for q in range(14)] + [(1.38, 1.76)]
src = src[:i0] + 'cutturn("ld", ' + repr(_i + _o[::-1])[:-1] + src[i1:]
src = src.replace('surface("rice", "#FFFFFF"', 'surface("rice", "#F2EADC"')
exec(src)
N_ = int(TOTAL * FPS); mj = minjerk; F = range(-1, N_ + 1)
def base(m): return m.node_tree.nodes["Principled BSDF"]
def unl(m):
    b = base(m)
    for k in ("Emission Strength", "Emission Color"):
        for l in list(b.inputs[k].links): m.node_tree.links.remove(l)
    return b
def anim(sock, keys):                                                       # smooth value track
    for f in F:
        t = f / FPS; v = keys[0][1]
        for (a, p), (b, q) in zip(keys, keys[1:]):
            if t >= a: v = p + (q - p) * mj((t - a) / (b - a))
        sock.default_value = v; sock.keyframe_insert("default_value", frame=f)
# ---------- times (from voice.py) ----------
K0, PRESS, UP, KL, DOWN, PH0, PH1 = .32, 4.0, 4.15, 17.72, 18.75, 21.55, 25.2
D = .13
for x in (-.13, .13): edged(box(f"pv{x}", (.05, .14, .30), DK[0], C, (x, -1.0, .06), bev=0), .012, DK)
turn("pin", [(0, -.18), (.035, -.18), (.035, .18), (0, .18)], M["polish"], C, (0, -1.0, .125), (0, math.pi / 2, 0), n=24)
# ---------- click: magnet, spring, lever ----------
def off(t):                                                                 # 0 = stuck (cooking), 1 = released
    if t < 2.5: return spring_to(t - K0, 3.4, .6)
    if t < 10: return 1 - mj((t - PRESS) / .5)
    if t < 23: return .10 * mj((t - 16.7) / .9) + .90 * spring_to(t - KL, 2.6, .6)
    return 0.
for f in F:
    a = off(f / FPS); kf(mag, "location", (0, 0, -D * a), f); kf(sp, "scale", (1, 1, 1 + D * a / .258), f); kf(lev, "rotation_euler", (-D * a, 0, 0), f)
anim(hb.inputs["Emission Strength"], [(-1, 1.3), (.35, 1.3), (1.1, .03), (4.1, .03), (5.0, 1.3), (KL + .05, 1.3), (KL + .8, .03), (22.4, .03), (23.2, 1.3)])
# ---------- lid, body leave and come back; lid dances on the steam ----------
def away(o, t0, t1, up=5.4):
    L = o.location.copy()
    for f in F: t = f / FPS; o.location = L + Vector((0, 0, up * (mj((t - t0) / 1.2) - mj((t - t1) / 1.3)))); o.keyframe_insert("location", frame=f)
away(body, UP + .15, DOWN); L0 = lid.location.copy()
for f in F:
    t = f / FPS; e = (1 - mj((t - .2) / 2.4)) if t < 12 else mj((t - 25.) / 1.); h = .055 * e * (math.sin(TAU * 1.9 * t + 1.2) * .5 + .5)
    lid.location = L0 + Vector((0, 0, h + 5.4 * (mj((t - UP) / 1.2) - mj((t - DOWN - .15) / 1.3)))); lid.rotation_euler = (.02 * e * math.sin(TAU * 1.9 * t), .03 * e * math.sin(TAU * 1.9 * t + .8), 0); lid.keyframe_insert("location", frame=f); lid.keyframe_insert("rotation_euler", frame=f)
# ---------- water ----------
PZ = [(.708, .87), (.80, 1.0), (.94, 1.07), (1.26, 1.09), (1.66, 1.135)]
def rin(z):
    for (a, r), (b, s) in zip(PZ, PZ[1:]):
        if z <= b: return r + (s - r) * max(0, (z - a) / (b - a))
    return 1.135
wm = surface("water", "#2E9BD6", .06, 0., grain=0, coat=.4); wb = base(wm); wm.blend_method = "BLEND"; wm.shadow_method = "NONE"; wm.show_transparent_back = False; [wm.node_tree.links.remove(l) for l in list(wb.inputs["Alpha"].links)]; wb.inputs["Alpha"].default_value = .58; unl(wm); wb.inputs["Emission Color"].default_value = (.03, .28, .62, 1); wb.inputs["Emission Strength"].default_value = .28
n = 14; zs = [.712 + (1.63 - .712) * i / n for i in range(n + 1)]; wat = cutturn("wat", [(0, zs[0])] + [(rin(z) - .004, z) for z in zs] + [(0, zs[-1])], (wm,) * 3, C, keep=(-49, 229)); bas = [v.co.copy() for v in wat.data.vertices]
wat.shape_key_add(name="Basis"); kl = wat.shape_key_add(name="lo")
for i, c in enumerate(bas): z = .712 + (c.z - .712) * .02; r = math.hypot(c.x, c.y); s = min(1, (rin(z) - .004) / r) if r > .5 else 1; kl.data[i].co = (c.x * s, c.y * s, z)
def level(t): return mj((t - 6.75) / 1.0) * (1 - .22 * mj((t - 8.2) / 3.2)) * (1 - mj((t - 11.55) / 1.5))
for f in F: t = f / FPS; q = level(t); kl.value = 1 - q; kl.keyframe_insert("value", frame=f)
wat.hide_render = True; wat.keyframe_insert("hide_render", frame=0); wat.hide_render = False; wat.keyframe_insert("hide_render", frame=int(6.8 * FPS)); wat.hide_render = True; wat.keyframe_insert("hide_render", frame=int(13.0 * FPS))
bm = surface("bub", "#E8F8FF", .1, 0., grain=0, coat=.5); unl(bm).inputs["Emission Color"].default_value = (.7, .9, 1, 1); base(bm).inputs["Emission Strength"].default_value = .35
g = random.Random(7)
for i in range(46):
    r = g.uniform(.08, .98); s = g.choice((-1, 1)); a = math.radians(-45 if s > 0 else 225); nx, ny = -abs(math.sin(a)) * s, -.7; o = turn(f"b{i}", [(0, -1), (.38, -.92), (.7, -.7), (.92, -.38), (1, 0), (.92, .38), (.7, .7), (.38, .92), (0, 1)], bm, C, n=14); P = g.uniform(.75, 1.3); ph = g.random(); R = g.uniform(.018, .042)
    z0 = .74 + max(0, r - .85) * 1.1
    for f in range(int(6.7 * FPS), int(13.1 * FPS)):
        t = f / FPS; u = (t / P + ph) % 1; top = .712 + .918 * level(t); z = z0 + (max(top, z0) - z0) * u; k = R * min(1, u * 5) * min(1, (1 - u) * 12) * (.5 + .7 * u) * min(1, max(0, (top - z0) * 6)); w = .02 * math.sin(9 * u + i)
        kf(o, "location", ((r + w) * math.cos(a) + s * .02, (r + w) * math.sin(a) - .045, z), f); kf(o, "scale", (max(k, 1e-4),) * 3, f)
# ---------- steam ----------
sm_ = bpy.data.materials.new("steam"); sm_.use_nodes = True; T_ = N(sm_.node_tree); sm_.node_tree.nodes.clear(); sm_.blend_method = "BLEND"; sm_.shadow_method = "NONE"
tc = T_.n("ShaderNodeTexCoord"); al = T_.n("ShaderNodeAttribute", attribute_type="OBJECT", attribute_name="al").outputs["Fac"]; ln = T_.n("ShaderNodeVectorMath", operation="LENGTH"); T_.l.new(tc.outputs["Object"], ln.inputs[0]); oi = T_.n("ShaderNodeObjectInfo"); nz = T_.n("ShaderNodeTexNoise", noise_dimensions="4D"); nz.inputs["Scale"].default_value = 1.5; nz.inputs["Detail"].default_value = 4; T_.l.new(tc.outputs["Object"], nz.inputs["Vector"]); T_.l.new(T_.m("MULTIPLY", oi.outputs["Random"], 40.), nz.inputs["W"])
A_ = T_.m("MULTIPLY", T_.m("MULTIPLY", T_.rng(ln.outputs["Value"], .25, 1., 1., 0.), T_.rng(nz.outputs[0], .36, .74)), al); em = T_.n("ShaderNodeEmission"); em.inputs[0].default_value = (.72, .84, 1, 1); em.inputs[1].default_value = .75; tr = T_.n("ShaderNodeBsdfTransparent"); mx = T_.n("ShaderNodeMixShader"); T_.l.new(A_, mx.inputs[0]); T_.l.new(tr.outputs[0], mx.inputs[1]); T_.l.new(em.outputs[0], mx.inputs[2]); so = T_.n("ShaderNodeOutputMaterial"); T_.l.new(mx.outputs[0], so.inputs[0])
for i in range(16):
    me = bpy.data.meshes.new(f"st{i}"); me.from_pydata([(-1, 0, -1), (1, 0, -1), (1, 0, 1), (-1, 0, 1)], [], [(0, 1, 2, 3)]); o = _add(f"st{i}", me, sm_, C, (0, 0, 0), (0, 0, 0)); ph = i / 16; P = 2.6; a = g.uniform(0, TAU); q = g.uniform(.5, 1)
    for f in F:
        t = f / FPS; u = (t / P + ph) % 1; e = max((1 - mj((t - .5) / 2.2)) if t < 12 else mj((t - 24.6) / 1.2), 0); wv = mj((t - 7.2) / .8) * (1 - mj((t - 11.9) / 1.2)); al_ = (e * .62 + wv * .42) * math.sin(math.pi * u) ** 1.2; z = (2.05 if e > 0 and wv == 0 else 1.55) + 2.0 * u; rr = (1.42 if wv == 0 else .75) * q
        kf(o, "location", (rr * math.cos(a) * (1 + .15 * u) + .15 * math.sin(3 * u + i), rr * abs(math.sin(a)) * .8, z), f); kf(o, "scale", (.35 + .75 * u,) * 3, f); kf(o, "rotation_euler", (0, a + .8 * u, .25), f); o["al"] = al_; o.keyframe_insert('["al"]', frame=f)
# ---------- thermometer in the rice ----------
tm = emp("tm", (.60, .28, 1.12), C, (0, .10, 0)); gl = surface("glass", "#CFEFFF", .05, 0., grain=0, coat=1.); gl.blend_method = "BLEND"; gl.shadow_method = "NONE"; [gl.node_tree.links.remove(l) for l in list(base(gl).inputs["Alpha"].links)]; base(gl).inputs["Alpha"].default_value = .20; gl.show_transparent_back = False
turn("tb", [(0, -.05), (.10, -.05), (.10, 1.95), (.07, 2.02), (0, 2.04)], gl, tm, n=40); turn("cap", [(0, 1.93), (.115, 1.93), (.115, 2.08), (.08, 2.13), (0, 2.13)], RD[0], tm, n=40, bev=.01); turn("bk", [(0, -.1), (.115, -.1), (.115, .10), (0, .10)], SV[0], tm, n=40)
bpt = box("bpl", (.115, .02, 1.75), WH[0], tm, (0, .05, 1.02), bev=0)
for i in range(18): z = .25 + i * .09; box(f"tk{i}", (.075 if i % 3 == 0 else .045, .012, .012), BK[0], tm, (.015, .034, z), bev=0)
rm = surface("merc", "#E8101C", .2, 0., grain=0, coat=.6); b_ = unl(rm); b_.inputs["Emission Color"].default_value = (1, .02, .02, 1); b_.inputs["Emission Strength"].default_value = .55
col = turn("col", [(0, 0), (.034, 0), (.034, 1), (0, 1)], rm, tm, (0, 0, .05), n=24); Z100 = 1.10
def temp(t): return Z100 * (.35 + .65 * mj((t - 6.9) / 1.2)) + .50 * mj((t - 12.6) / 1.2) + .006 * math.sin(5 * t)
for f in F: kf(col, "scale", (1, 1, temp(f / FPS)), f)
mk = emp("mk", (.10, 0, .05 + Z100), tm)
mr = turn("mring", [(.105, -.018), (.128, -.018), (.128, .018), (.105, .018)], GD[0], tm, (0, 0, .05 + Z100), n=40)
for o in family(tm):                                                       # visible only while the pot is open
    if o.type == "MESH":
        for t, h in ((0, True), (5.9, False), (19.4, True)): o.hide_render = h; o.keyframe_insert("hide_render", frame=int(t * FPS))
for f in F: t = f / FPS; kf(tm, "location", (.60, .28, 1.12 + 3.6 * (1 - mj((t - 5.95) / 1.1) + mj((t - 18.45) / 1.0))), f)
# ---------- ferrite heats up, magnetic pull (thin red arcs) dies ----------
fb = unl(FER); fb.inputs["Emission Color"].default_value = (1, .10, .01, 1); anim(fb.inputs["Emission Strength"], [(-1, 0), (12.9, 0), (15.3, 2.6), (KL, 3.0), (20.5, 0)])
# ---------- teaser: phone + fingertip ----------
Q = emp("ph", (5.4, 0, 0)); PB = emp("pb", (0, .3, 1.75), Q, (math.radians(-14), 0, math.radians(-10)))
edged(plate("pf", rounded(1.62, 3.3, .24), .16, SV[0], PB, (0, .08, 0), (math.pi / 2, 0, 0), .02), .03, SV)
sc_m = bpy.data.materials.new("scr"); sc_m.use_nodes = True; Y = N(sc_m.node_tree); sc_m.node_tree.nodes.clear(); tc = Y.n("ShaderNodeTexCoord").outputs["Object"]; sx = Y.n("ShaderNodeSeparateXYZ"); Y.l.new(tc, sx.inputs[0]); cx = Y.n("ShaderNodeValue", name="cx"); cy = Y.n("ShaderNodeValue", name="cy"); on = Y.n("ShaderNodeValue", name="on"); tv = Y.n("ShaderNodeValue", name="tv")
line = lambda v: Y.rng(Y.m("ABSOLUTE", Y.m("SUBTRACT", Y.m("FRACT", Y.m("DIVIDE", v, .13)), .5)), .40, .47)
dx = Y.m("SUBTRACT", sx.outputs[0], cx.outputs[0]); dy = Y.m("SUBTRACT", sx.outputs[1], cy.outputs[0]); dd = Y.m("SQRT", Y.m("ADD", Y.m("MULTIPLY", dx, dx), Y.m("MULTIPLY", dy, dy))); grid = Y.m("MAXIMUM", line(sx.outputs[0]), line(sx.outputs[1])); glow = Y.m("MULTIPLY", Y.rng(dd, .05, .62, 1., 0.), on.outputs[0]); ring = Y.m("MULTIPLY", Y.m("MULTIPLY", Y.rng(Y.m("SINE", Y.m("SUBTRACT", Y.m("MULTIPLY", dd, 22.), tv.outputs[0])), .6, 1.), Y.rng(dd, .1, 1.0, 1., 0.)), on.outputs[0])
ea = Y.n("ShaderNodeEmission"); Y.put(ea.inputs[0], (.16, .55, 1.)); Y.l.new(Y.m("ADD", Y.m("MULTIPLY", grid, .20), .012), ea.inputs[1]); eb = Y.n("ShaderNodeEmission"); Y.put(eb.inputs[0], (1., .03, .04)); Y.l.new(Y.m("ADD", Y.m("MULTIPLY", Y.m("MULTIPLY", glow, Y.m("ADD", .35, grid)), 1.7), Y.m("MULTIPLY", ring, .5)), eb.inputs[1]); ad = Y.n("ShaderNodeAddShader"); Y.l.new(ea.outputs[0], ad.inputs[0]); Y.l.new(eb.outputs[0], ad.inputs[1]); gs = Y.n("ShaderNodeBsdfGlossy"); gs.inputs[0].default_value = (.010, .010, .012, 1); gs.inputs[1].default_value = .12; a2 = Y.n("ShaderNodeAddShader"); Y.l.new(ad.outputs[0], a2.inputs[0]); Y.l.new(gs.outputs[0], a2.inputs[1]); oo = Y.n("ShaderNodeOutputMaterial"); Y.l.new(a2.outputs[0], oo.inputs[0])
plate("scr", rounded(1.50, 3.16, .19), .02, sc_m, PB, (0, -.02, 0), (math.pi / 2, 0, 0), .002)
with bpy.data.libraries.load("/home/claude/cook/finger.blend") as (a_, b_l): b_l.objects = [n for n in a_.objects if n.startswith(("FINGER", "nl"))]
fg = [o for o in b_l.objects if o.name.startswith("FINGER")][0]
for o in b_l.objects: bpy.context.scene.collection.objects.link(o)
TI = emp("tip", (0, 0, 0), PB); fg.parent = TI; fg.rotation_mode = "XYZ"; fg.scale = (.23,) * 3; fg.location = (0, 0, 0)
fg.rotation_euler = (math.radians(152), 0, 0)                               # finger comes from the lower front, pulp on the glass
def touch(t): u = t - PH0; return (-.18 + .55 * mj((u - 1.5) / 1.3), .45 - .75 * mj((u - 1.5) / 1.3), mj((u - .75) / .5) * (1 - mj((u - 3.4) / .5)))
for f in range(int((PH0 - .2) * FPS), N_ + 1):
    x, y, p = touch(f / FPS); kf(TI, "location", (x, -.12 - .9 * (1 - p), y - .3 * (1 - p)), f)
    for s_, v in ((cx, x), (cy, y), (on, p), (tv, f / FPS * 9)): s_.outputs[0].default_value = v; s_.outputs[0].keyframe_insert("default_value", frame=f)
# ---------- stage, camera ----------
fl = stage(dark=[(3.9, 5.0, .035), (20.4, 19.2, .035), (21.2, 22.0, .035), (26.2, 25.3, .035)]); fl.location.z = -.10
for n_, loc, e, c_ in (("pk", (3.0, -4, 5), 60, (1, .93, .86)), ("pr", (7.8, 1.6, 3.2), 120, (1, .16, .06)), ("pl", (2.8, 1.8, 3), 160, (.45, .72, 1))):
    L = bpy.data.lights.new(n_, "AREA"); L.energy = e; L.size = 1.8; L.color = c_; L.use_shadow = n_ == "pk"; q = bpy.data.objects.new(n_, L); bpy.context.scene.collection.objects.link(q); q.location = loc; q.rotation_euler = (Vector((5.4, 0, 1.6)) - q.location).to_track_quat("-Z", "Y").to_euler()
T = emp("tg"); c = camera(50, 5.6, T); colour_render(); fast()
KEY0 = ((2.8, -8.3, 3.2), (.02, -.1, 1.28), 50)
CK = [(0, *KEY0), (2.2, (1.3, -7.9, 2.9), (0, 0, 1.25), 50), (4.0, (.2, -7.4, 2.3), (0, 0, 1.05), 50), (5.4, (-.45, -4.0, 1.05), (0, -.1, .52), 56), (6.5, (-.25, -4.0, 1.05), (0, -.1, .54), 56), (8.0, (.35, -7.0, 2.35), (.05, 0, 1.55), 50), (13.4, (-.35, -6.5, 2.2), (.08, 0, 1.52), 50), (14.9, (-.35, -3.7, .95), (0, -.1, .50), 58), (17.4, (.18, -3.3, .85), (0, -.1, .46), 58), (18.6, (.35, -4.0, 1.1), (0, -.1, .55), 56), (20.3, (.9, -7.8, 2.8), (0, 0, 1.25), 50), (21.3, (1.7, -7.8, 2.7), (.6, 0, 1.3), 50), (22.7, (4.4, -6.6, 2.5), (5.4, 0, 1.85), 50), (24.9, (5.3, -6.1, 2.2), (5.4, 0, 1.8), 50), (TOTAL, *KEY0)]
path_cam(c, CK, FPS, TOTAL, [(KL, .025)])
for f in F:
    t = f / FPS; b = bpy.context.scene; q = [k for k in CK if k[0] <= t] or CK[:1]; i = min(CK.index(q[-1]), len(CK) - 2); u = mj((t - CK[i][0]) / (CK[i + 1][0] - CK[i][0])); y = [-1.0 if k[3] == 50 and k[2][0] < 4 else -.15 for k in CK]; p = Vector(CK[i][2]).lerp(Vector(CK[i + 1][2]), u); kf(T, "location", (p.x, y[i] + (y[i + 1] - y[i]) * u, p.z), f)
linear(); sc = bpy.context.scene; sc.render.fps = FPS; sc.frame_start = 0; sc.frame_end = N_ - 1; sc.view_settings.view_transform = "Standard"
for a in bpy.data.actions:
    for fc in a.fcurves:
        if fc.data_path == "hide_render":
            for k in fc.keyframe_points: k.interpolation = "CONSTANT"
from bpy_extras.object_utils import world_to_camera_view as w2c
LAB = {k: [] for k in ("fer", "mag", "mk", "wat")}
for f in range(N_):
    sc.frame_set(f); mz = mag.location.z
    for k, p in (("fer", Vector((.17, -.03, .53))), ("mag", Vector((.17, -.03, .40 + mz))), ("mk", mk.matrix_world.translation), ("wat", Vector((-.62, -.64, 1.15)))): v = w2c(sc, c, p); LAB[k].append((round(v.x * 1080, 1), round((1 - v.y) * 1920, 1)))
json.dump(LAB, open("/home/claude/cook/lab.json", "w")); bpy.ops.wm.save_as_mainfile(filepath="/home/claude/cook/film.blend"); print("SAVED")
