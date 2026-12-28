# look test: a real set (arch niche, stone table, candle, props) with one motivated key light
import bpy, bmesh, math, sys, random, time
from mathutils import Vector
A = sys.argv[sys.argv.index("--") + 1:]; ENG, STATE, SAMP, OUT = A[0], A[1], int(A[2]), A[3]; CAMK = A[4] if len(A) > 4 else "wide"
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
TZ = 0.0; lathe("table", rounded(1.55, 0.13, 0.05), STONE, (0, 0.05, TZ - 0.13), 160)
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
# --- lights: state day (sun through a window) / night (candle only) ---
sc.world = bpy.data.worlds.new("w"); sc.world.use_nodes = True; bg = sc.world.node_tree.nodes["Background"]
def area(loc, tgt, size, en, col): d = bpy.data.lights.new("a", "AREA"); d.size = size; d.energy = en; d.color = col; o = bpy.data.objects.new("a", d); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); d.use_contact_shadow = True; return o
if STATE == "day":
    bg.inputs[0].default_value = (1.0, 0.62, 0.52, 1); bg.inputs[1].default_value = 0.35; s = bpy.data.lights.new("s", "SUN"); s.energy = 6.5; s.angle = math.radians(1.6); s.color = (1.0, 0.86, 0.70); so = bpy.data.objects.new("s", s); sc.collection.objects.link(so); so.rotation_euler = Vector((0.62, 0.95, -0.72)).to_track_quat("-Z", "Y").to_euler()
    d = Vector((0.62, 0.95, -0.72)).normalized(); cen = Vector((-0.1, 0.4, 1.35)) - d * 5; q = d.to_track_quat("-Z", "Y").to_euler()
    R = q.to_matrix()
    def gob(x, y, w, h): o = box("gob", (w, h, 0.02), cen + R @ Vector((x, y, 0)), BLK, q); o.visible_camera = False
    for x in (-0.02, 1.05, -1.09): gob(x, 0, 0.085, 6)
    for y in (0.0, 1.15, -1.15): gob(0, y, 6, 0.085)
    gob(-3.9, 0, 5, 8); gob(4.3, 0, 5, 8)
    area((-2.6, -3.0, 3.4), (0, 0, 0.8), 3.0, 60, (1, 0.78, 0.7)); area((2.8, -1.6, 2.2), (0, 0.2, 0.9), 1.6, 28, (1, 0.6, 0.5))
else:
    bg.inputs[0].default_value = (0.5, 0.05, 0.05, 1); bg.inputs[1].default_value = 0.05; area((-2.8, -1.8, 2.6), (0, 0, 0.8), 1.6, 16, (1.0, 0.25, 0.2)); area((2.2, 0.2, 3.0), (0, 0.2, 0.9), 0.6, 14, (1.0, 0.75, 0.65))
    # flame: layered teardrop
    def flame(n, h, r, z, col, st, al):
        pr = [(r * math.sin(math.pi * u ** 0.62) ** 0.9 * (1 - u) ** 0.25 if 0 < u < 1 else 0, h * u) for u in [k / 40 for k in range(41)]]; m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); e = nt.nodes.new("ShaderNodeEmission"); t = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader"); o_ = nt.nodes.new("ShaderNodeOutputMaterial"); lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = 0.35; mt = nt.nodes.new("ShaderNodeMath"); mt.operation = "MULTIPLY_ADD"; mt.inputs[1].default_value = -al; mt.inputs[2].default_value = al
        tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); cr = nt.nodes.new("ShaderNodeValToRGB"); nt.links.new(tc.outputs["Generated"], sp.inputs[0]); nt.links.new(sp.outputs[2], cr.inputs[0]); el = cr.color_ramp.elements; el[0].position = 0.02; el[0].color = (0.08, 0.16, 0.9, 1); el[1].position = 1.0; el[1].color = (*col, 1); q = el.new(0.22); q.color = (1.0, 0.42, 0.10, 1); q = el.new(0.5); q.color = (1.0, 0.80, 0.42, 1)
        nt.links.new(cr.outputs[0], e.inputs[0]); e.inputs[1].default_value = st; nt.links.new(lw.outputs["Facing"], mt.inputs[0]); nt.links.new(mt.outputs[0], mx.inputs[0]); nt.links.new(t.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o_.inputs[0]); m.blend_method = "BLEND"; m.shadow_method = "NONE"; o = lathe(n, pr, m, (0.014, 0, z), 48, 80); o.visible_shadow = False; return o
    flame("f1", 0.44, 0.072, 1.262, (1.0, 0.50, 0.14), 7, 0.95); flame("f2", 0.27, 0.040, 1.300, (1.0, 0.85, 0.55), 14, 0.9)
    p = bpy.data.lights.new("p", "POINT"); p.energy = 34; p.color = (1.0, 0.52, 0.22); p.shadow_soft_size = 0.05; po = bpy.data.objects.new("p", p); sc.collection.objects.link(po); po.location = (0.014, 0, 1.50); p.use_contact_shadow = True
    p2 = bpy.data.lights.new("p2", "POINT"); p2.energy = 1.2; p2.color = (1.0, 0.45, 0.16); p2.shadow_soft_size = 0.1; po = bpy.data.objects.new("p2", p2); sc.collection.objects.link(po); po.location = (0, 0, 1.12); p2.use_shadow = False
cam = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", cam); sc.collection.objects.link(co); sc.camera = co
loc, tg, ln, fs_ = {"wide": ((0.85, -4.7, 1.55), (0, 0.1, 0.98), 46, 2.0), "macro": ((0.42, -1.55, 1.62), (0.01, 0, 1.34), 62, 1.6)}[CAMK]
co.location = loc; dv = Vector(tg) - Vector(loc); co.rotation_euler = dv.to_track_quat("-Z", "Y").to_euler(); cam.lens = ln; cam.dof.use_dof = True; cam.dof.focus_distance = dv.length; cam.dof.aperture_fstop = fs_
r = sc.render; r.resolution_x, r.resolution_y = 720, 1280; r.filepath = OUT; sc.view_settings.view_transform = "Filmic"; sc.view_settings.look = "High Contrast"; sc.view_settings.exposure = 0.35 if STATE == "day" else 0.5
if ENG == "E":
    r.engine = "BLENDER_EEVEE"; ee = sc.eevee; ee.taa_render_samples = SAMP; ee.use_gtao = True; ee.gtao_distance = 0.5; ee.gtao_factor = 1.3; ee.use_bloom = True; ee.bloom_intensity = 0.05; ee.bloom_threshold = 1.2; ee.use_ssr = True; ee.use_ssr_refraction = True; ee.use_soft_shadows = True; ee.shadow_cube_size = "1024"; ee.shadow_cascade_size = "2048"; ee.use_shadow_high_bitdepth = True
else:
    r.engine = "CYCLES"; cy = sc.cycles; cy.samples = SAMP; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.05; cy.max_bounces = 5; cy.diffuse_bounces = 3; cy.glossy_bounces = 3; cy.caustics_reflective = False; cy.caustics_refractive = False; cy.sample_clamp_indirect = 4; cy.use_denoising = len(A) > 5 and A[5] == "dn"
t0 = time.time(); bpy.ops.render.render(write_still=True); print("TT", ENG, STATE, CAMK, SAMP, round(time.time() - t0, 1))
