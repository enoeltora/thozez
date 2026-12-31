import bpy, sys, os, json, math, random, bmesh; bpy.ops.wm.read_factory_settings(use_empty=True); LOOK_DIR = "/home/claude/jam"; sys.path.insert(0, LOOK_DIR)
for q in ("look.py", "motion.py", "mech.py", "real.py", "tech.py"): exec(open(LOOK_DIR + "/" + q).read())
import dyn; init(); random.seed(2); FPS = 30; TOTAL = dyn.T; NF = int(round(TOTAL * FPS)); R = metals(); MAT.update(rubber=R["rubber"], dark=R["dark"], steel=R["steel"]); F = range(-1, NF + 1); mj = dyn.mj; pi = math.pi; V3 = Vector; ROOT = emp("root")
x40 = open("ex40_film.py").read(); exec(x40[x40.index("def mesh("):x40.index("ball = [")]); ball = [(math.sin(pi * i / 40), -math.cos(pi * i / 40)) for i in range(41)]; AX = (pi / 2, 0, 0)
def emis(name, col, e, base=(.02, .02, .02)):
    m = bpy.data.materials.new(name); m.use_nodes = True; q = m.node_tree.nodes["Principled BSDF"]; q.inputs["Base Color"].default_value = (*base, 1); q.inputs["Emission Color"].default_value = (*lin(col), 1); q.inputs["Emission Strength"].default_value = e; return m
def glowm(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = N(m.node_tree); b = m.node_tree.nodes["Principled BSDF"]; A = lambda a: t.n("ShaderNodeAttribute", attribute_name=a).outputs["Fac"]; cr = t.n("ShaderNodeValToRGB"); e = cr.color_ramp.elements; e[0].color = (*lin("#BFE2FF"), 1); q = e.new(.5); q.color = (*lin("#FFB534"), 1); e[2].color = (*lin("#FF1420"), 1)
    t.l.new(A("r"), cr.inputs[0]); t.l.new(cr.outputs[0], b.inputs["Emission Color"]); t.l.new(cr.outputs[0], b.inputs["Base Color"]); t.put(b.inputs["Emission Strength"], A("e")); return m
wt = emis("wt", "#FFFFFF", .95); rd = emis("rd", "#FF1826", 1.5); dimw = emis("dimw", "#AEB9C8", .55)
# ---------- phones: x right, y up, z towards the viewer; one shared mesh per part ----------
PR = emp("phones"); font = bpy.data.fonts.load(LOOK_DIR + "/MontBold.ttf"); frm = real("frame", "#8E949F", .22, "brushed", wear=.5, grime=.3); bez = real("bezm", "#07070A", .25, "polish", metal=0., wear=0., grime=0., coat=.6)
scr = bpy.data.materials.new("scr"); scr.use_nodes = True; t_ = N(scr.node_tree); b_ = scr.node_tree.nodes["Principled BSDF"]; b_.inputs["Base Color"].default_value = (.004, .004, .006, 1); b_.inputs["Roughness"].default_value = .14; b_.inputs["Coat Weight"].default_value = 1.
sx = t_.n("ShaderNodeSeparateXYZ"); t_.l.new(t_.n("ShaderNodeTexCoord").outputs["Object"], sx.inputs[0]); fl = t_.n("ShaderNodeValue", name="fl"); g_ = t_.rng(sx.outputs[1], -1.3, 1.2, 1., .35); t_.put(b_.inputs["Emission Color"], t_.mix(t_.rng(fl.outputs[0], 0., .12), lin("#1B2434"), lin("#D01020"))); t_.put(b_.inputs["Emission Strength"], t_.m("ADD", t_.m("MULTIPLY", g_, .16), t_.m("MULTIPLY", t_.m("MULTIPLY", fl.outputs[0], g_), .75)))
for f in F: fl.outputs[0].default_value = dyn.flash(f / FPS); fl.outputs[0].keyframe_insert("default_value", frame=f)
def keep(o): me = o.data; bpy.data.objects.remove(o); return me
def quads(name, Q, m): me = bpy.data.meshes.new(name); me.from_pydata([(*p, 0) for q in Q for p in q], [], [tuple(range(4 * i, 4 * i + 4)) for i in range(len(Q))]); me.materials.append(m); return me
def ray(a, r0, r1, w0, w1): c, s = math.sin(a), math.cos(a); return [(c * r0 + s * w0, s * r0 - c * w0), (c * r1 + s * w1, s * r1 - c * w1), (c * r1 - s * w1, s * r1 + c * w1), (c * r0 - s * w0, s * r0 + c * w0)]
def txt(s, size):
    c = bpy.data.curves.new(s, "FONT"); c.body = s; c.size = size; c.font = font; c.align_x = "CENTER"; c.align_y = "CENTER"; o = bpy.data.objects.new("t", c); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); me.materials.clear(); me.materials.append(wt); return me
D = .43; ME = dict(body=keep(plate("body", rounded(1.18, 2.40, .17), .10, frm, None, (0, 0, 0), (0, 0, 0), .025)), rim=keep(tube("rim", [(x, y, 0) for x, y in rounded(1.18, 2.40, .17)], .034, frm, None, cyc=True)), scr=keep(plate("scr", rounded(1.125, 2.345, .15), .03, scr, None, (0, 0, 0), (0, 0, 0), .006)),
    ticks=quads("ticks", [ray(TAU * i / 60, D * (.80 if i % 5 == 0 else .90), D, .009 if i % 5 == 0 else .0045, .009 if i % 5 == 0 else .0045) for i in range(60)], wt), hand=quads("hand", [ray(0, -.10, D * .93, .017, .009)] + [ray(TAU * i / 12, 0, .034, .010, .010) for i in range(12)], rd))
btn = keep(box("btn", (.02, .24, .05), R["steel"], None, bev=.008))
TX = {"23:59": txt("23:59", .33), "2026": txt("2026", .20), "00:00": txt("00:00", .30), "2027": txt("2027", .46)}; HN = {}; TN = []; SG = {}
def inst(me, p, loc, name="i"): o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.parent = p; o.location = loc; o["hi"] = 0.; o["clay"] = 0.; return o
for c in dyn.COL:
    P = emp(f"ph{c[0]}{c[1]}", dyn.pos(*c), PR, AX); inst(ME["body"], P, (0, 0, -.05)); inst(ME["rim"], P, (0, 0, .01)); inst(btn, P, (.60, .45, -.01)); S_ = SG[c] = emp(f"sg{c[0]}{c[1]}", (0, 0, 0), P); inst(ME["scr"], S_, (0, 0, .065)); inst(ME["ticks"], S_, (0, .46, .083)); HN[c] = inst(ME["hand"], S_, (0, .46, .087), "hand")
    for s, y, n in (("23:59", -.30, 0), ("2026", -.64, 0), ("00:00", -.24, 1), ("2027", -.70, 1)): TN.append((inst(TX[s], S_, (0, y, .083), "tx"), n))
for f in F:
    t = f / FPS; w = dyn.new(t)
    for c, o in HN.items(): kf(o, "rotation_euler", (0, 0, -TAU * dyn.hand(c, t) / 60), f)
for o, n in TN:
    for f in F: w = dyn.new(f / FPS); w = w if n else 1 - min(1, w * 1.6); kf(o, "scale", (max(w, 1e-4),) * 3, f)
LO, LI_ = 3.35, 9.35
for f in F:
    t = f / FPS; u = mj((t - LO) / 1.35) - mj((t - LI_ + .55) / 1.15); o = SG[(0, 0)]; kf(o, "location", (.5 * u, 4.6 * u, 1.7 * u), f); kf(o, "rotation_euler", (-.55 * u, .2 * u, .12 * u), f)
# ---------- inside the middle phone (built 5x larger) ----------
IN = emp("inside", (0, 0, .002), bpy.data.objects["ph00"]); IN.scale = (.2,) * 3; cast = real("cast", "#4A4E57", .45, "cast", bump=.5, wear=.3)
plate("tray", rounded(5.6, 11.7, .7), .05, cast, IN, (0, 0, .0), (0, 0, 0), .01)
bt = box("batt", (2.35, 6.3, .16), real("batm", "#111217", .5, "cast", metal=.1, wear=0., bump=.25), IN, (-1.42, -1.75, .10), bev=.05); box("bl", (1.5, 1.0, .008), real("blm", "#C9CDD4", .5, "cast", metal=0., wear=0., grime=.1, bump=.1), IN, (-1.42, -.9, .184), bev=0); box("btab", (.7, 1.5, .02), real("tabm", "#B0101A", .4, "polish", metal=0., wear=0.), IN, (-1.42, -4.55, .19), bev=0)
for i in range(5): box(f"bln{i}", (1.1 - .15 * (i % 3), .05, .004), R["black"], IN, (-1.42, -.6 - i * .15, .191), bev=0)
bm = real("pcb", "#0A1512", .36, "brushed", metal=.1, wear=0., grime=.6, bump=.4, coat=.4); plate("pcb", [(-2.65, 5.45), (-2.65, 1.75), (-.05, 1.75), (-.05, -4.7), (2.65, -4.7), (2.65, 5.45)][::-1], .06, bm, IN, (0, 0, .06), (0, 0, 0), .012); ZB = .092
CX = [(.72, 2.95), (1.86, 2.95)]; package("soc", 1.25, -.55, 1.75, 1.75, R, IN, z=ZB, pins=18, h=.13); package("ic2", 1.3, -3.2, 1.5, 1.0, R, IN, z=ZB, pins=12, h=.10); package("ic3", -.95, 2.75, 1.1, .9, R, IN, z=ZB, pins=10, h=.10)
for n, x, y, a, b in (("sh1", -1.75, 4.6, 1.35, 1.2), ("sh2", 1.75, 4.75, 1.4, .9)): plate(n, rounded(a, b, .08), .14, R["steel"], IN, (x, y, ZB + .07), (0, 0, 0), .02)
for x, y in ((-.25, 4.65), (.62, 4.75)): disc(f"cam{x}", .36, .12, R["dark"], IN, (x, y, ZB), n=64, ch=.02); disc(f"cb{x}", .27, .05, bez, IN, (x, y, ZB + .11), n=48, ch=.02); disc(f"cr{x}", .30, .03, R["chrome"], IN, (x, y, ZB + .115), hole=.265, n=48, ch=.008)
sig = signal("sig", speed=2.2, gap=2.4, tail=1.0, power=5.); TP = []
for k, (x, y) in enumerate(CX):
    for s in (-.16, .16): e = 1.25 + (x - 1.29) * .7 + s * .6; TP.append([(x + s, y - .78), (x + s, 1.35), (e, .85), (e, .38)])
tr = traces("tr", TP, .05, ZB, sig, IN); power(tr, [(0, 0), (5.4, 0), (5.9, 1), (9.4, 1), (9.8, 0)]); g = random.Random(4); B2 = []
for i in range(46):
    x = g.uniform(.1, 2.45); y = g.choice((-1.9, 1.7, -2.2, 5.2)) + g.uniform(-.1, .1); L = g.uniform(.3, 1.2); B2.append([(x, y), (x + g.choice((-.2, .2)), y - .25), (x + .0, y - .25 - L)])
tr2 = traces("tr2", B2, .022, ZB - .001, R["copper"], IN, h=.006); sp = []
for i in range(420):
    x, y = g.uniform(-2.5, 2.5), g.uniform(-4.5, 5.3)
    if (x < .1 and y < 1.95) or any(abs(x - a) < w and abs(y - b) < h for a, b, w, h in ((.72, 2.95, .50, .98), (1.86, 2.95, .50, .98), (1.25, -.55, 1.08, 1.12), (1.3, -3.2, .92, .72), (-.95, 2.75, .74, .66), (-1.75, 4.6, .82, .74), (1.75, 4.75, .84, .60), (-.25, 4.65, .44, .44), (.62, 4.75, .44, .44), (1.3, 1.2, .95, .9))) or any(abs(x - a) < .19 and abs(y - b) < .16 for a, b, *_ in sp): continue
    sp.append((x, y, g.random() < .4, g.choice((.7, .8, 1.))))
smd("caps", sp, R, IN, z=ZB); print("caps", len(sp))
for i, (x, y) in enumerate(((-2.4, 5.2), (2.42, 5.25), (2.4, -4.4), (.2, -4.4), (2.42, 1.95), (-2.4, 2.0))): disc(f"scw{i}", .12, .05, R["chrome"], IN, (x, y, ZB), n=32, ch=.02); box(f"scs{i}", (.14, .03, .01), R["rubber"], IN, (x, y, ZB + .05), bev=0)
cer = real("cerb", "#B9B2A4", .4, "cast", metal=0., wear=0., grime=.5, bump=.2); gold = real("goldm", "#E0A030", .18, "polish", wear=.1, grime=.2); qz = bpy.data.materials.new("qz"); qz.use_nodes = True; q = qz.node_tree.nodes["Principled BSDF"]; q.inputs["Base Color"].default_value = (*lin("#7FB2D6"), 1); q.inputs["Roughness"].default_value = .06; q.inputs["Coat Weight"].default_value = 1.; q.inputs["Emission Color"].default_value = (*lin("#7CC4F4"), 1); q.inputs["Emission Strength"].default_value = .10
FK = []; LD = []
for k, (x, y) in enumerate(CX):
    E = emp(f"xt{k}", (x, y, ZB), IN); plate(f"cbase{k}", rounded(.80, 1.66, .06), .05, cer, E, (0, 0, .025), (0, 0, 0), .01); box(f"cfl{k}", (.62, 1.48, .012), R["black"], E, (0, 0, .054), bev=0)
    for s in (-1, 1): box(f"cw{k}{s}", (.09, 1.66, .30), cer, E, (s * .355, 0, .18), bev=.012); box(f"cv{k}{s}", (.80, .09, .30), cer, E, (0, s * .785, .18), bev=.012); box(f"gw{k}{s}", (.07, 1.62, .012), gold, E, (s * .355, 0, .334), bev=.003); box(f"gv{k}{s}", (.76, .07, .012), gold, E, (0, s * .785, .334), bev=.003); box(f"pd{k}{s}", (.14, .20, .06), gold, E, (s * .13, -.58, .09), bev=.01)
    box(f"fb{k}", (.42, .30, .09), qz, E, (0, -.52, .17), bev=.015); box(f"fe{k}", (.30, .16, .012), gold, E, (0, -.56, .220), bev=.002)
    for s in (-1, 1):
        p = emp(f"pr{k}{s}", (s * .125, -.38, .17), E); box(f"pg{k}{s}", (.135, .98, .09), qz, p, (0, .47, 0), bev=.012); box(f"pe{k}{s}", (.05, .70, .010), gold, p, (0, .36, .048), bev=.002); box(f"pt{k}{s}", (.105, .12, .010), gold, p, (0, .87, .048), bev=.002); FK.append((p, k, s))
    l = plate(f"lid{k}", rounded(.78, 1.64, .06), .03, R["steel"], E, (0, 0, .36), (0, 0, 0), .008); LD.append((l, k))
for f in F:
    t = f / FPS
    for p, k, s in FK: kf(p, "rotation_euler", (0, 0, -s * .062 * dyn.fork(t, k)), f)
    for l, k in LD: u = mj((t - 4.65 - .15 * k) / .95) - mj((t - 9.2) / .5); kf(l, "location", ((k - .5) * 1.8 * u, 2.6 * u, .36 + 2.2 * u), f); kf(l, "rotation_euler", (-1.1 * u, (k - .5) * .9 * u, 0), f)
# ---------- atomic clock (caesium fountain) and its servers ----------
C = V3(dyn.C); CL = emp("clock", C); cop = R["copper"]; turn("cbs", [(0, -3.0), (1.35, -3.0), (1.42, -2.94), (1.42, -2.72), (1.30, -2.62), (.95, -2.58), (.9, -2.5), (0, -2.5)], R["dark"], CL); bolts("cbt", 12, 1.18, .055, R["chrome"], CL, z=-2.62)
turn("cho", [(0, -2.5), (.42, -2.5), (.50, -2.42), (.50, -2.30), (.62, -2.2), (.62, -2.12)], R["steel"], CL)
cutturn("cha", [(.40, -2.16), (.66, -2.16), (.70, -2.10), (.70, -1.30), (.66, -1.24), (.40, -1.24), (.40, -1.32), (.60, -1.36), (.60, -2.04), (.40, -2.08)], (R["steel"], R["chrome"], real("cutm", "#B80A14", .4, "brushed", metal=.2, wear=0., coat=.3)), CL, keep=(-25, 205)); CUTM = bpy.data.materials["cutm"]
for i in range(6):
    a = TAU * i / 6 + .52; e = emp(f"col{i}", (0, 0, -1.70), CL); e.rotation_euler = (0, 0, a); y = emp(f"cly{i}", (0, 0, 0), e); y.rotation_euler = (0, pi / 2, 0); turn(f"clm{i}", [(0, .72), (.10, .72), (.13, .75), (.13, .92), (.17, .95), (.17, 1.30), (.14, 1.34), (.07, 1.36), (.07, 1.5), (0, 1.5)], R["black"], y, n=48); disc(f"clr{i}", .185, .05, R["red"], y, (0, 0, 1.08), hole=.165, ch=.01, n=48); tube(f"clf{i}", [(0, 0, 1.48), (-.05, 0, 1.75), (-.35, 0, 1.95), (.0, 0, 2.1), (.75, 0, 1.9), (1.0, 0, 1.4)][::1], .022, R["rubber"], y)
lm = add("lasm", "#FF2A30", .5, 1.4, 1.4, True); LS = []
for i in range(3): a = TAU * i / 6 + .52; o = turn(f"las{i}", [(.028, -.74), (.028, .74)], lm, CL, (0, 0, -1.70), (0, 0, 0), n=20); o.rotation_mode = "XYZ"; o.rotation_euler = (0, pi / 2, a); LS.append(o)
cutturn("cav", [(.24, -.13), (.24, -.05), (.44, -.05), (.44, .33), (.24, .33), (.24, .41), (.56, .41), (.60, .37), (.60, -.09), (.56, -.13)], (cop, cop, CUTM), CL, keep=(-25, 205)); turn("wg", [(0, .60), (.09, .60), (.09, 1.35), (0, 1.35)], cop, CL, (0, 0, .14), (0, pi / 2, .25), n=4)
gls = add("glass", "#8CC8FF", .012, .55, 3.2, True); o = turn("tube", [(.36, -1.24), (.36, 2.10)], gls, CL, n=96); o["k"] = 1.; bpy.data.objects["las0"]["k"] = 0.
for z in (-1.2, -.62, .95, 1.55, 2.12): disc(f"rg{z}", .46, .10, R["chrome"] if z > 0 else R["steel"], CL, (0, 0, z), hole=.355, ch=.02); bolts(f"rb{z}", 8, .41, .022, R["dark"], CL, z=z + .10)
cutturn("shd1", [(.92, -.95), (.96, -.95), (.96, 2.45), (.55, 2.62), (.55, 2.58), (.92, 2.42)], (R["dark"], R["chrome"], CUTM), CL, keep=(5, 175), small=.05); cutturn("shd2", [(1.18, -.95), (1.22, -.95), (1.22, 2.66), (.6, 2.86), (.6, 2.82), (1.18, 2.63)], (R["steel"], R["chrome"], CUTM), CL, keep=(5, 175), small=.05)
turn("cap", [(0, 2.20), (.46, 2.20), (.46, 2.30), (.30, 2.38), (.16, 2.42), (.16, 2.95), (.24, 2.98), (.24, 3.06), (0, 3.06)], R["steel"], CL)
for i in range(4): a = TAU * i / 4 + pi / 4; disc(f"post{i}", .045, 5.4, R["ground"], CL, (1.32 * math.cos(a), 1.32 * math.sin(a), -2.7), n=32); disc(f"pf{i}", .09, .08, R["chrome"], CL, (1.32 * math.cos(a), 1.32 * math.sin(a), 2.66), n=32)
LED = [[], [], []]; RK = []; g = random.Random(9)
for s in (-1, 1):
    for r in range(3):
        x0, y0 = s * (2.30 + .25 * r), 1.0 + r * 1.5; RK.append((x0, y0 + .5, -.1, 1.15, 1.0, 6.0))
        for i in range(15):
            z = -2.75 + i * .38; RK.append((x0, y0 - .02, z, .98, .06, .32)); [LED[0 if g.random() < .8 else 1 if g.random() < .5 else 2].append((x0 - .40 + k * .075, y0 - .055, z + .07, .040, .014, .040)) for k in range(5) if g.random() < .8]; RK += [(x0 + .10 + k * .10, y0 - .055, z - .04, .07, .02, .16) for k in range(4)]
_joined("racks", RK, R["black"], CL, .012); [_joined(f"led{i}", L, m, CL, 0) for i, (L, m) in enumerate(zip(LED, (dimw, rd, emis("ledg", "#FFB534", 1.4))))]
AL = light("al", tuple(C + V3((0, -.5, 0))), (1., .72, .35), .3); PL = light("pl", (0, 0, 0), (1., .2, .2), .2)
for f in F:
    t = f / FPS
    for o in LS: kp(o, .9 * dyn.laser(t), f)
    x = (t - dyn.T0) / dyn.PER; u = x - math.floor(x); AL.energy = 26; AL.keyframe_insert("energy", frame=f); kf(bpy.data.objects["al"], "location", C + V3((0, -.55, -1.75 + 13.4 * u * (1 - u))), f)
# ---------- moving points ----------
b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=1, radius=1.); ico = np.array([v.co for v in b.verts]); fi = [tuple(v.index for v in f.verts) for f in b.faces]; b.free(); np.save("ico.npy", ico); n_ = len(ico); gm = glowm("gm")
ns = len(dyn.SIG) * dyn.NB; o = mesh("beads", dyn.beads(0., ico)[0], [tuple(q + i * n_ for q in f) for i in range(ns) for f in fi], gm, 80, False); o2 = mesh("atoms", dyn.atoms(15., ico)[0], [tuple(q + i * n_ for q in f) for i in range(dyn.NA) for f in fi], gm, 80, False)
lnm = add("lnm", "#8FB8E8", .30, .5, 1.); LN = []
for c in dyn.COL:
    P = dyn.bez(dyn.path(c), np.linspace(0, 1, 60)); o = tube(f"ln{c[0]}{c[1]}", [tuple(p) for p in P], .008, lnm, None, res=2); near = abs(c[0]) + abs(c[1]) < 2 and c[1] == 0
    for f in F: t = f / FPS; kp(o, (mj((t - 12.3) / .5) * (1 - mj((t - 15.2) / .4)) if c == (0, 0) else 0) + (mj((t - 17.6) / .5) * (1 - mj((t - 20.0) / .5)) if near else 0) + .8 * mj((t - 20.5) / .6) * (1 - mj((t - 24.0) / .5)), f)
# ---------- teaser: navigation satellite ----------
S = V3((-12.5, 2., 1.)); SA = emp("sat", S); SA.rotation_euler = (.35, .28, -.5); foil = real("foil", "#D8962A", .24, "cast", bump=2.2, wear=.2, grime=.3); box("sb", (1.1, 1.1, 1.35), foil, SA, bev=.05); box("sb2", (1.2, 1.2, .10), R["alu"], SA, (0, 0, -.70), bev=.02); box("sb3", (1.2, 1.2, .08), R["alu"], SA, (0, 0, .70), bev=.02)
for i in range(12): a = TAU * i / 12; q = .40 if i % 2 else .20; turn(f"an{i}", [(0, -1.12), (.075, -1.12), (.085, -1.08), (.085, -.75), (0, -.75)], R["ceramic"], SA, (q * math.cos(a), q * math.sin(a), 0), n=32)
turn("dish", [(0, .80), (.16, .82), (.32, .90), (.42, 1.0), (.44, 1.0), (.33, .87), (.16, .78), (0, .76)], R["ceramic"], SA, (.15, 0, 0), n=64); disc("dm", .03, .32, R["steel"], SA, (.15, 0, .80), n=24); cell = real("cell", "#0C1640", .16, "brushed", metal=.5, wear=0., grime=0., bump=.2, coat=.9)
for s in (-1, 1):
    disc(f"arm{s}", .045, .55, R["steel"], SA, (s * .5, 0, 0), (0, s * pi / 2, 0), n=24)
    for k in range(3): x = s * (1.55 + k * 1.16); box(f"pn{s}{k}", (1.10, .05, 1.25), R["alu"], SA, (x, .03, 0), bev=.01); _joined(f"ce{s}{k}", [(x - .405 + a * .27, -.004, -.47 + b * .235, .25, .02, .215) for a in range(4) for b in range(5)], cell, SA, .003)
em_ = bpy.data.materials.new("earth"); em_.use_nodes = True; t = N(em_.node_tree); q = em_.node_tree.nodes["Principled BSDF"]; tc = t.n("ShaderNodeTexCoord").outputs["Object"]; nz = t.n("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = .16; nz.inputs["Detail"].default_value = 9.; nz.inputs["Distortion"].default_value = .9; t.l.new(tc, nz.inputs["Vector"]); n2 = t.n("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = .09; n2.inputs["Detail"].default_value = 8.; t.l.new(tc, n2.inputs["Vector"])
c_ = t.mix(t.rng(n2.outputs[0], .53, .56), (.006, .03, .10), (.035, .075, .03)); c_ = t.mix(t.rng(nz.outputs[0], .52, .72), c_, (.62, .68, .76)); t.put(q.inputs["Base Color"], c_); q.inputs["Roughness"].default_value = .55; t.put(q.inputs["Emission Color"], c_); q.inputs["Emission Strength"].default_value = .32
turn("earth", [(22 * a, 22 * b) for a, b in ball], em_, None, S + V3((6, 24, -19)), n=160); at = add("atm", "#4FA8FF", .0, 1.0, 5.); o = turn("atmo", [(22.5 * a, 22.5 * b) for a, b in ball], at, None, S + V3((6, 24, -19)), n=160); o["k"] = .55
gst = random.Random(3); Q = []
for i in range(260): p = S + V3((gst.uniform(-34, 34), 60, gst.uniform(-20, 40))); Q.append((p.x, p.y, p.z) + (gst.uniform(.05, .14),) * 3)
_joined("stars", Q, emis("stm", "#DCE8FF", 1.), None, 0)
for f in F: t = f / FPS; kf(SA, "rotation_euler", (.35, .28 + .04 * math.sin(t), -.5 + .05 * (t - 25)), f)
def hide(ob, seq):
    for o in ob:
        if o.type != "MESH": continue
        for t_, h in seq: o.hide_render = h; o.keyframe_insert("hide_render", frame=int(round(t_ * FPS)))
XT = family(bpy.data.objects['xt0']) + family(bpy.data.objects['xt1']); hide([o for o in family(IN) if o not in XT], [(0, True), (3.3, False), (10.4, True)]); hide(XT, [(0, True), (3.65, False), (9.5, True)]); hide(family(CL) + [o2], [(0, True), (12.9, False), (19.2, True)]); hide(family(SA) + [bpy.data.objects[n] for n in ("earth", "atmo", "stars")], [(0, True), (24.35, False), (27.95, True)])
cen = {(i, j) for i in (-1, 0, 1) for j in (-1, 0, 1)}
hide([o for c in dyn.COL for o in family(bpy.data.objects[f"ph{c[0]}{c[1]}"]) if c != (0, 0)], [(0, False), (5.6, True), (8.9, False), (14.5, True), (17.5, False), (25.6, True), (26.2, False)])
# ---------- light and camera ----------
darkroom(.40); T_ = emp("tg"); c = camera(50, 5.6, T_); colour_render(); fast(8); ee = bpy.context.scene.eevee; ee.bloom_threshold = .9; ee.gtao_distance = .22
def area(n, loc, tg, e, col, sx=.5, sy=4.5):
    l = light(n, loc, col, typ="AREA"); l.shape = "RECTANGLE"; l.size = sx; l.size_y = sy; l.energy = e; bpy.data.objects[n].rotation_euler = (V3(tg) - V3(loc)).to_track_quat("-Z", "Y").to_euler()
CO = (.86, .93, 1.); area("w1", (-5.5, -5., 4.), (0, 0, 0), 190, CO); area("w2", (6., -4., -2.), (0, 0, 0), 90, (1., .55, .45)); area("m1", (-1.3, -1.6, 1.9), (.25, 0, .55), 7, CO, .25, 1.2); area("m2", (1.5, -1.0, .1), (.25, 0, .55), 3.5, (1., .72, .5), .2, 1.)
area("c1", tuple(C + V3((-4., -4.5, 2.5))), C, 230, CO); area("c2", tuple(C + V3((3.6, -3.4, -1.5))), C, 110, (1., .70, .52)); area("c3", tuple(C + V3((0, -5., 5.))), C + V3((0, 1.5, 0)), 160, CO); area("s1", tuple(S + V3((-4.5, -5., 4.))), S, 420, (1., .95, .88)); area("s2", tuple(S + V3((5., -2., -3.))), S, 130, (.5, .72, 1.)); es = bpy.data.lights.new("es", "SUN"); es.energy = 0; 
q0 = (V3((1.0, -6.3, .55)), V3((.03, 0, .32)), 50); X = V3((.258, 0, .585))
CK = [(0, *q0), (2.5, V3((-.9, -13.3, 1.0)), V3((0, 0, .55)), 50), (4.5, V3((-.3, -4.2, .75)), V3((.10, 0, .45)), 50), (5.9, X + V3((.30, -1.42, -.42)), X + V3((0, 0, .06)), 50), (9.0, X + V3((-.26, -1.30, -.30)), X + V3((0, 0, .06)), 50), (10.35, V3((-.1, -10.6, .75)), V3((0, 0, .50)), 50), (12.4, V3((.2, -10.3, .85)), V3((0, 0, .62)), 50), (14.8, C + V3((1.7, -12.4, -.7)), C + V3((0, 0, .45)), 50), (17.6, C + V3((-1.3, -10.6, .1)), C + V3((0, 0, .55)), 50), (19.25, V3((-.2, -10.4, .9)), V3((0, 0, .60)), 50), (20.7, V3((0, -10.6, .9)), V3((0, 0, .60)), 50), (22.3, V3((.7, -14.2, 1.2)), V3((0, 0, .85)), 50), (24.0, V3((.2, -13.6, 1.1)), V3((0, 0, .8)), 50), (25.5, S + V3((2.2, -10.6, .9)), S + V3((0, 0, .75)), 50), (26.9, S + V3((1.0, -10.9, .7)), S + V3((0, 0, .75)), 50), (TOTAL, *q0)]
path_cam(c, CK, FPS, TOTAL); run(TOTAL); linear(); sc = bpy.context.scene; sc.render.fps = FPS; sc.frame_start = 0; sc.frame_end = NF - 1
for a in bpy.data.actions:
    for fc_ in a.fcurves:
        if fc_.data_path == "hide_render":
            for k_ in fc_.keyframe_points: k_.interpolation = "CONSTANT"
from bpy_extras.object_utils import world_to_camera_view as w2c
hp = lambda i: (lambda f: V3(dyn.pos(i, 0)) + V3((0, -.1, 1.22)))
PT = dict(xt=lambda f: X + V3((-.115, -.05, .12)), xt2=lambda f: X + V3((.115, -.05, .12)), pL=hp(-1), pC=hp(0), pR=hp(1), atom=lambda f: C + V3((.12, -.1, 1.45)), srv=lambda f: C + V3((-2.55, .55, -2.2)))
LAB = {k_: [] for k_ in PT}
for f in range(NF):
    sc.frame_set(f)
    for k_, g_ in PT.items(): v = w2c(sc, c, g_(f)); LAB[k_].append((round(v.x * 1080, 1), round((1 - v.y) * 1920, 1)))
json.dump(LAB, open("lab.json", "w")); bpy.ops.wm.save_as_mainfile(filepath=LOOK_DIR + "/film.blend"); print("SAVED", len(bpy.data.objects))
