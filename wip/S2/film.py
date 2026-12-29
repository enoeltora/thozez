import bpy, sys, os, json, math, random; bpy.ops.wm.read_factory_settings(use_empty=True); LOOK_DIR = "/home/claude/hp"; sys.path.insert(0, LOOK_DIR)
for q in ("look.py", "motion.py", "mech.py", "real.py", "tech.py"): exec(open(LOOK_DIR + "/" + q).read())
import dyn; init(); FPS = 30; TOTAL = dyn.T; NF = int(round(TOTAL * FPS)); R = metals(); MAT.update(rubber=R["rubber"], dark=R["dark"], steel=R["steel"]); mj = dyn.mj; F = range(-1, NF + 1)
SC = .32; ROOT = emp("root", (0, 0, 1.0)); ROOT.scale = (SC,) * 3; W = lambda p: Vector((p[0] * SC, p[1] * SC, 1.0 + p[2] * SC))
def glow(name, ice="#BFE6FF", red="#FF1420", base="#6F7C8C", metal=.9, rough=.25, add=False):       # emission from vertex attributes e (strength) and r (0 ice, 1 red)
    m = bpy.data.materials.new(name); m.use_nodes = True; t = N(m.node_tree); A = lambda a: t.n("ShaderNodeAttribute", attribute_name=a).outputs["Fac"]; col = t.mix(A("r"), lin(ice), lin(red))
    if add:
        m.node_tree.nodes.clear(); e = t.n("ShaderNodeEmission"); t.l.new(t.mix(t.n("ShaderNodeAttribute", attribute_name="r").outputs["Fac"], lin(ice), lin(red)), e.inputs[0]) if False else None
    b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Metallic"].default_value = metal; b.inputs["Roughness"].default_value = rough; t.put(b.inputs["Base Color"], t.mix(A("r"), lin(base), lin("#A0060E"))); t.put(b.inputs["Emission Color"], col); t.put(b.inputs["Emission Strength"], A("e")); return m
def mesh(name, vs, fs, m, smooth=30):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, v)) for v in vs], [], fs)
    for a in ("e", "r"): me.attributes.new(a, "FLOAT", "POINT")
    return _add(name, me, m, ROOT, (0, 0, 0), (0, 0, 0), smooth)
# ---------- phone ----------
fr = real("frame", "#8E949F", .22, "brushed", wear=.5, grime=.3); plate("body", rounded(7.5, 15.4, .98), .78, fr, ROOT, (0, 0, -.40), (0, 0, 0), .16)
plate("bez", rounded(7.24, 15.14, .88), .05, real("bezm", "#07070A", .25, "polish", metal=0., wear=0., grime=0., coat=.6), ROOT, (0, 0, -.005), (0, 0, 0), .01)
for y, s in ((2.6, 1.5), (.6, .9), (-.7, .9)): box(f"bt{y}", (.10, s, .26), R["steel"], ROOT, (3.79, y, -.40), bev=.04)
for sx in (-1, 1):
    for sy in (-1, 1): box(f"an{sx}{sy}", (.03, .09, .80), R["dark"], ROOT, (sx * 3.74, sy * 6.0, -.40), bev=.004)
sm_ = bpy.data.materials.new("scr"); sm_.use_nodes = True; Yt = N(sm_.node_tree); b = sm_.node_tree.nodes["Principled BSDF"]; tx = Yt.n("ShaderNodeTexImage", image=bpy.data.images.load(LOOK_DIR + "/scr.png")); tc = Yt.n("ShaderNodeTexCoord"); Yt.l.new(tc.outputs["Generated"], tx.inputs[0])
sx_ = Yt.n("ShaderNodeSeparateXYZ"); Yt.l.new(tc.outputs["Object"], sx_.inputs[0]); VV = {k: Yt.n("ShaderNodeValue", name=k) for k in ("cx", "cy", "on", "tv", "br")}; V = {k: v.outputs[0] for k, v in VV.items()}
dx, dy = Yt.m("SUBTRACT", sx_.outputs[0], V["cx"]), Yt.m("SUBTRACT", sx_.outputs[1], V["cy"]); dd = Yt.m("SQRT", Yt.m("ADD", Yt.m("MULTIPLY", dx, dx), Yt.m("MULTIPLY", dy, dy)))
hal = Yt.m("ADD", Yt.m("MULTIPLY", Yt.rng(dd, .3, 2.0, 1., 0.), .55), Yt.m("MULTIPLY", Yt.rng(Yt.m("SINE", Yt.m("SUBTRACT", Yt.m("MULTIPLY", dd, 6.), V["tv"])), .55, 1.), Yt.rng(dd, .6, 2.9, 1.0, 0.))); hal = Yt.m("MULTIPLY", hal, V["on"])
b.inputs["Base Color"].default_value = (.004, .004, .006, 1); b.inputs["Roughness"].default_value = .18; ms = Yt.n("ShaderNodeVectorMath", operation="SCALE"); Yt.l.new(tx.outputs[0], ms.inputs[0]); Yt.l.new(V["br"], ms.inputs["Scale"]); rs = Yt.n("ShaderNodeVectorMath", operation="SCALE"); rs.inputs[0].default_value = (1., .012, .02); Yt.l.new(hal, rs.inputs["Scale"]); ad = Yt.n("ShaderNodeVectorMath", operation="ADD"); Yt.l.new(ms.outputs[0], ad.inputs[0]); Yt.l.new(rs.outputs[0], ad.inputs[1]); Yt.l.new(ad.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1.
plate("scr", rounded(7.06, 14.96, .80), .03, sm_, ROOT, (0, 0, .02), (0, 0, 0), .003)
# ---------- wires: transparent touch grid, drawn as fine metal so that it can be seen ----------
vs, fs, kd, ix, ss = [], [], [], [], []
def quad(P, k, i, s0=0., z=dyn.ZG): o = len(vs); vs.extend((p[0], p[1], z) for p in P); fs.append((o, o + 1, o + 2, o + 3)); kd.extend([k] * 4); ix.extend([i] * 4); ss.extend([s0 + q for q in ((0, 0, 0, 0))])
def path(P, w, k, i, z=dyn.ZG, s=0.):
    o = len(vs); P = [Vector((*p, 0)) for p in P]; Pn = [P[0]]
    for a, c in zip(P, P[1:]): n = max(1, int((c - a).length / .9)); Pn += [a.lerp(c, (q + 1) / n) for q in range(n)]
    for q, p in enumerate(Pn):
        a = (Pn[q] - Pn[q - 1]).normalized() if q else (Pn[1] - Pn[0]).normalized(); c = (Pn[q + 1] - Pn[q]).normalized() if q < len(Pn) - 1 else a; d = (a + c).normalized(); g = Vector((-d.y, d.x, 0)) * w / 2 / max(.6, d.dot(c)); s += (Pn[q] - Pn[q - 1]).length if q else 0
        for v in (p + g, p - g): vs.append((v.x, v.y, z)); kd.append(k); ix.append(i); ss.append(s)
        if q: j = o + 2 * (q - 1); fs.append((j, j + 1, j + 3, j + 2))
def dia(x, y, h, k, i, s, z): quad([(x + h, y), (x, y + h), (x - h, y), (x, y - h)], k, i, s, z)
def ring_dia(x, y, h, k, i, s, z, w=.022):                                      # hollow diamond, so the display stays visible through it
    A = [(x + h, y), (x, y + h), (x - h, y), (x, y - h)]; B = [(x + (h - w * 1.4), y), (x, y + h - w * 1.4), (x - h + w * 1.4, y), (x, y - h + w * 1.4)]
    for q in range(4): quad([A[q], A[(q + 1) % 4], B[(q + 1) % 4], B[q]], k, i, s, z)
PI, X, Yy = dyn.PI, dyn.X, dyn.Y
for i, x in enumerate(X):
    path([(x, -7.05), (x, 7.0)], .030, 0, i, dyn.ZG, 5.); xc = -.95 + i * .055
    path([(x, -7.05), (x, -7.30 - abs(6.5 - i) * .02), (xc, -8.45 + abs(6.5 - i) * .02), (xc, -8.62)], .022, 0, i, dyn.ZG)
    for j in range(-1, dyn.NY): ring_dia(x, -7.2 + (j + 1) * PI, .165, 0, i, 5 + (j + 1) * PI, dyn.ZG)
for j, y in enumerate(Yy):
    path([(-3.0, y), (3.0, y)], .030, 1, j, dyn.ZG + .022, 5.); sd = -1 if j % 2 else 1; q = j // 2; xe = sd * (3.06 + (15 - q) * .026); xc = .02 + j * .029
    path([(sd * 3.0, y), (xe, y - .06), (xe, -7.15), (xc, -8.45 + .0 * j), (xc, -8.62)] if sd > 0 else [(sd * 3.0, y), (xe, y - .06), (xe, -7.42 - q * .02), (xc, -8.50), (xc, -8.62)], .014, 1, j, dyn.ZG + .012)
    for i in range(dyn.NX + 1): ring_dia((i - 7) * PI, y, .165, 1, j, 5 + i * PI, dyn.ZG + .022)
wr = mesh("wires", vs, fs, glow("wire", base="#8FA3B5")); np.savez(LOOK_DIR + "/wires.npz", k=np.array(kd), i=np.array(ix), s=np.array(ss, float))
flexm = real("flex", "#1A0F0A", .35, "polish", metal=.1, wear=0., grime=.2, coat=.5); fx = plate("flex", [(3.35, -7.0), (3.35, -7.35), (1.45, -8.3), (1.45, -10.0), (1.3, -10.15), (-1.3, -10.15), (-1.45, -10.0), (-1.45, -8.3), (-3.35, -7.35), (-3.35, -7.0)][::-1], .03, flexm, ROOT, (0, 0, .034), (0, 0, 0), .004)
package("chip", 0, -9.05, 1.9, .82, R, ROOT, z=.03, pins=22, h=.16); smd("cs", [(-1.1, -9.75, False, 1.4), (-.75, -9.75, False, 1.4), (.8, -9.75, False, 1.4), (1.15, -9.75, True, 1.4), (-.3, -9.78, False, 1.1), (.25, -9.78, False, 1.1)], R, ROOT, z=.05)
# ---------- glass ----------
G = emp("glass", (0, 0, 0), ROOT); gm = bpy.data.materials.new("gls"); gm.use_nodes = True; t = N(gm.node_tree); gm.node_tree.nodes.clear(); gm.blend_method = "BLEND"; gm.shadow_method = "NONE"; gm.show_transparent_back = False; fa = t.n("ShaderNodeLayerWeight"); fa.inputs[0].default_value = .35; op = t.n("ShaderNodeAttribute", attribute_type="OBJECT", attribute_name="op").outputs["Fac"]; e = t.n("ShaderNodeEmission"); e.inputs[0].default_value = (.35, .75, 1, 1); t.l.new(t.m("MULTIPLY", t.m("POWER", fa.outputs["Facing"], 3.), t.m("MULTIPLY", op, .16)), e.inputs[1]); gl = t.n("ShaderNodeBsdfGlossy"); t.l.new(t.mix(op, (0, 0, 0), (.09, .10, .11)), gl.inputs[0]); gl.inputs[1].default_value = .04; tr = t.n("ShaderNodeBsdfTransparent"); a1 = t.n("ShaderNodeAddShader"); a2 = t.n("ShaderNodeAddShader"); t.l.new(tr.outputs[0], a1.inputs[0]); t.l.new(gl.outputs[0], a1.inputs[1]); t.l.new(a1.outputs[0], a2.inputs[0]); t.l.new(e.outputs[0], a2.inputs[1]); o = t.n("ShaderNodeOutputMaterial"); t.l.new(a2.outputs[0], o.inputs[0])
gp = plate("gp", rounded(7.26, 15.16, .88), .045, gm, G, (0, 0, dyn.ZT - .03), (0, 0, 0), .015)
eg = bpy.data.materials.new("gedge"); eg.use_nodes = True; q = eg.node_tree.nodes["Principled BSDF"]; q.inputs["Base Color"].default_value = (.35, .7, .85, 1); q.inputs["Roughness"].default_value = .1; q.inputs["Emission Color"].default_value = (.3, .75, 1, 1); q.inputs["Emission Strength"].default_value = .25
ol = rounded(7.27, 15.17, .88, 10); ge = tube("ge", [(x, y, 0) for x, y in ol], .022, eg, G, (0, 0, dyn.ZT - .03), cyc=True)
for f in F:
    t_ = f / FPS; a = mj((t_ - 3.6) / 1.5) - mj((t_ - 9.0) / 1.3) if t_ < 15 else 0.; b_ = mj((t_ - 14.2) / .6) if t_ < 21.9 else 0.; kf(G, "location", (-2.0 * a, 9.0 * a, 10.0 * a), f); kf(G, "rotation_euler", (.35 * a, -.25 * a, 0), f)
    gp["op"] = 1. - b_ * .97; gp.keyframe_insert('["op"]', frame=f)
# ---------- field, signal pillars, trail ----------
v, e_, r_ = dyn.arcs(12.); ar = mesh("arcs", v, dyn.tfaces(len(dyn.AN), dyn.K), glow("arc", metal=0., rough=.5, base="#0A1016"), 80); v, e_, r_ = dyn.pillars(18.); pl = mesh("pil", v, [tuple(8 * i + q for q in f_) for i in range(len(dyn.GN)) for f_ in dyn.BF], glow("pilm", ice="#8FC8FF", base="#A9B4C4", metal=.85, rough=.24), 10)
for m_ in ("arc", "pilm"): bpy.data.materials[m_].shadow_method = "NONE" if m_ == "arc" else "OPAQUE"
ut = np.linspace(-1.05, 1.9, 90); tp = np.array([dyn.drag(u) for u in ut]); td = np.gradient(tp, axis=0); td /= np.linalg.norm(td, axis=1)[:, None]; nn = np.stack([-td[:, 1], td[:, 0]], 1) * .10; tv = [(*(tp[i] + s * nn[i]), .042) for i in range(90) for s in (-1, 1)]
mesh("trail", tv, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(89)], glow("trm", ice="#FF1420", base="#000000", metal=0.)); np.save(LOOK_DIR + "/trail.npy", np.stack([np.repeat(ut, 2), np.repeat(tp[:, 0], 2), np.repeat(tp[:, 1], 2), np.repeat(nn[:, 0], 2) * np.tile([-1, 1], 90), np.repeat(nn[:, 1], 2) * np.tile([-1, 1], 90)]))
def hide(names, seq):
    for n in names:
        o = bpy.data.objects[n]
        for t_, h in seq: o.hide_render = h; o.keyframe_insert("hide_render", frame=int(t_ * FPS))
hide(["arcs"], [(0, True), (7.0, False), (15.0, True)]); hide(["pil"], [(0, True), (14.4, False), (21.7, True)]); hide(["trail"], [(0, False), (4, True), (22, False)]); hide(["wires"], [(0, True), (3.9, False), (22, True)]); hide([o.name for o in ROOT.children if o.name.startswith(("flex", "chip", "cs"))], [(0, True), (7.6, False), (22, True)])
# ---------- finger ----------
with bpy.data.libraries.load(LOOK_DIR + "/finger.blend") as (a_, b_l): b_l.objects = [n for n in a_.objects if n.startswith(("FINGER", "nl"))]
fg = [o for o in b_l.objects if o.name.startswith("FINGER")][0]
for o in b_l.objects: bpy.context.scene.collection.objects.link(o)
mf = fg.data.materials[0]; tt = N(mf.node_tree); q = mf.node_tree.nodes["Principled BSDF"]; q.inputs["Coat Weight"].default_value = .06; q.inputs["Coat Roughness"].default_value = .35; q.inputs["Specular IOR Level"].default_value = .38
ob = tt.n("ShaderNodeTexCoord").outputs["Object"]
def nz_(s, det=4.): x = tt.n("ShaderNodeTexNoise"); x.inputs["Scale"].default_value = s; x.inputs["Detail"].default_value = det; tt.l.new(ob, x.inputs["Vector"]); return x.outputs[0]
vo = tt.n("ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE"); vo.inputs["Scale"].default_value = 15.; tt.l.new(ob, vo.inputs["Vector"]); cel = tt.rng(vo.outputs[0], 0., .10); big = nz_(1.1); sz = tt.n("ShaderNodeSeparateXYZ"); tt.l.new(ob, sz.inputs[0]); tipr = tt.rng(sz.outputs[2], 3.6, .4)
old = q.inputs["Base Color"].links[0].from_socket; hs = tt.n("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = .80; hs.inputs["Value"].default_value = .92; tt.l.new(old, hs.inputs["Color"]); c1 = tt.mix(tt.m("MULTIPLY", tt.rng(big, .42, .68), .35), hs.outputs[0], lin("#A9553F")); c1 = tt.mix(tt.m("MULTIPLY", tipr, .28), c1, lin("#D8806B")); c1 = tt.mix(tt.m("MULTIPLY", tt.m("SUBTRACT", 1., cel), .10), c1, lin("#6E3423")); tt.put(q.inputs["Base Color"], c1); tt.put(q.inputs["Roughness"], tt.m("ADD", .44, tt.m("MULTIPLY", nz_(14.), .16)))
bp0 = q.inputs["Normal"].links[0].from_socket; bp = tt.n("ShaderNodeBump"); bp.inputs["Strength"].default_value = .17; bp.inputs["Distance"].default_value = .02; tt.l.new(tt.m("ADD", cel, tt.m("MULTIPLY", nz_(30.), .5)), bp.inputs["Height"]); tt.l.new(bp0, bp.inputs["Normal"]); tt.l.new(bp.outputs[0], q.inputs["Normal"]); q.inputs["Emission Color"].default_value = (.35, .06, .03, 1); q.inputs["Emission Strength"].default_value = .05
TI = emp("tip", (0, 0, 0), ROOT); fg.parent = TI; fg.location = (0, 0, 0); d = Vector((.80, .28, .62)).normalized(); yy = (Vector((0, 0, 1)) - d * d.z).normalized(); xx = yy.cross(d); from mathutils import Matrix
M3 = Matrix((xx, yy, d)).transposed(); fg.rotation_mode = "QUATERNION"; fg.rotation_quaternion = M3.to_quaternion(); fs_ = .54; fg.scale = (fs_,) * 3; co = np.array([v.co for v in fg.data.vertices]) * fs_ @ np.array(M3).T; k = co[:, 2].argmin(); lo = co[co[:, 2] < co[k, 2] + .05].mean(0); fg.location = (-lo[0], -lo[1], -co[k, 2] - .05); print("TIP", lo, co[k])
for f in F: x, y, h = dyn.finger(f / FPS); kf(TI, "location", (x, y, dyn.ZT + h), f)
for f in F:
    t_ = f / FPS; x, y, h = dyn.finger(t_); on = math.exp(-max(0, h) / .2) if t_ < 8 or t_ > 21.8 else 0.; br = 1. - .97 * (mj((t_ - 3.9) / 1.2) if t_ < 21.8 else 0.)
    for k_, v_ in (("cx", x), ("cy", y), ("on", on), ("tv", t_ * 8), ("br", br * .85)): s = VV[k_].outputs[0]; s.default_value = v_; s.keyframe_insert("default_value", frame=f)
# ---------- teaser: molten drop, first pulse makes a pancake, second a bright star ----------
Q = Vector((-3.5, 1.0, 1.15)); H1, H2 = 22.55, 23.15; D = emp("dz", Q); tin = bpy.data.materials.new("tin"); tin.use_nodes = True; q = tin.node_tree.nodes["Principled BSDF"]; q.inputs["Base Color"].default_value = (.75, .72, .70, 1); q.inputs["Metallic"].default_value = 1; q.inputs["Roughness"].default_value = .10; q.inputs["Emission Color"].default_value = (1, .22, .03, 1); q.inputs["Emission Strength"].default_value = .22
prof = [(math.sin(math.pi * i / 40), -math.cos(math.pi * i / 40)) for i in range(41)]
for i in range(-1, 1):
    o = turn(f"dp{i}", prof, tin, D, n=64); 
    for f in range(int(21.0 * FPS), NF + 1):
        t_ = f / FPS; z = -(t_ - H1) * 2.3 + i * 4.8; s = .20
        if i == 0:
            z = -1.5 * (t_ - H1) if t_ < H1 else -.10 * dyn.mj((t_ - H1) / .5); p_ = mj((t_ - H1) / .45); g_ = 1 - mj((t_ - H2) / .12); sc_ = (s * (1 - .82 * p_) * g_ + 1e-4, s * (1 + 1.7 * p_) * g_ + 1e-4, s * (1 + 1.7 * p_) * g_ + 1e-4)
        else: sc_ = (s,) * 3
        kf(o, "location", (0, 0, z), f); kf(o, "scale", sc_, f)
    if i == 0: o.rotation_euler = (0, 0, -.75)
def emis(name, col, st): m = bpy.data.materials.new(name); m.use_nodes = True; t = N(m.node_tree); m.node_tree.nodes.clear(); e = t.n("ShaderNodeEmission"); e.inputs[0].default_value = (*lin(col), 1); e.inputs[1].default_value = st; o = t.n("ShaderNodeOutputMaterial"); t.l.new(e.outputs[0], o.inputs[0]); m.shadow_method = "NONE"; return m
bm = turn("beam", [(0, 0), (.034, 0), (.034, 6), (0, 6)], emis("beamm", "#FF1420", 9.), D, (-.03, 0, 0), (0, -math.pi / 2, 0), n=16)
for f in range(int(21 * FPS), NF + 1): t_ = f / FPS; w = max(math.exp(-((t_ - H1) / .07) ** 2) * .8, math.exp(-((t_ - H2) / .10) ** 2) * 2.4); kf(bm, "scale", (w + 1e-4, w + 1e-4, 1 if w > .15 else 1e-4), f)
core = turn("core", prof, emis("corem", "#FFE9D8", 7.), D, n=48); hl = bpy.data.materials.new("halo"); hl.use_nodes = True; t = N(hl.node_tree); hl.node_tree.nodes.clear(); hl.blend_method = "BLEND"; hl.shadow_method = "NONE"; ln = t.n("ShaderNodeVectorMath", operation="LENGTH"); t.l.new(t.n("ShaderNodeTexCoord").outputs["Object"], ln.inputs[0]); e = t.n("ShaderNodeEmission"); e.inputs[0].default_value = (1, .10, .035, 1); t.l.new(t.m("MULTIPLY", t.m("POWER", t.rng(ln.outputs["Value"], 0., 1., 1., 0.), 2.4), t.m("MULTIPLY", t.n("ShaderNodeAttribute", attribute_type="OBJECT", attribute_name="k").outputs["Fac"], 1.15)), e.inputs[1]); a1 = t.n("ShaderNodeAddShader"); t.l.new(t.n("ShaderNodeBsdfTransparent").outputs[0], a1.inputs[0]); t.l.new(e.outputs[0], a1.inputs[1]); o = t.n("ShaderNodeOutputMaterial"); t.l.new(a1.outputs[0], o.inputs[0])
me = bpy.data.meshes.new("hq"); me.from_pydata([(-1, 0, -1), (1, 0, -1), (1, 0, 1), (-1, 0, 1)], [], [(0, 1, 2, 3)]); ho = _add("halo", me, hl, D, (0, -.05, 0), (0, 0, 0)); ld = bpy.data.lights.new("fl", "POINT"); ld.color = (1, .45, .25); ld.shadow_soft_size = .3; lo_ = bpy.data.objects.new("fl", ld); bpy.context.scene.collection.objects.link(lo_); lo_.parent = D; lo_.location = (0, -.3, 0); g = random.Random(4); SH = []; import bmesh; ICO = []
for mm in (bpy.data.materials["corem"], tin): bq = bmesh.new(); bmesh.ops.create_icosphere(bq, subdivisions=2, radius=1.); mi = bpy.data.meshes.new("ico"); bq.to_mesh(mi); bq.free(); mi.materials.append(mm); ICO.append(mi)
for i in range(90):
    a, b_, r_ = g.uniform(0, TAU), math.acos(g.uniform(-1, 1)), g.uniform(.5, 1.7); SH.append((_add(f"sh{i}", ICO[i % 3 == 0], None, D, (0, 0, 0), (0, 0, 0)), Vector((math.sin(b_) * math.cos(a) * .8, math.sin(b_) * math.sin(a), math.cos(b_))) * r_, g.uniform(.008, .028)))
for f in range(int(21 * FPS), NF + 1):
    t_ = f / FPS; u = t_ - H2; b_ = mj(u / .16) * math.exp(-max(0, u - .1) * .7); kf(core, "scale", (.20 * b_ + 1e-4,) * 3, f); ho["k"] = b_ + .25 * math.exp(-((t_ - H1) / .1) ** 2); ho.keyframe_insert('["k"]', frame=f); kf(ho, "scale", (.6 + 1.6 * b_,) * 3, f); ld.energy = 260 * b_; ld.keyframe_insert("energy", frame=f)
    for o, v_, s in SH: k_ = 1 - math.exp(-max(0, u) * 1.7); kf(o, "location", v_ * k_, f); kf(o, "scale", (s * (u > 0) * max(0, 1 - u / 2.6) + 1e-5,) * 3, f)
hide([o.name for o in family(D) if o.type == "MESH"], [(0, True), (21.0, False)])
# ---------- room and camera ----------
darkroom(.40); T = emp("tg"); c = camera(50, 5.0, T); colour_render(); fast(14); bpy.context.scene.eevee.bloom_threshold = .9
K0 = ((-3.4, -15.2, 11.6), (.10, .55, 0), 50); k = lambda t_, a, b_, l: (t_, W(a), W(b_), l); q0 = k(0, *K0); P = dyn.P1; TQ = Q + Vector((0, 0, .15))
CK = [q0, k(1.7, (-2.6, -13.6, 10.0), (.35, .8, 0), 50), k(3.5, (-1.6, -11.4, 8.6), (.5, .7, .3), 50), k(5.4, (-2.6, -10.2, 5.6), (0, .2, .6), 50), k(7.2, (-1.4, -4.9, 2.05), (.1, -.35, .16), 50), k(9.4, (-1.3, -5.6, 2.9), (.15, -.5, .22), 50), k(11.4, (-1.9, -7.4, 2.7), (.45, -.5, .75), 50), k(14.0, (-2.6, -6.6, 1.9), (.40, -.55, .62), 50), k(15.7, (-2.6, -9.6, 5.4), (.1, -.5, .3), 50), k(17.3, (-1.2, -18.4, 11.2), (.0, -4.1, .2), 50), k(18.4, (-1.4, -18.6, 12.0), (.0, -3.2, .2), 50), k(20.6, (-3.6, -15.6, 12.2), (.1, .3, .2), 50), (22.0, TQ + Vector((-.6, -5.4, .5)), TQ, 50), (24.2, TQ + Vector((.1, -4.9, .3)), TQ, 50), (TOTAL, *q0[1:])]
path_cam(c, CK, FPS, TOTAL)
for f in F:
    t_ = f / FPS; i = max([j for j in range(len(CK)) if CK[j][0] <= t_] or [0]); i = min(i, len(CK) - 2); u = mj((t_ - CK[i][0]) / (CK[i + 1][0] - CK[i][0])); kf(T, "location", CK[i][2].lerp(CK[i + 1][2], u), f)
linear(); sc = bpy.context.scene; sc.render.fps = FPS; sc.frame_start = 0; sc.frame_end = NF - 1
for a in bpy.data.actions:
    for fc in a.fcurves:
        if fc.data_path == "hide_render":
            for k_ in fc.keyframe_points: k_.interpolation = "CONSTANT"
from bpy_extras.object_utils import world_to_camera_view as w2c
LAB = {k_: [] for k_ in ("row", "col", "arc", "chip", "low")}
for f in range(NF):
    sc.frame_set(f); x, y, h = dyn.finger(f / FPS)
    for k_, p in (("row", (X[4], Yy[14], .1)), ("col", (X[9], Yy[12], .1)), ("arc", (X[5], Yy[13], .42)), ("chip", (-.6, -9.05, .2)), ("low", (x - .15, y - .3, .15))): v = w2c(sc, c, W(p)); LAB[k_].append((round(v.x * 1080, 1), round((1 - v.y) * 1920, 1)))
json.dump(LAB, open("lab.json", "w")); bpy.ops.wm.save_as_mainfile(filepath=LOOK_DIR + "/film.blend"); print("SAVED")
