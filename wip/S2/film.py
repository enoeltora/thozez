import bpy, sys, os, json, math, random; bpy.ops.wm.read_factory_settings(use_empty=True); LOOK_DIR = "/home/claude/mot"; sys.path.insert(0, LOOK_DIR)
for q in ("look.py", "motion.py", "mech.py", "real.py", "tech.py"): exec(open(LOOK_DIR + "/" + q).read())
import dyn, bmesh; init(); random.seed(2); FPS = 30; TOTAL = dyn.T; NF = int(round(TOTAL * FPS)); R = metals(); MAT.update(rubber=R["rubber"], dark=R["dark"], steel=R["steel"]); F = range(-1, NF + 1); mj = dyn.mj; pi = math.pi
KEEP = (0, 180); AX = (pi / 2, 0, 0); src = open("engine_src.py").read(); src = src[src.index("cutm = real("):]; src = src.replace("(.13, 4.55), (.62, 4.55), (.62, 4.42), (1.30, 4.42)", "(.13, 4.42), (1.30, 4.42)"); exec(src)
# ---------- helpers from ex40 ----------
x40 = open("ex40_film.py").read(); a_ = x40.index("def mesh("); exec(x40[a_:x40.index("ball = [")]); ball = [(math.sin(pi * i / 40), -math.cos(pi * i / 40)) for i in range(41)]; TOP = ROOT
def ramp(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = N(m.node_tree); b = m.node_tree.nodes["Principled BSDF"]; A = lambda a: t.n("ShaderNodeAttribute", attribute_name=a).outputs["Fac"]; cr = t.n("ShaderNodeValToRGB"); e = cr.color_ramp.elements
    for p_, h in ((0, "#8FC4FF"), (.40, "#FFC23A"), (.55, "#FFD9A0"), (.72, "#FF7A1E"), (1., "#D01408")): q = e.new(p_) if p_ not in (0, 1.) else e[0 if p_ == 0 else len(e) - 1]; q.color = (*lin(h), 1)
    t.l.new(A("r"), cr.inputs[0]); b.inputs["Base Color"].default_value = (*lin("#3A4048"), 1); b.inputs["Roughness"].default_value = .4; t.l.new(cr.outputs[0], b.inputs["Emission Color"]); t.put(b.inputs["Emission Strength"], A("e")); return m
# ---------- ports through the head, valves, cams ----------
def sweep(name, P, r0, r1, m, cut, parent, half=True, n=14):          # half pipe: only the back half (y >= 0), red cut faces
    d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; k = len(P); a = np.linspace(0, pi, n); prof = [(r1[0] if hasattr(r1, "__len__") else r1, q, 1) for q in a] + [(0, q, 0) for q in a[::-1]]; vs = []
    for i in range(k):
        ro = r1[i] if hasattr(r1, "__len__") else r1; ri = r0[i] if hasattr(r0, "__len__") else r0
        for _, q, o in prof: r = ro if o else ri; c, s = r * math.cos(q), r * math.sin(q); vs.append((P[i, 0] - d[i, 1] * c, s, P[i, 1] + d[i, 0] * c))
    z = 2 * n; fs = []; mi = []
    for i in range(k - 1):
        for j in range(z): fs.append((i * z + j, i * z + (j + 1) % z, (i + 1) * z + (j + 1) % z, (i + 1) * z + j)); mi.append(1 if j in (n - 1, z - 1) else 0)
    fs += [tuple(range(z)), tuple((k - 1) * z + j for j in reversed(range(z)))]; mi += [1, 1]; me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); o = _add(name, me, m, parent, (0, 0, 0), (0, 0, 0), 50); me.materials.clear(); me.materials.append(m); me.materials.append(cut)
    for p_, x in zip(me.polygons, mi): p_.material_index = x; p_.use_smooth = x == 0
    b = bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free(); return o
hd = bpy.data.objects["hd"]; portm = real("portm", "#5C606A", .42, "cast", bump=.6, wear=.1); hd.data.materials.append(portm); PO = dyn.smooth(dyn.PORT)[0]
for s in (-1, 1):
    P_ = [(.36 * s, 0, 3.62)] + [(s * x, 0, z) for x, z in PO]; c = tube(f"cutp{s}", P_, .172, portm, None, res=8); md = hd.modifiers.new(f"b{s}", "BOOLEAN"); md.object = c; md.operation = "DIFFERENCE"; md.solver = "EXACT"; bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get(); nm = bpy.data.meshes.new_from_object(hd.evaluated_get(dg)); hd.modifiers.clear(); hd.data = nm; bpy.data.objects.remove(c)
print("head faces", len(hd.data.polygons), [m.name for m in hd.data.materials])
ti = 15 * pi / 180; LF = .20; RB = .17; VV = {}
vm = {"in": real("vin", "#8FB4DC", .16, "polish", wear=.2, grime=.2), "ex": real("vex", "#D08A4A", .18, "polish", wear=.2, grime=.2)}
for s, k in ((-1, "in"), (1, "ex")):
    ax = Vector((s * math.sin(ti), 0, math.cos(ti))); H_ = emp("vh" + k, (s * .405, 0, 3.915), head); H_.rotation_euler = (0, s * ti, 0); v = emp("v" + k, (0, 0, 0), H_)
    turn("val" + k, [(0, -.03), (.21, -.03), (.232, -.018), (.232, .002), (.195, .035), (.12, .075), (.06, .14), (.036, .24), (.036, 1.0), (0, 1.0)], vm[k], v, n=64); disc("ret" + k, .165, .05, R["steel"], v, (0, 0, .93), ch=.012); turn("tap" + k, [(0, .98), (.10, .98), (.10, 1.05), (.07, 1.075), (0, 1.08)], R["chrome"], v, n=48)
    disc("seat" + k, .27, .05, R["brass"], H_, (0, 0, -.012), hole=.236, ch=.01, n=64); disc("sb" + k, .19, .04, R["dark"], H_, (0, 0, .50), ch=.01); sp = emp("spr" + k, (0, 0, .54), H_); spring("sc" + k, .125, .021, .39, 5, R["chrome"], sp); turn("gd" + k, [(.036, .30), (.065, .30), (.065, .62), (.036, .62)], R["brass"], H_, n=32)
    cam_ = emp("cam" + k, (0, 0, 1.08 + RB), H_); cam_.rotation_euler = (0, -s * ti, 0); cr_ = emp("camr" + k, (0, 0, 0), cam_); de = math.atan2(-ax.z, -ax.x); prof = []
    for i in range(120): al = TAU * i / 120; r = RB + LF * dyn.lift(2 * (al - de) / pi, k); prof.append((r * math.cos(al), r * math.sin(al)))
    plate("lobe" + k, prof, .20, R["red"] if k == "ex" else R["chrome"], cr_, (0, 0, 0), AX, .012); disc("cs" + k, .095, 1.3, R["ground"], cr_, (0, .75, 0), AX, ch=.015, n=48); disc("cn" + k, .06, .26, R["dark"], cr_, (0, .0, 0), AX, ch=.01, n=32); gear("cg" + k, 24, .036, .10, R["steel"], cr_, (0, .78, 0), AX, hole=.1); VV[k] = (v, sp, cr_)
box("brg", (2.0, .16, .30), R["alu"], head, (0, .34, 5.22), bev=.03); box("brg2", (2.2, .5, .12), R["alu"], head, (0, .62, 4.50), bev=.02)
for x in (-.92, -.32, .32, .92): bolt(f"bb{x}", .045, R["chrome"], head, (x, .25, 5.22), AX)
# ---------- intake and exhaust ----------
i0 = int(np.searchsorted(dyn.SI, 1.18)); e0 = int(np.searchsorted(dyn.SE, 1.18)); LE = dyn.LE; hp = R["heat"]; exm = real("exm", "#B9A58C", .15, "polish", wear=.15, grime=.5)
nI = len(dyn.IN); i1 = int(np.searchsorted(dyn.SI, 2.0)); sweep("inA", dyn.IN[i0:i1 + 1], .172, .235, R["alu"], cutm, ROOT); sweep("inB", dyn.IN[i1:], .172, np.linspace(.27, .27, nI - i1), R["black"], cutm, ROOT); i2 = nI - 8; sweep("inC", dyn.IN[i2:], np.linspace(.18, .33, 8), np.linspace(.29, .40, 8), R["alu"], cutm, ROOT)
sweep("inD", dyn.IN[i1 - 2:i1 + 2], .24, .32, R["steel"], R["steel"], ROOT)
m0 = int(np.searchsorted(dyn.SE, LE - 3.25)); sweep("exA", dyn.EX[e0:m0 + 1], .172, .225, exm, cutm, ROOT); sweep("exF", dyn.EX[e0:e0 + 3], .20, .36, R["steel"], R["steel"], ROOT)
nM = len(dyn.EX) - m0; u = np.linspace(0, 1, nM); ro = np.array([.225 + .30 * mj(min(1, x / .10)) - .24 * mj((x - .93) / .07) for x in u]); sweep("muf", dyn.EX[m0:], ro - .05, ro, R["black"], cutm, ROOT, n=20)
for q in (.34, .66): j = m0 + int(q * nM); sweep(f"baf{q}", dyn.EX[j:j + 2], .24, .48, R["steel"], R["steel"], ROOT, n=20)
j = len(dyn.EX) - 6; sweep("tail", dyn.EX[j:], .215, .27, R["chrome"], R["chrome"], ROOT)
# ---------- chain, sprockets, rear wheel ----------
gear("sp1g", 22, 2 * dyn.R1 / 22, .07, R["steel"], crank, (0, dyn.YC + .035, 0), AX, hole=.2); WH = emp("wheel", (dyn.B[0], 1.75, dyn.B[1]), ROOT); gear("sp2g", 44, 2 * dyn.R2 / 44, .07, R["red"], WH, (0, dyn.YC - 1.75 + .035, 0), AX, hole=1.05)
ch_ = mesh("chain", dyn.chain(0), dyn.cfaces(), R["ground"], 30)
RW = 2.75; ty = [(RW * .80, -.40), (RW * .86, -.46), (RW * .93, -.44), (RW * .985, -.30), (RW, -.12), (RW, .12), (RW * .985, .30), (RW * .93, .44), (RW * .86, .46), (RW * .80, .40)]; cutturn("tyre", ty, (R["rubber"],) * 3, WH, rot=AX, keep=(0, 360), n=128, small=0)
gm = R["rubber"]; tr = []
for i in range(44):
    a = TAU * i / 44
    for s in (-1, 1): o = box(f"tr{i}{s}", (.16, .34, .05), gm, WH, (RW * .992 * math.cos(a + s * .035), s * .20, RW * .992 * math.sin(a + s * .035)), bev=0); o.rotation_euler = (0, -a + pi / 2, s * .35)
cutturn("rim", [(RW * .70, -.36), (RW * .80, -.42), (RW * .82, -.42), (RW * .82, -.37), (RW * .76, -.28), (RW * .74, 0), (RW * .76, .28), (RW * .82, .37), (RW * .82, .42), (RW * .80, .42), (RW * .70, .36), (RW * .69, 0)], (R["black"], R["chrome"], R["black"]), WH, rot=AX, keep=(0, 360), n=128, small=.07)
for i in range(5):
    a = TAU * i / 5
    for s in (-.16, .16): plate(f"spk{i}{s}", [(.30, -.09 + s), (RW * .72, -.055 + s * 2.2), (RW * .72, .055 + s * 2.2), (.30, .09 + s)], .22, R["black"], WH, (0, .10, 0), (pi / 2, a, 0), .025)
disc("hub", .46, .8, R["dark"], WH, (0, .30, 0), AX, hole=.12, ch=.04); disc("axl", .13, 1.5, R["chrome"], WH, (0, .5, 0), AX, ch=.03); disc("bdk", 1.02, .045, R["ground"], WH, (0, -.62, 0), AX, hole=.66, ch=.008)
bolts("hbz", 6, .34, .05, R["chrome"], None); [setattr(bpy.data.objects[f"hbz{i}"], "parent", WH) for i in range(6)]; [(setattr(bpy.data.objects[f"hbz{i}"], "location", (.34 * math.cos(TAU * i / 6), -.52, .34 * math.sin(TAU * i / 6))), setattr(bpy.data.objects[f"hbz{i}"], "rotation_euler", AX)) for i in range(6)]
# ---------- gas, flame, spark, sound ----------
b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=1, radius=1.); ico = np.array([v.co for v in b.verts]); fi = [tuple(v.index for v in f.verts) for f in b.faces]; b.free(); np.save("ico.npy", ico); n_ = len(ico); mesh("gas", dyn.gas(15., ico)[0], [tuple(q + i * n_ for q in f) for i in range(dyn.G * dyn.N) for f in fi], ramp("gasm"), 80, False)
fk = turn("fk", ball, add("fkm", "#FFC890", .0, 2.5, 1.4, True, .75, 2.4, "#FF3008"), ROOT, (0, 0, 3.7), n=48); fc = turn("fcore", ball, add("fcm", "#FFE6C4", .0, 3.0, 1.8, True), ROOT, (0, 0, 3.86), n=32); FL2 = light("fl2", (0, -1.0, 3.3), (1., .42, .14), .5); FL2.specular_factor = 0; FL.specular_factor = .12; PF = dyn.puffs(); wm = add("wf", "#FFB49A", .0, 1.5, 6.); WF = [turn(f"wf{i}", ball, wm, ROOT, (-4.9, 0, -2.), n=64) for i in range(6)]; EVW = []
for x in PF: EVW += ([(19.80 + .32 * i, 2.3) for i in range(4)] if 17 < x < 20 else [(x + .05, 4.2)] if x > 20.5 else [])
for f in F:
    t = f / FPS; p = dyn.ph(t); pose(f, p * pi); kf(WH, "rotation_euler", (0, p * pi * dyn.R1 / dyn.R2, 0), f)
    for k, (v, sp, cr_) in VV.items(): l = dyn.lift(p, k) * LF; kf(v, "location", (0, 0, -l), f); kf(sp, "scale", (1, 1, (.39 - l) / .39), f); kf(cr_, "rotation_euler", (0, p * pi / 2, 0), f)
    q = dyn.flame(t); ph_ = p % 4; c_ = dyn.crown(p); g = mj((ph_ - 2.0) / .16) if 2 < ph_ < 3.4 else 0; h = (3.90 - c_) / 2; kf(fk, "scale", (.74 * g + 1e-4, .74 * g + 1e-4, (h * 1.02) * g + 1e-4), f); kf(fk, "location", (0, 0, (3.90 - (3.90 - c_) / 2 * g) if g > 0 else 3.9), f); kp(fk, q * .95, f)
    sk = math.exp(-((ph_ - 2.0) / .012) ** 2) if 4.95 < t < 17 else 0; sk = max(sk, mj((t - 12.50) / .05) * (1 - mj((t - 12.80) / .1)) * (.6 + .4 * math.sin(t * 95)) if 12 < t < 13 else 0); kf(fc, "scale", (.05 + .07 * sk,) * 3 if sk > .01 else (1e-4,) * 3, f); kp(fc, sk, f); kf(FL, "energy", 130 * q + 25 * sk, f); FL2.energy = 38 * q; FL2.keyframe_insert("energy", frame=f)
    live = [(t - a) * v for a, v in EVW if 0 < (t - a) * v < 4.6][-6:]
    for i, o in enumerate(WF): r = live[i] if i < len(live) else 0; kf(o, "scale", (max(r, 1e-4),) * 3, f); kp(o, .8 * mj(r / .6) * max(0, 1 - r / 4.6) ** 1.3 * (1 - mj((t - 24.5) / .4)), f)
# ---------- teaser: phones that change year together ----------
PC = Vector((-9., -4., -13.)); PH = emp("phones", tuple(PC), None); scr = bpy.data.materials.new("scr"); scr.use_nodes = True; b_ = scr.node_tree.nodes["Principled BSDF"]; b_.inputs["Base Color"].default_value = (.004, .004, .006, 1); b_.inputs["Roughness"].default_value = .12; b_.inputs["Coat Weight"].default_value = 1.; b_.inputs["Emission Color"].default_value = (*lin("#C8101C"), 1)
TF = 26.05
for f in F: t = f / FPS; b_.inputs["Emission Strength"].default_value = .015 + .26 * mj((t - TF) / .12) * (.35 + .65 * math.exp(-max(0, t - TF - .1) * 1.6)); b_.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
wt = bpy.data.materials.new("wt"); wt.use_nodes = True; q_ = wt.node_tree.nodes["Principled BSDF"]; q_.inputs["Emission Color"].default_value = (1, 1, 1, 1); q_.inputs["Emission Strength"].default_value = .95; font = bpy.data.fonts.load(LOOK_DIR + "/MontBold.ttf")
def txt(s, size):
    c = bpy.data.curves.new(s, "FONT"); c.body = s; c.size = size; c.font = font; c.align_x = "CENTER"; c.align_y = "CENTER"; o = bpy.data.objects.new("t", c); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); me.materials.clear(); me.materials.append(wt); return me
TX = {s: txt(s, z) for s, z in (("23:59", .30), ("2026", .20), ("00:00", .30), ("2027", .44))}; k = 0
for i in range(-2, 3):
    for j in range(-2, 3):
        G_ = emp(f"ph{i}{j}", (i * 1.42, .25 * (abs(i) + abs(j)), j * 2.62 + (.6 if i % 2 else 0)), PH); G_.rotation_euler = (0, 0, i * -.10); plate(f"pb{i}{j}", rounded(1.18, 2.40, .17), .12, R["steel"], G_, (0, .06, 0), AX, .03); o = plate(f"ps{i}{j}", rounded(1.10, 2.32, .14), .03, scr, G_, (0, -.055, 0), AX, .006)
        for s, z, new in (("23:59", .28, 0), ("2026", -.12, 0), ("00:00", .38, 1), ("2027", -.10, 1)):
            o = bpy.data.objects.new(f"tx{k}", TX[s]); k += 1; bpy.context.scene.collection.objects.link(o); o.parent = G_; o.rotation_euler = AX
            for f in range(int(24 * FPS), NF + 1): t = f / FPS; w = mj((t - TF - .02) / .30) if new else 1 - mj((t - TF + .12) / .14); kf(o, "scale", (max(w, 1e-4),) * 3, f); kf(o, "location", (0, -.092, z), f)
def hide(names, seq):
    for n in names:
        o = bpy.data.objects[n]
        for t_, h in seq: o.hide_render = h; o.keyframe_insert("hide_render", frame=int(t_ * FPS))
hide([o.name for o in family(PH) if o.type == "MESH"], [(0, True), (24.2, False), (28.6, True)]); hide([o.name for o in family(WH) if o.type == "MESH"] + ["chain", "sp1g"], [(0, True), (13.4, False), (25.6, True)])
# ---------- room and camera ----------
darkroom(.40); T_ = emp("tg"); c = camera(50, 5.6, T_); colour_render(); fast(8); bpy.context.scene.eevee.bloom_threshold = .9; bpy.context.scene.eevee.gtao_distance = .3; V3 = Vector
for n, loc, tg, e, col in (("wl1", (-10.5, -4.5, 3.5), V3((-6, 1.7, 0)), 420, (.86, .93, 1.)), ("wl2", (-3.0, 5.0, 3.5), V3((-6, 1.7, 0)), 420, (.75, .87, 1.)), ("ml", (-4.0, -4.0, .2), V3((-3, 0, -2)), 160, (.86, .93, 1.)), ("ml2", (4.8, -4.0, 1.0), V3((2.4, 0, 1)), 130, (.86, .93, 1.)), ("pl1", tuple(PC + V3((-4, -5, 4))), PC, 330, (.86, .93, 1.)), ("ck", (-2.2, -4.5, -2.6), V3((0, 0, -.2)), 90, (.86, .93, 1.))):
    l = light(n, loc, col, typ="AREA"); l.shape = "RECTANGLE"; l.size = .5; l.size_y = 4.5; l.energy = e * .42; bpy.data.objects[n].rotation_euler = (tg - V3(loc)).to_track_quat("-Z", "Y").to_euler()
q0 = (V3((1.7, -7.7, 4.5)), V3((.05, 0, 3.80)), 50)
CK = [(0, *q0), (2.9, V3((-1.2, -9.0, 4.3)), V3((0, 0, 3.7)), 50), (5.2, V3((-2.0, -7.3, 4.7)), V3((-.55, 0, 3.75)), 50), (7.4, V3((-1.1, -7.0, 4.3)), V3((-.3, 0, 3.55)), 50), (10.0, V3((.7, -6.6, 4.0)), V3((0, 0, 3.55)), 50), (12.1, V3((.9, -4.7, 4.1)), V3((.02, 0, 3.95)), 50), (13.0, V3((.7, -5.6, 4.0)), V3((0, 0, 3.75)), 50), (14.6, V3((.9, -10.6, 3.2)), V3((0, 0, 2.35)), 50), (16.4, V3((10.2, -15.0, 3.0)), V3((-1.9, .4, 1.3)), 50), (17.3, V3((9.4, -14.0, 3.2)), V3((-1.5, .3, 1.5)), 50),
    (18.4, V3((3.4, -8.8, 4.4)), V3((.75, 0, 3.7)), 50), (19.35, V3((-.6, -10.6, .6)), V3((-.3, 0, -.4)), 50), (20.1, V3((-7.2, -9.2, -.5)), V3((-4.7, 0, -1.55)), 50), (21.1, V3((-9.2, -10.2, .2)), V3((-4.7, .1, -1.2)), 50), (22.6, V3((-17.0, -16.0, 3.2)), V3((-3.3, .4, 1.1)), 50), (24.2, V3((-15.8, -17.2, 3.4)), V3((-3.2, .4, 1.1)), 50), (25.5, PC + V3((-1.3, -9.6, .5)), PC + V3((0, 0, .55)), 50), (27.3, PC + V3((.9, -9.0, .5)), PC + V3((0, 0, .5)), 50), (28.5, V3((2.0, -7.95, 4.55)), V3((.05, 0, 3.80)), 50), (TOTAL, *q0)]
path_cam(c, CK, FPS, TOTAL)
for f in F:
    t_ = f / FPS; i = max([j for j in range(len(CK)) if CK[j][0] <= t_] or [0]); i = min(i, len(CK) - 2); u = mj((t_ - CK[i][0]) / (CK[i + 1][0] - CK[i][0])); kf(T_, "location", CK[i][2].lerp(CK[i + 1][2], u), f)
run(TOTAL); linear(); sc = bpy.context.scene; sc.render.fps = FPS; sc.frame_start = 0; sc.frame_end = NF - 1
for a in bpy.data.actions:
    for fc_ in a.fcurves:
        if fc_.data_path == "hide_render":
            for k_ in fc_.keyframe_points: k_.interpolation = "CONSTANT"
from bpy_extras.object_utils import world_to_camera_view as w2c
VP = {"in": V3((-.62, 0, 4.60)), "ex": V3((.62, 0, 4.60))}
PT = dict(vin=lambda p: VP["in"], vex=lambda p: VP["ex"], pis=lambda p: V3((.5, -.6, dyn.crown(p) - .35)), plug=lambda p: V3((.1, 0, 4.95)), crank=lambda p: V3((.5, -.5, -.55)), chain=lambda p: V3((-3.0, 1.16, 1.05)), muf=lambda p: V3((-3.2, -.0, -1.55)))
LAB = {k_: [] for k_ in PT}
for f in range(NF):
    sc.frame_set(f)
    for k_, g in PT.items(): v = w2c(sc, c, g(dyn.ph(f / FPS))); LAB[k_].append((round(v.x * 1080, 1), round((1 - v.y) * 1920, 1)))
json.dump(LAB, open("lab.json", "w")); bpy.ops.wm.save_as_mainfile(filepath=LOOK_DIR + "/film.blend"); print("SAVED")
