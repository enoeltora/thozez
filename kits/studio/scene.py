# look test: a real set (arch niche, stone table, candle, props) with one motivated key light
import bpy, bmesh, math, sys, random, time
from mathutils import Vector
import json, os
import numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; MODE = A[0]; D_ = "/home/claude/candle/"; FPS = 30; TOTAL = 24.8
WORDS = json.load(open(D_ + "narration_words.json"))
def w_(k, i=0): return [w[1] for w in WORDS if w[0].lower().strip(".,?:") == k][i]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def M(n, col, rough=0.5, metal=0.0, emit=None, es=0.0, sss=0.0, trans=0.0, coat=0.0, bump=None):
    m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if emit: b.inputs["Emission Color"].default_value = (*emit, 1); b.inputs["Emission Strength"].default_value = es
    if sss: b.inputs["Subsurface Weight"].default_value = sss; b.inputs["Subsurface Radius"].default_value = (0.25, 0.09, 0.05); b.inputs["Subsurface Scale"].default_value = 0.35
    if trans: b.inputs["Transmission Weight"].default_value = trans; b.inputs["IOR"].default_value = 1.45; m.use_screen_refraction = True
    if coat: b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = 0.06
    if bump:
        sc_, st = bump; no = nt.nodes.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = sc_; no.inputs["Detail"].default_value = 8; bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = st; bp.inputs["Distance"].default_value = 0.02; tc = nt.nodes.new("ShaderNodeTexCoord")
        nt.links.new(tc.outputs["Object"], no.inputs[0]); nt.links.new(no.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs[0], b.inputs["Normal"])
    return m
WALL = M("wall", (0.50, 0.022, 0.02), 0.85, bump=(9, 0.25)); NICHE = M("niche", (0.36, 0.012, 0.013), 0.88, bump=(9, 0.25)); STONE = M("stone", (0.82, 0.77, 0.74), 0.38, coat=0.25, bump=(24, 0.05))
WAX = M("wax", (0.93, 0.86, 0.80), 0.42, sss=0.6, coat=0.2); SIL = M("sil", (0.88, 0.88, 0.9), 0.16, 1.0); CER = M("cer", (0.62, 0.012, 0.018), 0.22, coat=0.8); BLK = M("blk", (0.015, 0.013, 0.013), 0.6); PAPER = M("paper", (0.85, 0.8, 0.76), 0.7); WOOD = M("wood", (0.55, 0.36, 0.2), 0.7); RHEAD = M("rh", (0.55, 0.01, 0.012), 0.7, bump=(90, 0.5)); GLS = M("gls", (1, 1, 1), 0.02, trans=1.0)
def obj(n, vs, fs, mat, smooth=True, ang=40):
    me = bpy.data.meshes.new(n); me.from_pydata(vs, [], fs); me.update(); o = bpy.data.objects.new(n, me); sc.collection.objects.link(o); me.materials.append(mat)
    for p in me.polygons: p.use_smooth = smooth
    me.use_auto_smooth = True; me.auto_smooth_angle = math.radians(ang); return o
def bev(o, w, s=4): m = o.modifiers.new("b", "BEVEL"); m.width = w; m.segments = s; m.limit_method = "ANGLE"; m.harden_normals = True; return o
def lathe(n, prof, mat, loc=(0, 0, 0), N=128, ang=50):
    vs, fs = [], []
    for r, z in prof:
        for j in range(N): a = 2 * math.pi * j / N; vs.append((r * math.cos(a), r * math.sin(a), z))
    for i in range(len(prof) - 1):
        for j in range(N): k = (j + 1) % N; fs.append((i * N + j, i * N + k, (i + 1) * N + k, (i + 1) * N + j))
    o = obj(n, vs, fs, mat, True, ang); o.location = loc; return o
def box(n, s, loc, mat, rot=(0, 0, 0), b=0.0):
    x, y, z = (q / 2 for q in s); o = obj(n, [(a * x, c * y, d * z) for a in (-1, 1) for c in (-1, 1) for d in (-1, 1)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], mat); o.location = loc; o.rotation_euler = rot
    if b: bev(o, b)
    return o
def rounded(R, h, e, k=8): return [(0, 0), (R - e, 0)] + [(R - e + e * math.sin(a), e - e * math.cos(a)) for a in [math.pi / 2 * i / k for i in range(1, k + 1)]] + [(R - e + e * math.cos(a), h - e + e * math.sin(a)) for a in [math.pi / 2 * i / k for i in range(k + 1)]] + [(0, h)]
# --- wall with a deep arched niche (soft edge) ---
W, H, D, E = 0.98, 1.75, 0.95, 0.07; n = 48
def arch(w, h): return [(-w, -0.6), (-w, 0.0), (-w, h * 0.5), (-w, h)] + [(-w * math.cos(math.pi * k / n), h + w * math.sin(math.pi * k / n)) for k in range(1, n)] + [(w, h), (w, h * 0.5), (w, 0.0), (w, -0.6)]
rings = [];
for k in range(9): a = math.pi / 2 * k / 8; rings.append((E * (1 - math.sin(a)), E * (1 - math.cos(a))))
YW = 0.55; vs, fs = [], []; P0 = arch(W, H); m = len(P0)
outer = [(max(-9, min(9, x * 9)), (-0.6 if z < 0 else z * 1.0 + (8 if z > H * 0.9 else 0))) for x, z in P0]
layers = [[(x, YW, z) for x, z in outer]]
for g, y in rings: layers.append([(x, YW + y, z) for x, z in arch(W + g, H)])
wall = obj("wall", [p for l in layers for p in l], [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(len(layers) - 1) for j in range(m - 1)], WALL, True, 60)
ins = [[(x, YW + E, z) for x, z in P0], [(x, YW + D - 0.2, z) for x, z in P0]]
for k in range(1, 9): a = math.pi / 2 * k / 8; g = 0.2 * (1 - math.cos(a)); ins.append([(x, YW + D - 0.2 + 0.2 * math.sin(a), z) for x, z in arch(W - g, H)])
c = len(ins) * m; iv = [p for l in ins for p in l] + [(0, YW + D, 1.0)]; il = len(ins) - 1
obj("niche", iv, [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(il) for j in range(m - 1)] + [(il * m + j, il * m + j + 1, c) for j in range(m - 1)] + [(il * m + m - 1, il * m, c)], NICHE, True, 60)
# --- table, candle on a fluted ceramic holder, props ---
TZ = 0.0; lathe("table", rounded(1.5, 0.13, 0.05), STONE, (0, -0.75, TZ - 0.13), 200)
fl = 34; vs, fs = [], []; pr = [(0.30, 0.0), (0.335, 0.015), (0.345, 0.05), (0.33, 0.20), (0.27, 0.36), (0.235, 0.42), (0.27, 0.445), (0.275, 0.465), (0.265, 0.475), (0.225, 0.475), (0.215, 0.45), (0.0, 0.445)]; N = fl * 10
for r, z in pr:
    amp = 0.016 if 0.03 < z < 0.40 else 0.0
    for j in range(N): a = 2 * math.pi * j / N; q = r - amp * (1 - abs(math.cos(a * fl / 2))) ; vs.append((q * math.cos(a), q * math.sin(a), z))
for i in range(len(pr) - 1):
    for j in range(N): k = (j + 1) % N; fs.append((i * N + j, i * N + k, (i + 1) * N + k, (i + 1) * N + j))
hold = obj("hold", vs, fs, CER, True, 60)
random.seed(4); N = 96; vs, fs = [], []; cp = [(0.20, 0.45), (0.203, 0.6), (0.20, 0.9), (0.201, 1.12), (0.205, 1.20), (0.200, 1.235), (0.186, 1.243), (0.168, 1.232), (0.150, 1.205), (0.10, 1.193), (0.05, 1.190), (0.0, 1.190)]
wob = [random.uniform(-1, 1) for _ in range(6)]
for r, z in cp:
    for j in range(N): a = 2 * math.pi * j / N; w = sum(wob[k] * math.sin((k + 1) * a + k) for k in range(6)); vs.append(((r + 0.0022 * w) * math.cos(a), (r + 0.0022 * w) * math.sin(a), z + (0.010 * w if z > 1.19 and r > 0.15 else 0)))
for i in range(len(cp) - 1):
    for j in range(N): k = (j + 1) % N; fs.append((i * N + j, i * N + k, (i + 1) * N + k, (i + 1) * N + j))
candle = obj("candle", vs, fs, WAX, True, 80)
def tube(n, pts, r, mat): cu = bpy.data.curves.new(n, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 5; cu.use_fill_caps = True; s = cu.splines.new("POLY"); s.points.add(len(pts) - 1); [setattr(s.points[i], "co", (*p, 1)) for i, p in enumerate(pts)]; o = bpy.data.objects.new(n, cu); sc.collection.objects.link(o); cu.materials.append(mat); return o
tube("wick", [(0.0, 0, 1.185), (0.002, 0, 1.25), (0.012, 0, 1.30), (0.028, 0, 1.325)], 0.0085, BLK)
box("mbox", (0.34, 0.22, 0.085), (0.66, -0.48, 0.0425), CER, (0, 0, 0.42), 0.008); box("mbt", (0.345, 0.19, 0.06), (0.735, -0.445, 0.0425), PAPER, (0, 0, 0.42), 0.004)
for k in range(3): a = 0.9 + k * 0.5; x, y = 0.26 + 0.10 * k, -0.78 + 0.05 * k; box(f"m{k}", (0.30, 0.012, 0.012), (x, y, 0.007), WOOD, (0, 0, a), 0.001); bpy.ops.mesh.primitive_uv_sphere_add(radius=0.014, location=(x + 0.155 * math.cos(a), y + 0.155 * math.sin(a), 0.014)); bpy.context.object.scale = (1.4, 1, 1); bpy.context.object.rotation_euler.z = a; bpy.context.object.data.materials.append(RHEAD); bpy.ops.object.shade_smooth()
lathe("vase", [(0.0, 0.0), (0.12, 0.0), (0.16, 0.03), (0.185, 0.14), (0.165, 0.26), (0.10, 0.34), (0.065, 0.40), (0.06, 0.46), (0.075, 0.485), (0.066, 0.49), (0.05, 0.46), (0.05, 0.40)], SIL, (-0.72, 0.06, 0), 128)

# ================= lights: day and night live together, blended by day(t) =================
sc.world = bpy.data.worlds.new("w"); sc.world.use_nodes = True; bg = sc.world.node_tree.nodes["Background"]
def area(loc, tgt, size, en, col): d = bpy.data.lights.new("a", "AREA"); d.size = size; d.energy = en; d.color = col; o = bpy.data.objects.new("a", d); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); d.use_contact_shadow = True; o["e"] = en; return o
SUN = bpy.data.lights.new("s", "SUN"); SUN.angle = math.radians(1.6); SUN.color = (1.0, 0.86, 0.70); so = bpy.data.objects.new("s", SUN); sc.collection.objects.link(so)
GOB = bpy.data.objects.new("gob", None); sc.collection.objects.link(GOB)
def gob(x, y, w, h): o = box("gob", (w, h, 0.02), (x, y, 0), BLK); o.visible_camera = False; o.parent = GOB
for x in (-0.02, 1.05, -1.09): gob(x, 0, 0.085, 6)
for y in (0.0, 1.15, -1.15): gob(0, y, 6, 0.085)
gob(-4.1, 0, 5.4, 8); gob(4.5, 0, 5.4, 8)
def aim_sun(dx): d = Vector((dx, 0.95, -0.72)).normalized(); q = d.to_track_quat("-Z", "Y").to_euler(); so.rotation_euler = q; GOB.location = Vector((-0.1, 0.4, 1.35)) - d * 5; GOB.rotation_euler = q
DL = [area((-2.6, -3.0, 3.4), (0, 0, 0.8), 3.0, 60, (1, 0.78, 0.7)), area((2.8, -1.6, 2.2), (0, 0.2, 0.9), 1.6, 28, (1, 0.6, 0.5))]
NL = [area((-2.8, -1.8, 2.6), (0, 0, 0.8), 1.6, 24, (1.0, 0.25, 0.2)), area((2.2, 0.2, 3.0), (0, 0.2, 0.9), 0.6, 18, (1.0, 0.75, 0.65))]
TOP = bpy.data.objects.new("top", None); sc.collection.objects.link(TOP); bpy.data.objects["wick"].parent = TOP
def flame(n, h, r, z, col, st, al):
    pr = [(r * math.sin(math.pi * u ** 0.62) ** 0.9 * (1 - u) ** 0.25 if 0 < u < 1 else 0, h * u) for u in [k / 40 for k in range(41)]]; m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); e = nt.nodes.new("ShaderNodeEmission"); t = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader"); o_ = nt.nodes.new("ShaderNodeOutputMaterial"); lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = 0.35; mt = nt.nodes.new("ShaderNodeMath"); mt.operation = "MULTIPLY_ADD"; mt.inputs[1].default_value = -al; mt.inputs[2].default_value = al
    tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); cr = nt.nodes.new("ShaderNodeValToRGB"); nt.links.new(tc.outputs["Generated"], sp.inputs[0]); nt.links.new(sp.outputs[2], cr.inputs[0]); el = cr.color_ramp.elements; el[0].position = 0.02; el[0].color = (0.08, 0.16, 0.9, 1); el[1].position = 1.0; el[1].color = (*col, 1); q = el.new(0.22); q.color = (1.0, 0.42, 0.10, 1); q = el.new(0.5); q.color = (1.0, 0.80, 0.42, 1)
    nt.links.new(cr.outputs[0], e.inputs[0]); e.inputs[1].default_value = st; nt.links.new(lw.outputs["Facing"], mt.inputs[0]); nt.links.new(mt.outputs[0], mx.inputs[0]); nt.links.new(t.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o_.inputs[0]); m.blend_method = "BLEND"; m.shadow_method = "NONE"; o = lathe(n, pr, m, (0.014, 0, z), 48, 80); o.visible_shadow = False; return o

FL = bpy.data.objects.new("fl", None); sc.collection.objects.link(FL); FL.parent = TOP; FL.location = (0.018, 0, 1.268)
F1 = flame("f1", 0.42, 0.070, 0, (1.0, 0.46, 0.12), 2.6, 0.85); F2 = flame("f2", 0.25, 0.036, 0.045, (1.0, 0.86, 0.55), 5.0, 0.9); F1.location = (0, 0, 0); F2.location = (0, 0, 0.04); F1.parent = FL; F2.parent = FL
def pt(loc, en, col, size, sh=True): p = bpy.data.lights.new("p", "POINT"); p.color = col; p.shadow_soft_size = size; p.use_contact_shadow = sh; p.use_shadow = sh; o = bpy.data.objects.new("p", p); sc.collection.objects.link(o); o.location = loc; o["e"] = en; return o
P1 = pt((0, 0, 0.24), 34, (1.0, 0.52, 0.22), 0.014); P1.parent = FL; P2 = pt((0, 0, -0.14), 1.2, (1.0, 0.45, 0.16), 0.1, False); P2.parent = FL
WAXB = WAX.node_tree.nodes["Principled BSDF"]; WAXB.inputs["Emission Color"].default_value = (1.0, 0.36, 0.12, 1)
# wax glow falls off from the top: light travelling inside the candle
nt = WAX.node_tree; tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); mr = nt.nodes.new("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHSTEP"; mr.inputs[1].default_value = 0.75; mr.inputs[2].default_value = 1.24; pw = nt.nodes.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 1.6; GLOW = nt.nodes.new("ShaderNodeMath"); GLOW.operation = "MULTIPLY"
nt.links.new(tc.outputs["Object"], sp.inputs[0]); nt.links.new(sp.outputs[2], mr.inputs[0]); nt.links.new(mr.outputs[0], pw.inputs[0]); nt.links.new(pw.outputs[0], GLOW.inputs[0]); nt.links.new(GLOW.outputs[0], WAXB.inputs["Emission Strength"])
POOL = M("pool", (0.95, 0.72, 0.50), 0.03, coat=1.0); POOL.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1.0, 0.5, 0.2, 1); pool = lathe("pool", [(0.0, 0.0), (0.148, 0.0), (0.156, 0.003)], POOL, (0, 0, 1.200), 96); pool.parent = TOP
# the match that relights the smoke
MT = bpy.data.objects.new("mt", None); sc.collection.objects.link(MT); st = box("stick", (0.62, 0.016, 0.016), (0.33, 0, -0.05), WOOD, (0, 0.10, 0), 0.002); st.parent = MT; hd = lathe("mh", [(0, -0.02), (0.012, -0.016), (0.016, 0), (0.012, 0.016), (0, 0.02)], BLK, (0.015, 0, -0.018), 24); hd.parent = MT
MF1 = flame("mf1", 0.24, 0.042, 0, (1.0, 0.46, 0.12), 2.6, 0.85); MF2 = flame("mf2", 0.14, 0.022, 0.02, (1.0, 0.86, 0.55), 5.0, 0.9); MP = pt((0, 0, 0.1), 12, (1.0, 0.52, 0.22), 0.05)
for o in (MF1, MF2, MP): o.parent = MT
JF = flame("jf", 0.20, 0.036, 0, (1.0, 0.6, 0.25), 4.0, 0.9)
# smoke: three wandering ribbons of soft tubes
SMK = bpy.data.materials.new("smk"); SMK.use_nodes = True; n = SMK.node_tree; n.nodes.clear(); e = n.nodes.new("ShaderNodeEmission"); tr = n.nodes.new("ShaderNodeBsdfTransparent"); mx = n.nodes.new("ShaderNodeMixShader"); ou = n.nodes.new("ShaderNodeOutputMaterial"); lw = n.nodes.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = 0.5
uv = n.nodes.new("ShaderNodeTexCoord"); sx = n.nodes.new("ShaderNodeSeparateXYZ"); SR = n.nodes.new("ShaderNodeMapRange"); SR.interpolation_type = "SMOOTHSTEP"; SR.inputs[1].default_value = 1.30; SR.inputs[2].default_value = 2.55; SR.inputs[3].default_value = 0.62; SR.inputs[4].default_value = 0.0; inv = n.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1; m2 = n.nodes.new("ShaderNodeMath"); m2.operation = "MULTIPLY"; SA = n.nodes.new("ShaderNodeMath"); SA.operation = "MULTIPLY"; geo = n.nodes.new("ShaderNodeNewGeometry")
n.links.new(geo.outputs["Position"], sx.inputs[0]); n.links.new(sx.outputs[2], SR.inputs[0]); n.links.new(lw.outputs["Facing"], inv.inputs[1]); n.links.new(inv.outputs[0], m2.inputs[0]); n.links.new(SR.outputs[0], m2.inputs[1]); n.links.new(m2.outputs[0], SA.inputs[0]); n.links.new(SA.outputs[0], mx.inputs[0]); n.links.new(tr.outputs[0], mx.inputs[1]); n.links.new(e.outputs[0], mx.inputs[2]); n.links.new(mx.outputs[0], ou.inputs[0]); e.inputs[0].default_value = (0.95, 0.90, 0.88, 1); e.inputs[1].default_value = 0.8; SMK.blend_method = "BLEND"; SMK.shadow_method = "NONE"
NS = 70; SM = [tube(f"sm{k}", [(0, 0, k)] * NS, 0.011, SMK) for k in range(4)]
# dots: the wax itself, followed from pool to wick to gas to air
rng = np.random.default_rng(51); ND = 1500; OC = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float); OF = np.array([(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)])
DME = bpy.data.meshes.new("dots"); DME.from_pydata((rng.random((ND * 6, 3)) * 5 - 2.5).tolist(), [], (OF[None] + 6 * np.arange(ND)[:, None, None]).reshape(-1, 3).tolist()); DOTS = bpy.data.objects.new("dots", DME); sc.collection.objects.link(DOTS); CA = DME.color_attributes.new("dc", "FLOAT_COLOR", "POINT")
dm = bpy.data.materials.new("dm"); dm.use_nodes = True; q = dm.node_tree; q.nodes.clear(); at = q.nodes.new("ShaderNodeVertexColor"); at.layer_name = "dc"; em = q.nodes.new("ShaderNodeEmission"); o_ = q.nodes.new("ShaderNodeOutputMaterial"); q.links.new(at.outputs[0], em.inputs[0]); q.links.new(em.outputs[0], o_.inputs[0]); dm.shadow_method = "NONE"; DME.materials.append(dm)
U0, AZ, RD, SP = rng.random(ND), rng.random(ND) * 2 * np.pi, np.sqrt(rng.random(ND)), rng.uniform(0.75, 1.25, ND)
def E(x): x = min(1.0, max(0.0, x)); return x * x * x * (x * (6 * x - 15) + 10)
def EN(x): x = np.clip(x, 0, 1); return x * x * x * (x * (6 * x - 15) + 10)
def win(t, a, b, d=0.4): return E((t - a) / d) * (1 - E((t - b) / d))
T_OUT = w_("out") + 0.12; T_TOUCH = w_("smoke", 1) - 0.05; T_JUMP = w_("fire") + 0.02; T_BACK = T_JUMP + 0.36; T_H = w_("hour") - 0.15; T_END = w_("it", 3) - 0.35
print("CUES", T_OUT, T_TOUCH, T_JUMP, T_H, T_END)
def day(t): return E((t - T_OUT - 0.05) / 1.1) * (1 - E((t - T_JUMP + 0.4) / 0.9)) + E((t - T_H) / 0.6) * (1 - E((t - T_END) / 1.0))
def burn(t): return 0.62 * E((t - T_H - 0.05) / 2.9) * (1 - E((t - T_END - 0.55) / 1.3))
def lit(t): return 1.0 if t < T_OUT or t >= T_BACK else 0.0
def dots(t, dh):
    rate = 0.16; u = (U0 + t * rate * SP) % 1.0; P = np.zeros((ND, 3)); C = np.zeros((ND, 3)); R = np.full(ND, 0.0034)
    a = AZ + t * 0.6; zt = -dh
    s1 = win(t, w_("melts") - 0.1, w_("then") + 0.4); s2 = win(t, w_("drinks") - 0.3, w_("blow") - 0.3); s3 = win(t, w_("gas") - 0.6, w_("blow") - 0.25); s4 = E((t - w_("became") + 0.1) / 0.8) * (1 - E((t - TOTAL + 0.75) / 0.7))
    k = u < 0.34; q = u[k] / 0.34; r = (0.14 * RD[k] + 0.012) * (1 - EN(q)) + 0.011; P[k] = np.stack([r * np.cos(a[k]), r * np.sin(a[k]), 1.2075 + 0 * r], 1); C[k] = np.array([1.0, 0.012, 0.01]) * 1.5 * s1
    k = (u >= 0.34) & (u < 0.56); q = (u[k] - 0.34) / 0.22; P[k] = np.stack([0.0115 * np.cos(a[k] * 3) + 0.018 * q ** 2, 0.0115 * np.sin(a[k] * 3), 1.207 + 0.112 * q], 1); C[k] = np.array([1.0, 0.012, 0.01]) * 2.2 * s2
    k = (u >= 0.56) & (u < 0.80); q = (u[k] - 0.56) / 0.24; r = 0.012 + 0.050 * np.sin(np.pi * np.minimum(1, q * 1.1 + 0.05)) * RD[k]; P[k] = np.stack([0.018 + r * np.cos(a[k]), r * np.sin(a[k]), 1.315 + 0.30 * q], 1); C[k] = np.array([1.0, 0.02, 0.012]) * 2.0 * s3 * (1 - q[:, None] ** 3); R[k] = 0.0040
    if s4 > 0.01:
        k = np.arange(ND) > 300; v = (U0[k] + t * 0.15 * SP[k]) % 1.0; r = 0.03 + 1.05 * v ** 1.3 * RD[k]; P[k] = np.stack([0.018 + r * np.cos(a[k] + v * 2.2), -0.25 * v + r * 0.55 * np.sin(a[k] + v * 2.2), 1.62 + 1.25 * v ** 0.8 - 0.25 * np.sin(v * 3) * RD[k]], 1); wc = (np.arange(ND)[k] % 2)[:, None]; C[k] = (np.array([1.0, 0.93, 0.9]) * wc + np.array([1.4, 0.10, 0.08]) * (1 - wc)) * 1.7 * s4 * (np.sin(np.pi * np.clip(v, 0, 1)) ** 0.8)[:, None]; R[k] = 0.0085
    R = R * np.clip(C.sum(1) / 0.6, 0, 1); P[:, 2] += zt; V = (P[:, None, :] + OC[None] * R[:, None, None]).astype(np.float32); DME.vertices.foreach_set("co", V.ravel()); c = np.ones((ND, 6, 4), np.float32); c[..., :3] = C[:, None, :]; CA.data.foreach_set("color", c.ravel()); DME.update()
CV = np.empty(len(candle.data.vertices) * 3); candle.data.vertices.foreach_get("co", CV); CV = CV.reshape(-1, 3)
def candle_h(dh):
    z = CV[:, 2]; k = (1.12 - 0.45 - dh) / (1.12 - 0.45); V = CV.copy(); V[:, 2] = np.where(z > 1.12, z - dh, 0.45 + (z - 0.45) * k); candle.data.vertices.foreach_set("co", V.astype(np.float32).ravel()); candle.data.update(); mr.inputs[1].default_value = 0.75 - dh * 0.6; mr.inputs[2].default_value = 1.24 - dh
def smoke(t):
    a = E((t - T_OUT) / 0.5) * (1 - E((t - T_BACK - 0.0) / 0.55)); SA.inputs[1].default_value = a; SR.inputs[2].default_value = 1.32 + 1.12 * min(1.0, (t - T_OUT) / 1.5) if t > T_OUT else 2.5
    for k, o in enumerate(SM):
        o.hide_render = a < 0.01
        if a < 0.01: continue
        top = 1.32 + 1.35 * min(1.0, (t - T_OUT) / 1.5) * (1 - 0.03 * k)
        for i, p in enumerate(o.data.splines[0].points):
            z = 1.322 + (top - 1.322) * i / (NS - 1); h = z - 1.322; f = 0.5 * h ** 1.25; x = 0.028 + 0.20 * f * math.sin(4.2 * h - t * 2.6 + k * 0.5) + 0.10 * f * math.sin(9.5 * h - t * 4.1 + k * 1.7); y = 0.14 * f * math.cos(5.1 * h - t * 3.0 + k * 0.9); p.co = (x, y, z, 1); p.radius = (0.55 + 1.5 * h) * (1.0 + 0.25 * k) * (0.35 + 0.65 * abs(math.sin(3.0 * h - t * 1.9 + k)))
# ================= camera: one continuous move with soft stops =================
CAMD = bpy.data.cameras.new("c"); CAM = bpy.data.objects.new("c", CAMD); sc.collection.objects.link(CAM); sc.camera = CAM; CAMD.dof.use_dof = True
A0 = ((0.62, -4.5, 1.62), (0, 0.1, 1.05), 46, 2.0)
SHOTS = [
 (0.0, A0[0], (0.30, -3.4, 1.62), A0[1], (0, 0.05, 1.18), 46, 2.0),
 (w_("it") - 0.35, (0.10, -1.35, 1.86), (-0.12, -1.10, 1.74), (0, 0, 1.235), (0.004, 0, 1.25), 58, 2.2),
 (w_("then") - 0.35, (-0.55, -1.30, 1.50), (0.12, -1.42, 1.48), (0.012, 0, 1.42), (0.012, 0, 1.44), 58, 1.8),
 (w_("blow") - 0.30, (0.55, -2.7, 1.55), (0.25, -2.5, 1.62), (0.02, 0, 1.52), (0.02, 0, 1.66), 50, 2.0),
 (w_("touch") - 0.30, (-0.35, -2.4, 1.72), (0.0, -2.25, 1.62), (0.10, 0, 1.68), (0.05, 0, 1.48), 50, 2.0),
 (T_H - 0.25, (0.9, -4.6, 1.75), (0.45, -4.3, 1.55), (0, 0.1, 1.0), (0, 0.1, 0.9), 46, 2.4),
 (T_END - 0.1, (-0.7, -4.5, 1.5), A0[0], (0, 0.1, 1.15), A0[1], 46, 2.0)]
TR = 0.95
def pa(i, t): s = SHOTS[i]; t1 = SHOTS[i + 1][0] if i + 1 < len(SHOTS) else TOTAL; u = min(1, max(0, (t - s[0]) / (t1 - s[0]))); u = u * u * (3 - 2 * u) * 0.5 + u * 0.5; return Vector(s[1]).lerp(Vector(s[2]), u), Vector(s[3]).lerp(Vector(s[4]), u), s[5], s[6]
def shot(t):
    i = max(k for k in range(len(SHOTS)) if SHOTS[k][0] <= t); c, g, l, f = pa(i, t)
    if i and t < SHOTS[i][0] + TR: w = E((t - SHOTS[i][0]) / TR); c0, g0, l0, f0 = pa(i - 1, SHOTS[i][0] - 1e-3); c = c0.lerp(c, w) + Vector((0, 0, 0.10 * math.sin(math.pi * w))); g = g0.lerp(g, w); l = l0 + (l - l0) * w; f = f0 + (f - f0) * w
    return c + Vector((0.006 * math.sin(t * 1.1), 0, 0.005 * math.sin(t * 1.7))), g, l, f
def blur_vec(t):
    if t < 0.05 or t + 1 / FPS >= TOTAL: return (0.0, 0.0)
    c, g, l, _ = shot(t); c2, g2, l2, _ = shot(t + 1 / FPS); q = (g2 - c2).to_track_quat("-Z", "Y").to_matrix().transposed(); p = q @ (g - c2); f = l2 / 36 * 1920; z = max(0.3, -p.z); return (round(f * p.x / z, 1), round(-f * p.y / z, 1))
def pose(t):
    d = day(t); dh = burn(t); L = lit(t); nz = lambda s, k: math.sin(t * s + k) + 0.6 * math.sin(t * s * 2.3 + k * 2) + 0.4 * math.sin(t * s * 4.1 + k)
    TOP.location.z = -dh; candle_h(dh); fk = 1 + 0.05 * nz(5.0, 0)
    pre = E((t - T_OUT + 0.28) / 0.24) * (1 if t < T_OUT else 0); g = (1 - 0.85 * E((t - T_OUT + 0.12) / 0.12)) if t < T_OUT else (0.35 + 0.65 * E((t - T_BACK) / 0.5) if t >= T_BACK else 0)
    FL.rotation_euler = (0.03 * nz(3.1, 2), 0.045 * nz(2.7, 1) + 1.05 * pre, 0); FL.scale = (g * (1 + 0.03 * nz(6, 3)), g * (1 + 0.03 * nz(6, 3)), max(0.001, g * fk * (1 - 0.35 * pre)))
    for o in (F1, F2): o.hide_render = g <= 0.01
    P1.data.energy = P1["e"] * g * (1 + 0.07 * nz(7, 0)) * (1 - 0.35 * d); P2.data.energy = P2["e"] * g; GLOW.inputs[1].default_value = 0.85 * g * (1 - 0.55 * d); POOL.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.30 * g
    SUN.energy = 5.0 * d; so.hide_render = d < 0.01; aim_sun(0.62 if t < T_H - 0.4 else 0.95 - 1.55 * E((t - T_H - 0.05) / 3.2)); GOB.hide_render = d < 0.01
    for o in GOB.children: o.hide_render = d < 0.01
    for o in DL: o.data.energy = o["e"] * d; o.hide_render = d < 0.01
    for o in NL: o.data.energy = o["e"] * (1 - 0.8 * d)
    bg.inputs[0].default_value = tuple(a + (b - a) * d for a, b in zip((0.5, 0.05, 0.05), (1.0, 0.62, 0.52))) + (1,); bg.inputs[1].default_value = 0.05 + 0.30 * d
    # match enters from the right, touches the smoke, leaves
    x = 1.55 * (1 - E((t - w_("touch") + 0.35) / 1.15)) + 1.7 * E((t - T_JUMP - 0.15) / 0.8); on = w_("touch") - 0.4 < t < T_JUMP + 0.95; MT.location = (0.075 + x, -0.01, 1.70 + 0.12 * x); MT.rotation_euler = (0, 0.12 + 0.10 * math.sin(t * 2), 0)
    for o in (st, hd, MF1, MF2, MP): o.hide_render = not on
    MF1.scale = MF2.scale = (1, 1, 1 + 0.07 * nz(6, 1)); MP.data.energy = MP["e"] if on else 0; MF1.rotation_euler.y = MF2.rotation_euler.y = -0.12 + 0.35 * (0 if x > 1.5 else E(x) * 0.6)
    j = (t - T_JUMP) / (T_BACK - T_JUMP); JF.hide_render = not 0 <= j < 1
    if 0 <= j < 1: JF.location = (0.045 - 0.027 * j, 0, 1.72 - 0.44 * j ** 1.3); JF.scale = (0.8 + 0.4 * j, 0.8 + 0.4 * j, 1.2)
    smoke(t); dots(t, dh); c, g_, l, f = shot(t); CAM.location = c; v = g_ - c; CAM.rotation_euler = v.to_track_quat("-Z", "Y").to_euler(); CAMD.lens = l; CAMD.dof.focus_distance = (Vector((0.01, 0, g_.z)) - c).length; CAMD.dof.aperture_fstop = f; mac = win(t, w_("it") - 0.3, w_("blow") - 0.1, 0.8); sc.view_settings.exposure = 0.5 - 0.35 * d - 0.95 * mac
r = sc.render; r.resolution_x, r.resolution_y = 720, 1280; r.fps = FPS; r.use_persistent_data = True; sc.view_settings.view_transform = "Filmic"; sc.view_settings.look = "High Contrast"; r.engine = "BLENDER_EEVEE"; ee = sc.eevee; ee.taa_render_samples = int(os.environ.get("SMP", "5")); ee.use_gtao = True; ee.gtao_distance = 0.5; ee.gtao_factor = 1.3; ee.use_bloom = True; ee.bloom_intensity = 0.045; ee.bloom_threshold = 1.2; ee.use_ssr = os.environ.get("SSR", "0") == "1"; ee.use_ssr_halfres = True; ee.use_soft_shadows = True; ee.shadow_cube_size = "512"; ee.shadow_cascade_size = "2048"; ee.use_shadow_high_bitdepth = True
if MODE == "test":
    for tt in A[1:]: t = float(tt); pose(t); r.filepath = f"{D_}test/t_{t:05.2f}.png"; t0 = time.time(); bpy.ops.render.render(write_still=True); print("T", t, round(time.time() - t0, 2))
else:
    os.makedirs(D_ + "frames", exist_ok=True); os.makedirs(D_ + "anch", exist_ok=True)
    for fi in range(int(A[1]), int(A[2])):
        p = f"{D_}frames/f_{fi:05d}.png"
        if os.path.exists(p): continue
        pose(fi / FPS); json.dump({"v": blur_vec(fi / FPS)}, open(f"{D_}anch/a_{fi:05d}.json", "w")); r.filepath = p; bpy.ops.render.render(write_still=True)
