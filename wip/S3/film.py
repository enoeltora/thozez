import bpy, sys, os, json, math, random; bpy.ops.wm.read_factory_settings(use_empty=True); LOOK_DIR = "/home/claude/chip"; sys.path.insert(0, LOOK_DIR)
for q in ("look.py", "motion.py", "mech.py", "real.py", "tech.py"): exec(open(LOOK_DIR + "/" + q).read())
import dyn; from mathutils import Matrix
init(); random.seed(2); FPS = 30; TOTAL = dyn.T; NF = int(round(TOTAL * FPS)); R = metals(); MAT.update(rubber=R["rubber"], dark=R["dark"], steel=R["steel"]); F = range(-1, NF + 1); mj = dyn.mj
# ---------- teaser engine (kit ex_engine) ----------
KEEP = (-14, 194); AX = (math.pi / 2, 0, 0); src = open(LOOK_DIR + "/engine_src.py").read(); exec(src[src.index("cutm = real("):]); ER = ROOT; ER.location = (0, 0, -8.7); ER.scale = (.62,) * 3
Q, F2, W, SL = (Vector(v) for v in (dyn.Q, dyn.F2, dyn.W, dyn.SL)); ROOT = emp("root2")
def glow(name, ice="#BFDcFF", red="#FF2A0C", base="#6F7C8C", metal=.9, rough=.25):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = N(m.node_tree); A = lambda a: t.n("ShaderNodeAttribute", attribute_name=a).outputs["Fac"]; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Metallic"].default_value = metal; b.inputs["Roughness"].default_value = rough; b.inputs["Base Color"].default_value = (*lin(base), 1); t.put(b.inputs["Emission Color"], t.mix(A("r"), lin(ice), lin(red))); t.put(b.inputs["Emission Strength"], A("e")); return m
def mesh(name, vs, fs, m, smooth=30, shadow=True):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, v)) for v in vs], [], fs)
    for a in ("e", "r"): me.attributes.new(a, "FLOAT", "POINT")
    if not shadow: m.shadow_method = "NONE"
    return _add(name, me, m, ROOT, (0, 0, 0), (0, 0, 0), smooth)
def add(name, col, lo, hi, pw=2.5, inv=False, noise=0., nsc=1.6, col2=None):   # additive light; object property k = strength
    m = bpy.data.materials.new(name); m.use_nodes = True; t = N(m.node_tree); m.node_tree.nodes.clear(); m.blend_method = "BLEND"; m.shadow_method = "NONE"; m.show_transparent_back = False; lw = t.n("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .5; fc = lw.outputs["Facing"]; fc = t.m("SUBTRACT", 1., fc) if inv else fc
    st = t.m("ADD", lo, t.m("MULTIPLY", t.m("POWER", fc, pw), hi)); cl = lin(col)
    if noise:
        x = t.n("ShaderNodeTexNoise", noise_dimensions="4D"); x.inputs["Scale"].default_value = nsc; x.inputs["Detail"].default_value = 5.; x.inputs["Distortion"].default_value = .8; t.l.new(t.n("ShaderNodeTexCoord").outputs["Object"], x.inputs["Vector"]); t.l.new(t.m("MULTIPLY", _time(t), .55), x.inputs["W"]); nz = t.rng(x.outputs[0], .36, .66); st = t.m("MULTIPLY", st, t.mixf(noise, 1., nz)); cl = t.mix(nz, lin(col2), lin(col)) if col2 else cl
    st = t.m("MULTIPLY", st, t.n("ShaderNodeAttribute", attribute_type="OBJECT", attribute_name="k").outputs["Fac"]); e = t.n("ShaderNodeEmission"); t.put(e.inputs[0], cl); t.l.new(st, e.inputs[1]); a = t.n("ShaderNodeAddShader"); t.l.new(t.n("ShaderNodeBsdfTransparent").outputs[0], a.inputs[0]); t.l.new(e.outputs[0], a.inputs[1]); o = t.n("ShaderNodeOutputMaterial"); t.l.new(a.outputs[0], o.inputs[0]); return m
def kp(o, v, f, p="k"): o[p] = float(v); o.keyframe_insert(f'["{p}"]', frame=f)
def light(name, loc, col, size=.3, typ="POINT"): l = bpy.data.lights.new(name, typ); l.color = col; l.use_shadow = False; l.energy = 0; o = bpy.data.objects.new(name, l); bpy.context.scene.collection.objects.link(o); o.location = loc; l.shadow_soft_size = size; return l
ball = [(math.sin(math.pi * i / 40), -math.cos(math.pi * i / 40)) for i in range(41)]
# ---------- the drops ----------
tin = glow("tin", ice="#FFE2C0", red="#FF7A22", base="#E2E0E0", metal=1., rough=.06); mesh("drop", dyn.drop(0)[0], dyn.GF, tin, 80); OD = [turn(f"od{i}", [(r * dyn.R0, z * dyn.R0) for r, z in ball], real("tin2", "#D9D2CC", .08, "polish", wear=0., grime=0.), ROOT, n=64) for i in range(2)]
import bmesh; b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=2, radius=1.); ico = np.array([v.co for v in b.verts]); fi = [tuple(v.index for v in f.verts) for f in b.faces]; b.free(); np.save(LOOK_DIR + "/ico.npy", ico); n_ = len(ico)
mesh("sparks", dyn.sparks(9.5, ico)[0], [tuple(q + i * n_ for q in f) for i in range(dyn.NP) for f in fi], glow("spk", ice="#FFF0DC", red="#FF3A10", base="#201008", metal=0.), 80, False)
CO = [turn(f"pl{i}", ball, m, ROOT, tuple(Q), n=64) for i, m in enumerate((add("p0", "#FFF3E0", .0, 2.6, 1.7, True, .55, 2.6, "#FFB060"), add("p1", "#FFB070", .0, 1.7, 1.6, True, .85, 1.5, "#FF2A08"), add("p2", "#FF3A12", .0, .75, 2.0, True, .95, 1.1, "#7A1040"), add("p3", "#8FB6FF", .0, .40, 3.2)))]; PR = (.30, .62, 1.05, 1.45); PL = light("pl", tuple(Q), (1., .72, .5))
Lb = turn("beam", [(0, 0), (.055, 0), (.055, 1), (0, 1)], add("bm", "#FF1420", .9, 5., 1.2, True), ROOT, (-9, 0, Q.z), (0, math.pi / 2, 0), n=24); Lc = turn("beamc", [(0, 0), (.02, 0), (.02, 1), (0, 1)], add("bmc", "#FFD0C8", 3., 3., 1.2, True), ROOT, (-9, 0, Q.z), (0, math.pi / 2, 0), n=16)
for f in F:
    t = f / FPS; b_ = dyn.blast(t); k = dyn.last(t); u = t - dyn.EV[k][1] if k >= 0 else 9.; sl = k == dyn.SLOW; gr = 1 - math.exp(-u * (1.0 if sl else 5.)); ph = .30 + .85 * gr * (1.25 if sl else 1.)
    for i, (o, r) in enumerate(zip(CO, PR)): kf(o, "scale", (r * ph * (b_ > .004) + 1e-4,) * 3, f); kp(o, b_ ** (1.3 if i == 0 else .8), f)
    PL.energy = 420 * b_; PL.keyframe_insert("energy", frame=f); L, S = dyn.beam(t)
    for o, w in ((Lb, 1.), (Lc, 1.)): kf(o, "scale", (.5 + S * 1.1,) * 2 + (8.75 * L + 1e-4,), f); kp(o, S, f)
    for o, z in zip(OD, dyn.others(t)): kf(o, "location", (0, 0, z), f)
# ---------- machine: collector mirror, drop generator, catcher, chamber ring ----------
CM = emp("coll", tuple(Q), ROOT); CM.rotation_euler = (0, math.pi / 2, 0); rr = [.34 + (2.9 - .34) * i / 46 for i in range(47)]; e_ = lambda r: dyn.ell(r)
prof = [(r, e_(r)) for r in rr] + [(2.98, e_(2.9) - .01), (2.98, e_(2.9) - .13), (2.9, e_(2.9) - .16)] + [(r, e_(r) - .16) for r in rr[::-1]]
mir = real("mir", "#4E5A74", .30, "lathe", wear=.0, grime=.2, bump=.5); o = cutturn("bowl", prof, (mir, R["chrome"], R["dark"]), CM, keep=(0, 360), n=128, small=.0); 
for r in (.36, 1.02, 1.66, 2.29, 2.93): disc(f"br{r}", r + .012, .02, R["dark"] if r < 2.9 else R["red"], CM, (0, 0, e_(r) - .004), hole=r - .012, ch=.003)
for r in (1.0, 1.9): disc(f"rb{r}", r + .1, .5, R["dark"], CM, (0, 0, e_(r) - .62), hole=r - .06, ch=.02)
bolts("cb", 32, 2.93, .032, R["steel"], CM, z=e_(2.93) + .012); turn("snout", [(.30, -3.6), (.36, -3.6), (.36, -2.35), (.44, -2.33), (.44, -2.22), (.32, -2.2), (.30, -2.3)][::-1], R["brass"], CM); disc("sn2", .7, .22, R["black"], CM, (0, 0, -3.5), hole=.3); bolts("snb", 8, .56, .05, R["chrome"], CM, z=-3.28)
G_ = emp("gen", (0, 0, 4.05), ROOT); turn("noz", [(0, 0), (.035, 0), (.06, .03), (.10, .22), (.20, .42), (.24, .46), (.24, .60), (.20, .62), (.20, .9), (0, .9)], R["chrome"], G_); turn("noz2", [(0, .85), (.42, .85), (.46, .89), (.46, 1.05), (.42, 1.09), (.34, 1.10), (.34, 1.9), (.52, 1.92), (.56, 1.96), (.56, 2.2), (0, 2.2)], R["steel"], G_); disc("nz3", .85, .16, R["black"], G_, (0, 0, 2.2)); disc("nz4", .62, 1.4, R["alu"], G_, (0, 0, 2.36)); bolts("nzb", 10, .73, .05, R["chrome"], G_, z=2.2, ); bolts("nzc", 8, .40, .03, R["steel"], G_, z=1.09)
tube("coil", [(.375 * math.cos(TAU * i / 24), .375 * math.sin(TAU * i / 24), 1.16 + .70 * i / 168) for i in range(169)], .030, real("coilm", "#C8501E", .25, "polish"), G_)
for i, a in enumerate((.4, 1.7, 2.9)): tube(f"cab{i}", [(.5 * math.cos(a), .5 * math.sin(a), 2.3), (1.0 * math.cos(a), 1.0 * math.sin(a), 2.5), (1.35 * math.cos(a), 1.35 * math.sin(a), 3.2), (1.3 * math.cos(a), 1.5 * math.sin(a), 4.2)], .055, R["rubber"] if i else R["copper"], G_)
C_ = emp("cat", (0, 0, -2.5), ROOT); cutturn("fun", [(.95, .9), (1.0, .9), (1.02, .86), (.36, .05), (.36, -.9), (.30, -.9), (.30, .08)], (R["steel"], R["chrome"], R["dark"]), C_, keep=(0, 360), small=.07); disc("fu2", .62, .2, R["red"], C_, (0, 0, -.55), hole=.36); bolts("fub", 8, .5, .04, R["chrome"], C_, z=-.35)
CH = emp("cham", (.4, 4.0, Q.z), ROOT, (math.pi / 2, 0, 0)); disc("ch1", 5.0, .5, R["alu"], CH, hole=3.55, ch=.08); disc("ch2", 4.1, .16, R["dark"], CH, (0, 0, .5), hole=3.55, ch=.03); disc("ch3", 3.62, .10, R["red"], CH, (0, 0, .66), hole=3.52, ch=.02); bolts("chb", 36, 4.55, .10, R["steel"], CH, z=.5); bolts("chc", 48, 3.85, .045, R["chrome"], CH, z=.66)
for i in range(12): a = TAU * (i + .5) / 12; box(f"rbx{i}", (.30, 1.0, .34), R["dark"], CH, (4.55 * math.cos(a), 4.55 * math.sin(a), .55), (0, 0, a - math.pi / 2), .03) if i % 3 == 0 else disc(f"prt{i}", .20, .30, R["brass"] if i % 3 == 1 else R["black"], CH, (4.55 * math.cos(a), 4.55 * math.sin(a), .45), ch=.03)
disc("back", 3.5, .1, real("bk", "#15171C", .4, "lathe", bump=1.4, wear=.1), CH, (0, 0, -1.2), hole=.5, ch=.02)
# ---------- light: wave fronts, rays, beam, mirrors ----------
wm = add("wf", "#A9C8FF", .0, 1.5, 7.); WF = [turn(f"wf{i}", ball, wm, ROOT, tuple(Q), n=96) for i in range(7)]
for f in F:
    t = f / FPS
    for i, o in enumerate(WF): r = (t - 12.15) * 2.3 - i * .36; r = r if 12.1 < t < 15.5 else 0; kf(o, "scale", (max(r, 1e-4),) * 3, f); kp(o, max(0, min(1, r / .5)) * max(0, 1 - r / 4.4) ** 1.2, f)
ice = glow("ice", ice="#9CC4FF", base="#05070A", metal=0.); mesh("rays", dyn.rays(16.)[0], dyn.tfaces(len(dyn.RY), dyn.RY.shape[1]), ice, 80, False); nb = len(dyn.BS); mesh("light", dyn.light(18.)[0], [(i * 12 + j, i * 12 + (j + 1) % 12, i * 12 + 12 + (j + 1) % 12, i * 12 + 12 + j) for i in range(nb - 1) for j in range(12)], glow("ice2", ice="#CFE2FF", base="#05070A", metal=0.), 80, False)
IFm = emp("if", tuple(F2), ROOT, (0, math.pi / 2, 0)); turn("ifc", [(.16, 0), (1.15, -.9), (1.2, -.88), (1.2, -.8), (.30, .06), (.16, .06)][::-1], R["steel"], IFm); disc("if1", .62, .12, R["red"], IFm, (0, 0, -.02), hole=.2); bolts("ifb", 10, .5, .04, R["chrome"], IFm, z=.10)
sm = add("spot", "#BBD6FF", .1, 2.2, 1.6, True); SPOT = []
for i in range(1, 5):
    p, a, c = (Vector(dyn.BP[j]) for j in (i, i - 1, i + 1)); n = ((a - p).normalized() + (c - p).normalized()).normalized(); m = emp(f"m{i}", tuple(p), ROOT); m.rotation_mode = "QUATERNION"; m.rotation_quaternion = n.to_track_quat("Z", "Y")
    r = (.78, .70, .74, .84)[i - 1]
    if i == 2: plate("mk", rounded(1.35, 1.35, .06), .10, real("mkm", "#30394C", .10, "brushed", wear=0., grime=.1), m, (0, 0, -.06), (0, 0, 0), .015); plate("mk2", rounded(1.7, 1.7, .12), .22, R["black"], m, (0, 0, -.25), (0, 0, 0), .03); [box(f"mkl{q}", (random.uniform(.2, .9), .022, .006), R["chrome"], m, (random.uniform(-.1, .1), -.5 + q * .062, -.006), bev=0) for q in range(17)]
    else: turn(f"mr{i}", [(0, -.03), (r * .5, -.022), (r - .02, 0), (r, -.02), (r, -.16), (0, -.16)][::-1], mir, m, n=128); disc(f"mq{i}", r + .10, .20, R["dark"], m, (0, 0, -.30), ch=.03); disc(f"mw{i}", r + .035, .05, R["red"], m, (0, 0, -.12), hole=r + .002, ch=.01); bolts(f"mb{i}", 12, r + .06, .025, R["chrome"], m, z=-.10)
    disc(f"mt{i}", .30, .5, R["alu"], m, (0, 0, -.8), ch=.04); q_ = p - n * .75; box(f"ar{i}", (.22, 1.9, .22), R["steel"], ROOT, (q_.x, q_.y + 1.0, q_.z), bev=.03); [box(f"ap{i}{s}", (.5, .12, .5), R["alu"], ROOT, (q_.x, 1.82, q_.z), bev=.03) for s in (0,)]
    s = turn(f"sp{i}", ball, sm, m, (0, 0, .0), n=32); SPOT.append((s, dyn.HITS[i]))
sw = turn("spw", ball, sm, ROOT, tuple(W + Vector((0, 0, .03))), n=32); SPOT.append((sw, dyn.BLEN))
for f in F:
    t = f / FPS
    for o, h in SPOT: v = mj((dyn.front(t) - h + .1) / .5) * (1 - mj((t - 18.5) / .4)) if t > 14 else 0; q = .16 if o is sw else .26; kf(o, "scale", (q * v + 1e-4, q * v + 1e-4, .05 * v + 1e-4), f); kp(o, v * (.9 + .1 * math.sin(t * 9)), f)
for x in (7.9, 12.5): box(f"rail{x}", (.34, .34, 10.5), R["alu"], ROOT, (x, 2.05, 0.8), bev=.04); [bolt(f"rl{x}{i}", .05, R["dark"], ROOT, (x, 1.87, -3.6 + i * .8), (math.pi / 2, 0, 0)) for i in range(12)]
for z in (-1.9, 3.2, 5.6): box(f"cr{z}", (4.5, .24, .24), R["steel"], ROOT, (10.2, 2.1, z), bev=.03)
# ---------- wafer on its moving stage ----------
silicon("sil"); WS = emp("wst", tuple(W), ROOT); disc("waf", 2.2, .05, real("wafm", "#4A5268", .13, "polish", wear=0., grime=0., coat=.6), WS, (0, 0, -.055), ch=.015, n=160); disc("chk", 2.5, .22, R["dark"], WS, (0, 0, -.29), ch=.03, n=128); disc("chk2", 2.42, .03, R["steel"], WS, (0, 0, -.075), hole=2.26, ch=.008, n=128); plate("stg", rounded(6.0, 6.0, .4), .4, R["black"], WS, (0, 0, -.70), (0, 0, 0), .04); bolts("stb", 24, 2.75, .05, R["chrome"], WS, z=-.30)
for x in (-1, 1): box(f"gr{x}", (.4, 12, .3), R["alu"], ROOT, (W.x + x * 2.2, W.y, W.z - 1.0), bev=.03)
dm = bpy.data.materials.new("diem"); dm.use_nodes = True; t = N(dm.node_tree); b = dm.node_tree.nodes["Principled BSDF"]; A = lambda a: t.n("ShaderNodeAttribute", attribute_name=a).outputs["Fac"]; uv = t.n("ShaderNodeUVMap"); uv.uv_map = "uv"; ic, ie = (t.n("ShaderNodeTexImage", image=bpy.data.images[q]) for q in ("sildieC", "sildieE")); [t.l.new(uv.outputs[0], q.inputs[0]) for q in (ic, ie)]
hs = t.n("ShaderNodeHueSaturation"); lw = t.n("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .4; t.l.new(ic.outputs[0], hs.inputs["Color"]); hs.inputs["Saturation"].default_value = 1.0; hs.inputs["Value"].default_value = 4.0; t.l.new(t.m("ADD", .36, t.m("MULTIPLY", lw.outputs["Facing"], .3)), hs.inputs["Hue"]); t.put(b.inputs["Base Color"], t.mix(A("r"), lin("#394052"), hs.outputs[0])); b.inputs["Metallic"].default_value = .55; b.inputs["Roughness"].default_value = .32
s = t.n("ShaderNodeSeparateColor"); t.l.new(ie.outputs[0], s.inputs[0]); t.put(b.inputs["Emission Color"], lin("#9CC4FF")); t.put(b.inputs["Emission Strength"], t.m("MULTIPLY", A("e"), t.m("ADD", .25, t.m("MULTIPLY", s.outputs[0], 1.6))))
vs, fs, UV = [], [], []; g_ = random.Random(3)
for i, j in dyn.DIES:
    o0 = len(vs); u0, v0 = g_.uniform(.03, .35), g_.uniform(.03, .35)
    for q in range(dyn.NR + 1):
        v = q / dyn.NR
        for x in (-1, 1): vs.append((W.x + i * dyn.PX + x * (dyn.PX / 2 - .018), W.y + j * dyn.PY + (v - .5) * (dyn.PY - .036), W.z + .002)); UV.append((u0 + (x + 1) / 2 * .6, v0 + v * .6))
        if q: k = o0 + 2 * (q - 1); fs.append((k, k + 1, k + 3, k + 2))
do = mesh("dies", vs, fs, dm); ul = do.data.uv_layers.new(name="uv"); [setattr(ul.data[l.index], "uv", UV[l.vertex_index]) for l in do.data.loops]; e0, r0 = dyn.dies(14.); do.data.attributes["r"].data.foreach_set("value", r0.astype(np.float32))
for f in F: x, y = dyn.stage(f / FPS); kf(WS, "location", (W.x + x, W.y + y, W.z), f); kf(do, "location", (x, y, 0), f)
# ---------- comparison blocks ----------
sb = real("sb", "#262B38", .16, "brushed", wear=.3, grime=.1, bump=.4, coat=.4)
for k, (cx, X, w) in enumerate(((SL.x - .69, dyn.X1, .20), (SL.x + .69, dyn.X2, .040))):
    box(f"slb{k}", (1.30, 2.5, .22), sb, ROOT, (cx, SL.y, SL.z - .115), bev=.02); box(f"slc{k}", (1.36, 2.56, .16), R["dark"], ROOT, (cx, SL.y, SL.z - .30), bev=.03); L_ = emp(f"ln{k}", (0, dyn.Y0, SL.z), ROOT); _joined(f"lines{k}", [(x, (dyn.Y1 - dyn.Y0) / 2, .02, w, dyn.Y1 - dyn.Y0, .05) for x in X], real(f"lm{k}", "#E0A24A", .2, "polish", wear=0., grime=0.), L_, .004 if k else .012)
    for f in F: kf(L_, "scale", (1, max(1e-3, (dyn.sweep(f / FPS) - dyn.Y0) / (dyn.Y1 - dyn.Y0)), 1), f)
v, e, r = dyn.waves(20.); mesh("waves", v, dyn.tfaces(3, 70) + [tuple(q + 3 * 70 * 4 for q in f) for f in dyn.tfaces(14, 190)], glow("wv", ice="#A8CBFF", base="#05070A", metal=0.), 80, False); WL = light("wl", (SL.x, SL.y - .3, SL.z + 1.6), (.6, .78, 1.), .4); WL.specular_factor = 0
for f in F: t = f / FPS; WL.energy = 14 * mj((t - 18.1) / .6) * (1 - mj((t - 21) / .4)); WL.keyframe_insert("energy", frame=f)
# ---------- engine runs ----------
fk = turn("fk", ball, add("fkm", "#FFC890", .0, 2.6, 1.4, True, .7, 2.2, "#FF3008"), ER, (0, 0, 3.72), n=48); th = 1.9 - 7.
for f in range(int(23 * FPS), NF + 1):
    t = f / FPS; th += (4.0 + 7.5 * mj((t - 24.7) / 1.3)) / FPS; pose(f, th); ph = (th + 40 * math.pi) % (2 * TAU); fi_ = mj(ph / .45) * math.exp(-max(0, ph - .45) * 1.5) if ph < 3.2 else 0.; kf(FL, "energy", 150 * fi_, f); kf(fk, "scale", (.70 * (.5 + .5 * fi_) * (fi_ > .02) + 1e-4, .70 * (.5 + .5 * fi_) * (fi_ > .02) + 1e-4, (.26 + .10 * min(ph, 2)) * (fi_ > .02) + 1e-4), f); kf(fk, "location", (0, 0, 3.66 - .10 * min(ph, 2)), f); kp(fk, fi_, f)
def hide(names, seq):
    for n in names:
        o = bpy.data.objects[n]
        for t_, h in seq: o.hide_render = h; o.keyframe_insert("hide_render", frame=int(t_ * FPS))
hide([o.name for o in family(ER) if o.type == "MESH"], [(0, True), (23.0, False), (27.35, True)]); hide(["rays"], [(0, True), (12.5, False), (24.1, True)]); hide(["light", "waves"], [(0, True), (14.4, False), (21.45, True)])
OPT = [o.name for o in ROOT.children_recursive if o.type == "MESH" and o.name != "sparks" and (o.matrix_world.translation.x > 7 or o.name.startswith(("lines", "dies", "waf", "chk", "stg", "mr", "mq", "mw", "mk", "mt", "sp", "if")))]
# ---------- room and camera ----------
darkroom(.40); T_ = emp("tg"); c = camera(50, 5.0, T_); colour_render(); fast(8); bpy.context.scene.eevee.bloom_threshold = .9; bpy.context.scene.eevee.gtao_distance = .3
for n, loc, tg, e in (("w1", (6.6, -5.5, 3.2), W, 620), ("w3", (12.4, -6., 5.), Vector((9, 0, 2)), 420), ("w2", (13.5, 1.5, 0.), W, 160), ("e1", (-3.6, -4.2, -4.2), Vector((0, 0, -6.6)), 210), ("e2", (3.8, .5, -4.6), Vector((0, 0, -6.6)), 150), ("s1", (7.6, -8.4, -1.4), SL, 60)):
    l = light(n, loc, (.84, .92, 1.), typ="AREA"); l.shape = "RECTANGLE"; l.size = .45; l.size_y = 4.5; l.energy = e * .42; bpy.data.objects[n].rotation_euler = (Vector(tg) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
V3 = Vector; q0 = (V3((1.75, -4.2, 1.75)), Q + V3((0, 0, .18)), 50)
CK = [(0, *q0), (1.7, V3((2.3, -4.9, 1.9)), Q + V3((-.05, 0, .2)), 50), (3.1, V3((4.6, -14.0, 2.6)), V3((-.15, 0, 1.75)), 50), (4.0, V3((4.2, -13.6, 2.5)), V3((-.15, 0, 1.75)), 50), (5.4, V3((1.7, -4.6, 1.65)), Q + V3((0, 0, .32)), 50), (7.6, V3((2.7, -3.9, 1.45)), Q + V3((0, 0, .22)), 50), (8.9, V3((2.3, -5.0, 1.6)), Q + V3((0, 0, .25)), 50), (10.2, V3((1.3, -7.4, 1.9)), Q + V3((0, 0, .4)), 50), (11.8, V3((.6, -7.8, 2.0)), Q + V3((0, 0, .4)), 50),
    (13.1, V3((4.6, -10.6, 2.4)), V3((-.1, 0, 1.5)), 50), (14.3, V3((6.4, -11.0, 2.3)), V3((3.6, 0, 1.5)), 50), (15.5, V3((9.4, -14.2, 1.9)), V3((10.2, 0, 1.6)), 50), (16.7, V3((10.6, -6.2, 2.4)), V3((10.0, 0, -2.75)), 50), (18.0, V3((10.4, -5.0, 1.7)), V3((10., 0, -3.0)), 50), (19.3, V3((10.15, -11.3, -.6)), SL + V3((0, .1, .75)), 50), (20.9, V3((9.95, -10.6, -.1)), SL + V3((0, .1, .62)), 50), (22.0, V3((3.2, -9.6, 2.0)), V3((-.1, 0, 1.55)), 50), (23.0, V3((2.6, -9.0, 1.9)), V3((-.1, 0, 1.5)), 50), (24.2, V3((1.3, -5.7, -5.4)), V3((0, 0, -6.2)), 50), (26.0, V3((-.6, -5.5, -5.4)), V3((0, 0, -6.2)), 50), (TOTAL, *q0)]
path_cam(c, CK, FPS, TOTAL)
for f in F:
    t_ = f / FPS; i = max([j for j in range(len(CK)) if CK[j][0] <= t_] or [0]); i = min(i, len(CK) - 2); u = mj((t_ - CK[i][0]) / (CK[i + 1][0] - CK[i][0])); kf(T_, "location", CK[i][2].lerp(CK[i + 1][2], u), f)
run(TOTAL); linear(); sc = bpy.context.scene; sc.render.fps = FPS; sc.frame_start = 0; sc.frame_end = NF - 1; hide(OPT, [(0, True), (12.6, False), (22.4, True)])
for a in bpy.data.actions:
    for fc in a.fcurves:
        if fc.data_path == "hide_render":
            for k_ in fc.keyframe_points: k_.interpolation = "CONSTANT"
from bpy_extras.object_utils import world_to_camera_view as w2c
PT = dict(drop=Q + V3((.1, 0, .3)), laser=Q + V3((-1.0, 0, 0)), mirror=V3((dyn.ell(2.3), -1.2, Q.z + 1.95)), wafer=W + V3((-1.3, -1.2, 0)), left=SL + V3((-.69, -1.2, 0)), right=SL + V3((.69, -1.2, 0)), m1=V3(dyn.BP[1]), blast=Q, gen=V3((0.2, 0, 5.2)))
LAB = {k_: [] for k_ in PT}
for f in range(NF):
    sc.frame_set(f)
    for k_, p in PT.items(): v = w2c(sc, c, p); LAB[k_].append((round(v.x * 1080, 1), round((1 - v.y) * 1920, 1)))
json.dump(LAB, open("lab.json", "w")); bpy.ops.wm.save_as_mainfile(filepath=LOOK_DIR + "/film.blend"); print("SAVED")
