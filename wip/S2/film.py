import bpy, sys, os, json, math, random; bpy.ops.wm.read_factory_settings(use_empty=True); LOOK_DIR = "/home/claude/gunung"; sys.path.insert(0, LOOK_DIR)
for q in ("look.py", "motion.py", "mech.py", "real.py", "tech.py"): exec(open(LOOK_DIR + "/" + q).read())
import dyn; from dyn import mj, T, B, D, TV, TB, TCAP, TJ
init(); random.seed(2); FPS = 30; TOTAL = T; NF = int(round(TOTAL * FPS)); R = metals(); pi = math.pi; F = range(-1, NF + 1); V3 = Vector; rg = np.random.default_rng(1)
def mesh(name, vs, fs, m, attrs=(), smooth=True, far=False, parent=None):
    vs = np.asarray(vs, np.float32); n = len(vs)
    if far: vs = np.concatenate([vs, [[-60, -60, -60], [60, 60, 60]]])
    me = bpy.data.meshes.new(name); me.from_pydata(vs.tolist(), [], [tuple(map(int, f)) for f in fs])
    for k, a in dict(attrs).items(): at = me.attributes.new(k, "FLOAT", "POINT"); at.data.foreach_set("value", np.concatenate([np.asarray(a, np.float32), np.zeros(len(vs) - n)]).astype(np.float32))
    me.polygons.foreach_set("use_smooth", [smooth] * len(me.polygons)); me.materials.append(m); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.parent = parent; return o
def grid(nu, nv, wrap=False): return [(i * nv + j, (i + 1) % nu * nv + j, (i + 1) % nu * nv + j + 1, i * nv + j + 1) for i in range(nu if wrap else nu - 1) for j in range(nv - 1)]
def nd(m): m.use_nodes = True; return N(m.node_tree), m.node_tree.nodes["Principled BSDF"]
def nz(t, sc, det=5., ro=.55, dist=0., vec=None, dim="3D"):
    x = t.n("ShaderNodeTexNoise", noise_dimensions=dim); x.inputs["Scale"].default_value = sc; x.inputs["Detail"].default_value = det; x.inputs["Roughness"].default_value = ro; x.inputs["Distortion"].default_value = dist; t.l.new(vec or t.n("ShaderNodeTexCoord").outputs["Object"], x.inputs["Vector"]); return x.outputs[0]
def bump(t, b, h, st=.5, d=.05): x = t.n("ShaderNodeBump"); x.inputs["Strength"].default_value = st; x.inputs["Distance"].default_value = d; t.l.new(h, x.inputs["Height"]); t.l.new(x.outputs[0], b.inputs["Normal"])
def emis(name, c, st):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = N(m.node_tree); m.node_tree.nodes.clear(); e = t.n("ShaderNodeEmission"); e.inputs[0].default_value = (*lin(c), 1); e.inputs[1].default_value = st; t.l.new(e.outputs[0], t.n("ShaderNodeOutputMaterial").inputs[0]); m.shadow_method = "NONE"; return m
def attr(t, a): return t.n("ShaderNodeAttribute", attribute_name=a).outputs["Fac"]
def prop(t, a): return t.n("ShaderNodeAttribute", attribute_name=a, attribute_type="OBJECT").outputs["Fac"]
# ---------- materials ----------
def lavacol(t, f): return t.mix(t.rng(f, .55, .95), t.mix(t.rng(f, .12, .6), (.16, .004, .001), (1., .085, .006)), (1., .50, .09))
rock = bpy.data.materials.new("rock"); t, b = nd(rock); n1 = nz(t, 1.6, 9., .62); n2 = nz(t, 9., 8., .7); c_ = t.mix(t.rng(n1, .38, .66), (.012, .012, .015), (.060, .054, .052)); c_ = t.mix(t.m("MULTIPLY", attr(t, "cr"), t.rng(n2, .4, .7)), c_, (.17, .16, .16)); t.put(b.inputs["Base Color"], c_); b.inputs["Roughness"].default_value = .72; bump(t, b, t.m("ADD", t.m("MULTIPLY", n1, .7), t.m("MULTIPLY", n2, .5)), .9, .16)
lv = t.m("MULTIPLY", attr(t, "lava"), t.mixf(.75, 1., t.rng(nz(t, 7., 4., .6, .6), .36, .60)), None, True); t.put(b.inputs["Emission Color"], lavacol(t, lv)); t.put(b.inputs["Emission Strength"], t.m("MULTIPLY", t.m("MULTIPLY", t.rng(lv, .08, .7), 5.), prop(t, "k")))
cutm = bpy.data.materials.new("cut"); t, b = nd(cutm); sx = t.n("ShaderNodeSeparateXYZ"); t.l.new(t.n("ShaderNodeTexCoord").outputs["Object"], sx.inputs[0]); w = t.m("ADD", sx.outputs[2], t.m("MULTIPLY", nz(t, .55, 4.), 1.5)); cr = t.n("ShaderNodeValToRGB"); e = cr.color_ramp; e.interpolation = "EASE"
for i, (p, c) in enumerate(((0, "#2A1214"), (.12, "#4A1E1C"), (.2, "#1E1518"), (.33, "#5A2A22"), (.42, "#2B2024"), (.55, "#6E3A2C"), (.64, "#33262A"), (.78, "#54403C"), (.9, "#241C20"), (1, "#4A3A38"))):
    q = e.elements[i] if i < 2 else e.elements.new(p); q.position = p; q.color = (*lin(c), 1)
t.l.new(t.m("FRACT", t.m("MULTIPLY", w, .30)), cr.inputs[0]); g1 = nz(t, 7., 9., .72); fine = nz(t, 34., 5., .7); hot = attr(t, "hot"); t.put(b.inputs["Base Color"], t.mix(t.rng(g1, .30, .66), t.mix(.6, cr.outputs[0], (.008, .006, .008)), cr.outputs[0])); b.inputs["Roughness"].default_value = .62; bump(t, b, t.m("ADD", g1, t.m("MULTIPLY", fine, .4)), .7, .07); t.put(b.inputs["Emission Color"], (1., .10, .01)); t.put(b.inputs["Emission Strength"], t.m("MULTIPLY", hot, prop(t, "k")))
def magma(name, speed, sc=1.5, pw=3.2, lo=.0):
    m = bpy.data.materials.new(name); t, b = nd(m); mp = t.n("ShaderNodeMapping"); t.l.new(t.n("ShaderNodeTexCoord").outputs["Object"], mp.inputs[0]); mp.inputs["Scale"].default_value = (1, 1, .55); cx = t.n("ShaderNodeCombineXYZ"); t.put(cx.inputs[2], t.m("MULTIPLY", _time(t), -speed)); t.l.new(cx.outputs[0], mp.inputs["Location"]); a = nz(t, sc, 6., .58, 1.1, mp.outputs[0]); f = t.rng(a, .30 - lo, .72 - lo); t.put(b.inputs["Base Color"], (.02, .004, .003)); b.inputs["Roughness"].default_value = .35; bump(t, b, a, .5, .08); t.put(b.inputs["Emission Color"], lavacol(t, f)); t.put(b.inputs["Emission Strength"], t.m("ADD", .25, t.m("MULTIPLY", t.m("POWER", f, 1.6), pw))); return m
MV = magma("magV", .55); ML = magma("magL", .5, 1.3, 2.3, -.02); MR = magma("magR", .10, 2.0, 2.6, -.05)
bubm = bpy.data.materials.new("bubm"); bubm.use_nodes = True; t = N(bubm.node_tree); bubm.node_tree.nodes.clear(); bubm.blend_method = "BLEND"; bubm.shadow_method = "NONE"; bubm.show_transparent_back = False; lw = t.n("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .5; fc = lw.outputs["Facing"]; gl = t.n("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = .08; gl.inputs[0].default_value = (1, 1, 1, 1); tr = t.n("ShaderNodeBsdfTransparent"); em = t.n("ShaderNodeEmission"); em.inputs[0].default_value = (.80, .92, 1., 1); t.put(em.inputs[1], t.m("MULTIPLY", attr(t, "e"), t.m("ADD", .16, t.m("MULTIPLY", t.m("POWER", fc, 2.2), 1.7)))); ad = t.n("ShaderNodeAddShader"); mx = t.n("ShaderNodeMixShader"); t.put(mx.inputs[0], t.m("ADD", .05, t.m("MULTIPLY", t.m("POWER", fc, 2.5), .35))); t.l.new(tr.outputs[0], mx.inputs[1]); t.l.new(gl.outputs[0], mx.inputs[2]); t.l.new(mx.outputs[0], ad.inputs[0]); t.l.new(em.outputs[0], ad.inputs[1]); o_ = t.n("ShaderNodeOutputMaterial"); t.l.new(ad.outputs[0], o_.inputs[0])
ashm = bpy.data.materials.new("ashm"); t, b = nd(ashm); n1 = nz(t, 3.2, 7., .66); t.put(b.inputs["Base Color"], t.mix(t.rng(n1, .35, .68), (.030, .027, .030), (.135, .125, .125))); b.inputs["Roughness"].default_value = .95; b.inputs["Specular IOR Level"].default_value = .1; bump(t, b, n1, .8, .16); en = attr(t, "e"); t.put(b.inputs["Emission Color"], t.mix(t.rng(en, .3, 2.2), (.75, .035, .008), (1., .27, .04))); t.put(b.inputs["Emission Strength"], t.m("MULTIPLY", en, t.rng(n1, .25, .7, .35, 1.3)))
embm = bpy.data.materials.new("embm"); t, b = nd(embm); en = attr(t, "e"); t.put(b.inputs["Base Color"], (.01, .004, .003)); t.put(b.inputs["Emission Color"], t.mix(t.rng(en, 1.8, 5.5), (1., .10, .012), (1., .58, .16))); t.put(b.inputs["Emission Strength"], t.m("MULTIPLY", en, 1.7)); embm.shadow_method = "NONE"
def plain(name, c, ro, **k):
    m = bpy.data.materials.new(name); t, b = nd(m); b.inputs["Base Color"].default_value = (*lin(c), 1); b.inputs["Roughness"].default_value = ro
    for a, v in k.items(): b.inputs[a.replace("_", " ")].default_value = v
    return m
foamm = plain("foamm", "#F3C9C9", .42, Coat_Weight=.4); t = N(foamm.node_tree); bump(t, foamm.node_tree.nodes["Principled BSDF"], nz(t, 16., 3.), .5, .03); foamm.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1, .35, .35, 1); foamm.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .10
dropm = plain("dropm", "#C80F22", .08, Coat_Weight=1.); dropm.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1, .03, .05, 1); dropm.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .25
soda = bpy.data.materials.new("soda"); t, b = nd(soda); lw = t.n("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .5; fc = lw.outputs["Facing"]; b.inputs["Base Color"].default_value = (.26, .004, .010, 1); b.inputs["Roughness"].default_value = .22; sz = t.n("ShaderNodeSeparateXYZ"); t.l.new(t.n("ShaderNodeTexCoord").outputs["Object"], sz.inputs[0]); t.put(b.inputs["Emission Color"], t.mix(t.m("POWER", fc, 1.5), (.62, .006, .018), (1., .05, .05))); t.put(b.inputs["Emission Strength"], t.m("ADD", .14, t.m("MULTIPLY", t.rng(nz(t, .8, 2.), .3, .7), .22)))
def glassm(name, tint=(.80, .92, 1.)):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = N(m.node_tree); m.node_tree.nodes.clear(); m.blend_method = "BLEND"; m.shadow_method = "NONE"; m.show_transparent_back = True   # False writes depth and hides bubbles behind the glass
    lw = t.n("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .5; fc = lw.outputs["Facing"]; gl = t.n("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = .05; gl.inputs[0].default_value = (1, 1, 1, 1); tr = t.n("ShaderNodeBsdfTransparent"); em = t.n("ShaderNodeEmission"); em.inputs[0].default_value = (*tint, 1); t.put(em.inputs[1], t.m("MULTIPLY", t.m("POWER", fc, 5.), .55)); mx = t.n("ShaderNodeMixShader"); t.put(mx.inputs[0], t.m("ADD", .055, t.m("MULTIPLY", t.m("POWER", fc, 3.), .6))); t.l.new(tr.outputs[0], mx.inputs[1]); t.l.new(gl.outputs[0], mx.inputs[2]); ad = t.n("ShaderNodeAddShader"); t.l.new(mx.outputs[0], ad.inputs[0]); t.l.new(em.outputs[0], ad.inputs[1]); o_ = t.n("ShaderNodeOutputMaterial"); t.l.new(ad.outputs[0], o_.inputs[0]); return m
glass = glassm("glass")
# ---------- volcano ----------
def vn(x, y, f, seed):                                           # smooth value noise on a lattice
    g = np.random.default_rng(seed).random((256, 256)); x, y = x * f + 100, y * f + 100; i, j = np.floor(x).astype(int), np.floor(y).astype(int); u, v = x - i, y - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v); G = lambda a, b: g[a % 256, b % 256]; return (G(i, j) * (1 - u) + G(i + 1, j) * u) * (1 - v) + (G(i, j + 1) * (1 - u) + G(i + 1, j + 1) * u) * v - .5
RR = np.concatenate([np.linspace(.0, .60, 9), .62 * (13.5 / .62) ** np.linspace(0, 1, 170)])
def height(r, a):
    x, y = r * np.cos(a), r * np.sin(a); z = dyn.prof(r); s = np.abs(np.sin(a)) ** .5; w = np.clip((r - .75) / 1.3, 0, 1) * np.exp(-np.maximum(r - 4, 0) / 6); n = np.log(r + .3)
    ax, ay = np.cos(a) * 5 + n * .35, np.sin(a) * 5 - n * .3; rid = 1 - 2 * np.abs(vn(ax, ay, 1.1, 3)) * 2; rid2 = 1 - 2 * np.abs(vn(ax, ay, 2.6, 8)) * 2; z = z + s * w * (.42 * (rid - .5) + .17 * (rid2 - .5)); z = z + s * (.22 * vn(x, y, 1.3, 5) + .10 * vn(x, y, 3.4, 6) + .045 * vn(x, y, 9., 7)) * np.clip(r / .9, .25, 1); return z + s * .55 * vn(x, y, .35, 9) * np.clip((r - 5) / 4, 0, 1)
def terrain(name, a0, a1, na, starts):
    A = np.linspace(a0, a1, na); r, a = np.meshgrid(RR, A); z = height(r, a); lava = np.zeros_like(z); da = (a1 - a0) / (na - 1)
    for s, wd, ln in starts:                                      # streams follow the gullies downhill
        c = s
        for k in range(9, len(RR)):
            if RR[k] > ln: break
            row = z[:, k]; i = int(np.clip((c - a0) / da, 3, na - 4)); w = max(2, int(.10 / RR[k] / da)); lo, hi = max(0, i - w), min(na, i + w + 1); c = .72 * c + .28 * A[lo + int(np.argmin(row[lo:hi]))]; ww = wd * (1 + .35 * math.sin(k * .5)) * (1 - .55 * RR[k] / ln); lava[:, k] = np.maximum(lava[:, k], np.exp(-(((A - c) * RR[k]) / ww) ** 2) * min(1, (ln - RR[k]) / .8))
    lava[:, :9] = 1.; lava = np.maximum(lava, .75 * np.exp(-((RR - .62) / .10) ** 2)[None]); cr = np.exp(-((r - .75) / .55) ** 2)
    o = mesh(name, np.stack([r * np.cos(a), r * np.sin(a), z], 2).reshape(-1, 3), grid(na, len(RR)), rock, dict(lava=lava.ravel(), cr=cr.ravel())); o["k"] = 1.; return o
front = terrain("front", pi, 2 * pi, 420, [(4.05, .085, 4.2), (4.72, .13, 6.4), (5.42, .10, 5.0), (5.05, .05, 3.0)]); back = terrain("back", 0, pi, 300, [(.5, .1, 5.), (2.5, .1, 4.5)])
XX = np.minimum.accumulate(height(RR, np.zeros_like(RR))[9:]); rx = RR[9:]; ZS = np.concatenate([np.linspace(-9.5, -.02, 240), np.linspace(0, XX[0] - .002, 150)])
for s in (-1, 1):
    vs, hot = [], []; edge_ = np.array([13.5 if z < XX[-1] else np.interp(-z, -XX, rx) for z in ZS]); wz = dyn.W(ZS); wz = np.where(ZS < -6.75, 0, wz) + .025 * vn(ZS, ZS * 0 + s * 9, 3.1, 4) * (ZS > -6.75); wz = np.clip(wz, 0, edge_ - .004); u = np.linspace(0, 1, 90) ** 2.0
    for z, w0, ex in zip(ZS, wz, edge_): x = w0 + (ex - w0) * u; d = x - w0 if z > -6.75 else np.hypot(x, z + 6.75); vs.append(np.stack([s * x, 0 * x, 0 * x + z], 1)); hot.append(np.exp(-d / .09) * .85 + .035 * np.exp(-d / .8))
    o = mesh(f"cut{s}", np.concatenate(vs), grid(len(ZS), 90), cutm, dict(hot=np.concatenate(hot) * np.repeat(ZS > -8, 90))); o["k"] = 1.
    TH = np.linspace(0, 1, 14); vs = [(s * w0 * math.cos(q * pi / 2), .85 * w0 * math.sin(q * pi / 2), z) for z, w0 in zip(ZS, wz) if z > -6.74 for q in TH]; o = mesh(f"chan{s}", vs, grid(len(vs) // 14, 14), cutm, dict(hot=np.full(len(vs), .07))); o["k"] = 1.
MZ = np.linspace(dyn.ZB, 3.4, 260); MU = np.linspace(-1, 1, 21); magv = mesh("magv", [(u * dyn.W(z), .03, z) for z in MZ for u in MU], grid(260, 21), MV, far=False)
np.savez("mag.npz", MZ=MZ, MU=MU, W=dyn.W(MZ))
vl = []; g = random.Random(5)
for i in range(150): a = g.gauss(4.35 if i % 2 else 5.35, .16); r = g.uniform(5.9, 8.8); s = g.uniform(.018, .034); vl.append((r * math.cos(a), r * math.sin(a), float(height(np.array(r), np.array(a))) + .02, s, s, s * 1.3))
vil = _joined("village", vl, emis("vilm", "#FFC986", 7.), None, 0)
# ---------- bottle ----------
BR_ = emp("bottle", B); zz = np.linspace(.0, 6.62, 120); bo = [(float(dyn.rin(z)) + .07, float(z)) for z in zz]; bo = [(0, .0), (.70, -.02), (.90, .02)] + [(min(r, .95 + .09 * min(1, z / .2)), z + .02) for r, z in bo] + [(.40, 6.64), (.475, 6.68), (.485, 6.78), (.45, 6.84), (.45, 6.88), (.47, 6.93), (.455, 6.99), (.40, 7.0), (.36, 6.97)]
gb = turn("gbot", bo, glass, BR_, n=128); SZ = np.linspace(.10, 6.95, 110); SA_ = np.linspace(0, TAU, 97)[:-1]
sodao = mesh("sodao", [(dyn.rin(z) * math.cos(a), dyn.rin(z) * math.sin(a), z) for a in SA_ for z in SZ] , grid(96, 110, True), soda, parent=BR_); np.savez("soda.npz", Z=np.tile(SZ, 96))
dw = []; ic, fi = dyn.I1, dyn.F1; vs, fs = [], []; k = 0
for i in range(900):                                              # condensation
    a = g.uniform(-pi, 0); z = g.uniform(.3, 6.4); r = float(dyn.rin(z)) + .07; s = .010 + .036 * g.random() ** 4; q = ic * np.array([s, s, s * g.uniform(1, 1.7)]) + np.array([r * math.cos(a), r * math.sin(a), z]); vs.append(q); fs += [(x + k, y + k, w + k) for x, y, w in fi]; k += len(ic)
dew = mesh("dew", np.concatenate(vs), fs, glassm("dewm"), parent=BR_)
caps = emp("caps", (0, 0, 6.98), BR_); cv, n_ = [], 210
CP = [(0, .16), (.20, .158), (.36, .145), (.44, .10), (.49, .02), (.53, -.10), (.565, -.17), (.55, -.17), (.50, -.08), (.46, .02), (.40, .08), (0, .10)]
for i in range(n_):
    a = TAU * i / n_
    for r, z in CP: r2 = r * (1 + .045 * math.cos(21 * a) * max(0, min(1, (.03 - z) / .15)) * (r > .4)); cv.append((r2 * math.cos(a), r2 * math.sin(a), z))
cap = mesh("cap", cv, grid(n_, len(CP), True), real("capm", "#C4101F", .22, "paint", metal=0., coat=.8, wear=.4, grime=.2), parent=caps)
kp = lambda o, v, f: kf(o, '["k"]', v, f)
for f in F: l, r = dyn.cap(f / FPS); kf(caps, "location", l, f); kf(caps, "rotation_euler", r, f)
base_ = turn("plinth", [(0, -.05), (2.3, -.05), (2.36, -.09), (2.4, -.16), (2.4, -.34), (2.48, -.38), (2.48, -.52), (2.4, -.58), (0, -.58)], R["dark"], BR_, n=160); turn("ring", [(2.405, -.20), (2.43, -.21), (2.43, -.29), (2.405, -.30)], MAT["red"], BR_, n=160)
# ---------- tubes ----------
DR = emp("tubes", D)
for s, m in ((-1, ML), (1, MR)):
    x = s * 1.2; turn(f"gt{s}", [(0, .04), (.90, .04), (.99, .10), (1.0, .2), (1.0, 5.55), (1.03, 5.60), (1.03, 5.68), (.98, 5.70), (.95, 5.66)], glass, DR, (x, 0, 0), n=128)
    zs = np.linspace(.12, 1, 90); rs = np.linspace(1, 0, 16)[1:]; vs = [(dyn.RT * math.cos(a), dyn.RT * math.sin(a), 0) for a in SA_ for _ in range(105)]; mesh("magL" if s < 0 else "magR", vs, grid(96, 105, True), m, parent=DR).location = (x, 0, 0)
    turn(f"foot{s}", [(0, .03), (1.12, .03), (1.16, 0), (1.16, -.16), (1.22, -.20), (1.22, -.34), (0, -.34)], R["steel"], DR, (x, 0, 0), n=128); turn(f"clamp{s}", [(1.005, 2.0), (1.07, 2.01), (1.07, 2.13), (1.005, 2.14)], R["steel"], DR, (x, 0, 0), n=128)
    for k in range(6): a = TAU * k / 6 + .5; bolt(f"bt{s}{k}", .05, R["dark"], DR, (x + 1.10 * math.cos(a), 1.10 * math.sin(a), .02))
box("tb", (5.4, 3.0, .30), R["dark"], DR, (0, 0, -.50), bev=.05); box("tr", (5.42, .02, .05), MAT["red"], DR, (0, -1.50, -.50), bev=.005)
# ---------- moving clouds ----------
def cloud(name, n, F_, fn, tt, m): I = max(map(max, F_)) + 1; v, e_ = fn(tt); return mesh(name, v, np.concatenate([F_ + i * I for i in range(n)]), m, dict(e=e_), far=True)
cloud("bub", dyn.NBUB, dyn.F2, dyn.bub, 5., bubm); bpy.data.objects["bub"].location = (0, 30, 0);   # far origin: blended objects sort by origin and glass writes depth
cloud("ash", dyn.NASH, dyn.F3, dyn.ash, 0., ashm); cloud("emb", dyn.NE, dyn.F1, dyn.emb, 0., embm); cloud("foam", dyn.NF_, dyn.F2, dyn.foam, 9.5, foamm); cloud("drops", dyn.ND, dyn.F1, dyn.drops, 9.5, dropm)
# ---------- satellite ----------
S = V3((0, 6., 44.)); SA = emp("sat", S); foil = real("foil", "#D8962A", .24, "cast", bump=2.2, wear=.2, grime=.3); box("sb", (1.1, 1.1, 1.35), foil, SA, bev=.05); box("sb2", (1.2, 1.2, .10), R["alu"], SA, (0, 0, -.70), bev=.02); box("sb3", (1.2, 1.2, .08), R["alu"], SA, (0, 0, .70), bev=.02)
for i in range(12): a = TAU * i / 12; q = .40 if i % 2 else .20; turn(f"an{i}", [(0, -1.12), (.075, -1.12), (.085, -1.08), (.085, -.75), (0, -.75)], R["ceramic"], SA, (q * math.cos(a), q * math.sin(a), 0), n=32)
turn("dish", [(0, .80), (.16, .82), (.32, .90), (.42, 1.0), (.44, 1.0), (.33, .87), (.16, .78), (0, .76)], R["ceramic"], SA, (.15, 0, 0), n=64); disc("dm", .03, .32, R["steel"], SA, (.15, 0, .80), n=24); cell = real("cell", "#0C1640", .16, "brushed", metal=.5, wear=0., grime=0., bump=.2, coat=.9)
for s in (-1, 1):
    disc(f"arm{s}", .045, .55, R["steel"], SA, (s * .5, 0, 0), (0, s * pi / 2, 0), n=24)
    for k in range(3): x = s * (1.55 + k * 1.16); box(f"pn{s}{k}", (1.10, .05, 1.25), R["alu"], SA, (x, .03, 0), bev=.01); _joined(f"ce{s}{k}", [(x - .405 + a * .27, -.004, -.47 + b * .235, .25, .02, .215) for a in range(4) for b in range(5)], cell, SA, .003)
em_ = bpy.data.materials.new("earth"); t, q = nd(em_); c_ = t.mix(t.rng(nz(t, .09, 8.), .53, .56), (.006, .03, .10), (.035, .075, .03)); c_ = t.mix(t.rng(nz(t, .16, 9., .55, .9), .52, .72), c_, (.62, .68, .76)); t.put(q.inputs["Base Color"], c_); q.inputs["Roughness"].default_value = .55; t.put(q.inputs["Emission Color"], c_); q.inputs["Emission Strength"].default_value = .32
bl = [(math.sin(i / 90 * pi), -math.cos(i / 90 * pi)) for i in range(91)]; bl[0] = (0, -1); bl[-1] = (0, 1); turn("earth", [(22 * a, 22 * b_) for a, b_ in bl], em_, None, S + V3((6, 24, -19)), n=160)
at = bpy.data.materials.new("atm"); at.use_nodes = True; t = N(at.node_tree); at.node_tree.nodes.clear(); at.blend_method = "BLEND"; at.shadow_method = "NONE"; at.show_transparent_back = False; lw = t.n("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .5; e_ = t.n("ShaderNodeEmission"); e_.inputs[0].default_value = (.08, .38, 1., 1); t.put(e_.inputs[1], t.m("MULTIPLY", t.m("POWER", lw.outputs["Facing"], 5.), .55)); a_ = t.n("ShaderNodeAddShader"); t.l.new(t.n("ShaderNodeBsdfTransparent").outputs[0], a_.inputs[0]); t.l.new(e_.outputs[0], a_.inputs[1]); t.l.new(a_.outputs[0], t.n("ShaderNodeOutputMaterial").inputs[0]); turn("atmo", [(22.5 * a, 22.5 * b_) for a, b_ in bl], at, None, S + V3((6, 24, -19)), n=160)
st = []; gs = random.Random(3)
for i in range(900): a, z = gs.uniform(.15, pi - .15), gs.uniform(-20, 110); s = gs.choice((.10, .13, .17, .26)); st.append((105 * math.cos(a), 105 * math.sin(a), z, s, s, s))
_joined("stars", st, emis("stm", "#DCE8FF", .9), None, 0)
for f in F: x = f / FPS; kf(SA, "rotation_euler", (.35, .28 + .04 * math.sin(x), -.5 + .05 * (x - 27)), f)
# ---------- visibility, light, camera ----------
def hide(names, seq):
    for n in names:
        for o in family(bpy.data.objects[n]):
            if o.type != "MESH": continue
            for t_, h in seq: o.hide_render = h; o.keyframe_insert("hide_render", frame=int(round(t_ * FPS)))
hide(["front", "village"], [(0, False), (2.4, True), (27.6, False)]); hide(["cut-1", "cut1", "chan-1", "chan1", "magv"], [(0, True), (2.4, False), (27.6, True)]); hide(["back"], [(0, False)])
hide(["bottle"], [(0, False), (13.0, True)]); hide(["tubes"], [(0, True), (13.0, False), (23.0, True)]); hide(["ash", "emb"], [(0, False), (3.4, True), (TB, False)]); hide(["foam", "drops"], [(0, True), (TJ, False), (12.6, True)]); hide(["bub"], [(0, True), (2.2, False), (26.2, True)]); hide(["sat", "earth", "atmo"], [(0, True), (25.35, False), (28.75, True)])
darkroom(.40); [bpy.data.objects.remove(bpy.data.objects[n]) for n in ("stripL", "stripR", "kick")]; T_ = emp("tg"); c = camera(50, 5.6, T_); colour_render(); fast(8); ee = bpy.context.scene.eevee; ee.bloom_threshold = .9; ee.bloom_intensity = .05; ee.gtao_distance = .3; c.data.clip_end = 400
def area(n, loc, tg, e, col, sx=.5, sy=4.5, sh=True):
    L = bpy.data.lights.new(n, "AREA"); L.shape = "RECTANGLE"; L.size = sx; L.size_y = sy; L.energy = e; L.color = col; L.use_shadow = sh; q = bpy.data.objects.new(n, L); bpy.context.scene.collection.objects.link(q); q.location = loc; q.rotation_euler = (V3(tg) - V3(loc)).to_track_quat("-Z", "Y").to_euler(); return L
def point(n, loc, e, col=(1., .30, .06), rad=.3, sh=False): L = bpy.data.lights.new(n, "POINT"); L.energy = e; L.color = col; L.shadow_soft_size = rad; L.use_shadow = sh; L.specular_factor = 0 if n != 'glow' else 1; q = bpy.data.objects.new(n, L); bpy.context.scene.collection.objects.link(q); q.location = loc; return L
CO = (.72, .86, 1.); area("moon", (12, 7, 13), (0, 0, 4), 5200, CO, 5, 5); area("moonL", (-13, -7, 9), (0, 0, 3), 1500, (.60, .76, 1.), 5, 5); area("cutL", (-5, -11, 2), (0, 0, -2), 900, (.95, .92, 1.), 3, 7)
gl_ = point("glow", (0, -2.6, 4.7), 0, rad=.8, sh=True); gc = point("gchan", (0, -.9, 0), 0); gd = point("gcham", (0, -2.0, -5.0), 0); tl = point("tl", tuple(D + np.array([-1.2, -2.6, 2.4])), 60); tr_ = point("tr", tuple(D + np.array([1.2, -.4, 5.5])), 0)
for f in F:
    x = f / FPS; ta, on = dyn.eclock(x); fl = 1 + .16 * math.sin(11 * x) * math.sin(4.3 * x); E = (1 if not on else (mj(ta / .15) * (1 + 1.4 * math.exp(-max(0, ta) * 2.2)) if ta > 0 else 0)); kf(gl_, "energy", 480 * E * fl, f); lz = dyn.level(x); kf(bpy.data.objects["gchan"], "location", (0, -.9, min(lz - .3, 2.4)), f); kf(gc, "energy", (16 if 10 < x < 26 else 0) * (1 + 1.2 * (E if on else 0)), f); kf(gd, "energy", 60 if 10 < x < 26 else 0, f); kf(tr_, "energy", 260 * mj((x - TB) / .12) * math.exp(-max(0, x - TB) * 1.6), f)
    for n in ("cut-1", "cut1", "chan-1", "chan1"):
        o = bpy.data.objects[n]; kp(o, 1. + .8 * (E if on and x > 20 else 0), f)
bx = lambda *a: tuple(B + np.array(a)); area("b1", bx(-4.2, -3.6, 4.2), B + np.array([0, 0, 3.4]), 330, (.9, .95, 1.), .7, 6.5); area("b2", bx(4.4, -1.2, 4), B + np.array([0, 0, 3.4]), 260, (1., .62, .58), .5, 6.5); area("b3", bx(1.5, 5, 7), B + np.array([0, 0, 4]), 420, CO, 2, 3); area("b4", bx(0, -4, 10.5), B + np.array([0, 0, 7]), 240, (1, 1, 1), 2, 2)
dx = lambda *a: tuple(D + np.array(a)); area("d1", dx(-5, -4, 4.4), D + np.array([0, 0, 2.6]), 300, CO, .7, 6); area("d2", dx(5, -3, 3), D + np.array([0, 0, 2.6]), 210, (1., .66, .56), .6, 6); area("d3", dx(0, 5, 8), D + np.array([0, 0, 4]), 420, CO, 3, 2)
area("s1", tuple(S + V3((-4.5, -5., 4.))), S, 420, (1., .95, .88)); area("s2", tuple(S + V3((5., -2., -3.))), S, 130, (.5, .72, 1.))
v = lambda b_, *a: V3(tuple(b_)) + V3(a); O = np.zeros(3); q0 = (v(O, .9, -17.5, 3.9), v(O, .1, 0, 5.35), 50)
CK = [(0, *q0), (1.35, v(O, -.2, -16.6, 4.1), v(O, .1, 0, 5.4), 50), (2.62, v(B, -1.6, -13.6, 4.5), v(B, 0, 0, 4.35), 50), (4.6, v(B, -.5, -11.3, 3.7), v(B, 0, 0, 4.1), 50), (6.35, v(B, .5, -10.6, 5.2), v(B, 0, 0, 5.35), 50), (8.2, v(B, .7, -9.0, 4.2), v(B, 0, 0, 4.5), 50), (10.7, v(B, -.7, -17.0, 5.8), v(B, 0, 0, 6.9), 50), (12.15, v(O, .5, -14.2, -3.6), v(O, 0, 0, -3.7), 50), (13.4, v(O, .2, -11.0, -3.0), v(O, 0, 0, -2.6), 50), (15.3, v(O, -.3, -7.6, .1), v(O, 0, 0, .25), 50), (17.2, v(O, -.4, -8.6, 2.0), v(O, 0, 0, 2.0), 50), (18.45, v(D, .6, -15.0, 4.0), v(D, 0, 0, 3.7), 50), (20.6, v(D, .1, -14.6, 4.0), v(D, .05, 0, 3.9), 50), (21.75, v(D, 0, -15.4, 4.2), v(D, .05, 0, 4.4), 50), (22.95, v(O, -.8, -24.5, 1.6), v(O, 0, 0, 2.3), 50), (24.7, v(O, .5, -26.5, 1.8), v(O, 0, 0, 2.8), 50), (26.15, S + V3((2.2, -11.4, .9)), S + V3((0, 0, .9)), 50), (27.75, S + V3((1.0, -11.8, .7)), S + V3((0, 0, .9)), 50), (TOTAL, *q0)]
def lhide(names, seq):                                           # lights only while their station is seen: fewer shadow maps, much faster
    for n in names:
        o = bpy.data.objects[n]
        for t_, h in seq: o.hide_render = h; o.keyframe_insert("hide_render", frame=int(round(t_ * FPS)))
lhide(["b1", "b2", "b3", "b4"], [(0, True), (1.9, False), (12.0, True)]); lhide(["d1", "d2", "d3", "tl", "tr"], [(0, True), (17.5, False), (22.5, True)]); lhide(["s1", "s2"], [(0, True), (25.2, False), (28.8, True)]); lhide(["moon", "moonL"], [(0, False), (2.6, True), (11.2, False), (18.3, True), (21.9, False), (25.7, True), (28.2, False)]); lhide(["cutL", "gchan", "gcham"], [(0, True), (11.2, False), (18.3, True), (21.9, False), (25.7, True)]); lhide(["glow"], [(0, False), (2.6, True), (21.9, False), (25.7, True), (28.2, False)])
for n in ("b3", "b4", "d3", "d2", "moonL", "s2"): bpy.data.lights[n].use_shadow = False
path_cam(c, CK, FPS, TOTAL); run(TOTAL); linear(); sc = bpy.context.scene; sc.render.fps = FPS; sc.frame_start = 0; sc.frame_end = NF - 1
for a in bpy.data.actions:
    for fc_ in a.fcurves:
        if fc_.data_path == "hide_render":
            for k_ in fc_.keyframe_points: k_.interpolation = "CONSTANT"
from bpy_extras.object_utils import world_to_camera_view as w2c
PT = dict(gas=lambda f: V3((.15, -.05, min(dyn.level(f / 30), 3.3) - .9)), cham=lambda f: V3((1.2, 0, -5.0)), tL=lambda f: v(D, -1.2, -1, -.25), tR=lambda f: v(D, 1.2, -1, -.25), bg=lambda f: v(B, .35, -.9, 3.2)); LAB = {k_: [] for k_ in PT}
for f in range(NF):
    sc.frame_set(f)
    for k_, g_ in PT.items(): q = w2c(sc, c, g_(f)); LAB[k_].append((round(q.x * 1080, 1), round((1 - q.y) * 1920, 1)))
json.dump(LAB, open("lab.json", "w")); bpy.ops.wm.save_as_mainfile(filepath=LOOK_DIR + "/film.blend"); print("SAVED", len(bpy.data.objects))
