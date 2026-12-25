from mathutils import noise
from mathutils import Matrix
ADV = {'A': 0.806, 'B': 0.773, 'C': 0.737, 'D': 0.826, 'E': 0.673, 'F': 0.644, 'G': 0.769, 'H': 0.804, 'I': 0.35, 'J': 0.574, 'K': 0.765, 'L': 0.617, 'M': 0.954, 'N': 0.804, 'O': 0.848, 'P': 0.743, 'Q': 0.848, 'R': 0.745, 'S': 0.657, 'T': 0.654, 'U': 0.784, 'V': 0.786, 'W': 1.206, 'X': 0.762, 'Y': 0.71, 'Z': 0.687, '0': 0.692, '1': 0.418, '2': 0.608, '3': 0.614, '4': 0.712, '5': 0.619, '6': 0.661, '7': 0.645, '8': 0.678, '9': 0.661, ' ': 0.3, '%': 0.917, '+': 0.62, ',': 0.304}
CREAM = M("cream", (0.86, 0.86, 0.88), 0.2, 0.15)
OFFW = M("offw", (0.95, 0.95, 0.96), 0.18)
PINK = M("pink", (0.92, 0.47, 0.47), 0.2, 0.0, (1.0, 0.18, 0.16), 0.03)
PINKD = M("pinkd", (0.78, 0.25, 0.28), 0.28)
TYPEW = M("typew", (0.97, 0.97, 0.98), 0.16, 0.0, (1, 1, 1), 0.2)
TYPEB = M('typeb', (0.98, 0.95, 0.9), 0.3, 0.0, (1, 0.94, 0.86), 0.55)
TYPER = M("typer", (0.7, 0.01, 0.018), 0.16, 0.0, (0.9, 0.01, 0.02), 0.15)
TYPEK = M("typek", (0.95, 0.95, 0.96), 0.2, 0.0, (1, 1, 1), 0.12)
FIRE = M("fire", (1.0, 0.75, 0.3), 0.3, 0.0, (1.0, 0.62, 0.18), 7.0)
SPARKM = M("sparkm", (1.0, 0.3, 0.3), 0.3, 0.0, (1.0, 0.12, 0.12), 10.0)
LITC = M("litc", (0.85, 0.01, 0.02), 0.18, 0.0, (1.0, 0.015, 0.03), 1.1)
AMBER = M("amber", (1.0, 0.72, 0.3), 0.02, 0.0, (1.0, 0.5, 0.1), 0.6, alpha=0.3)
BRASS = M("brass", (0.82, 0.82, 0.85), 0.16, 1.0)
ORNG = M("orng", (0.75, 0.01, 0.02), 0.2, 0.0, (1.0, 0.02, 0.03), 0.5)
CASEK = M("casek", (0.03, 0.03, 0.04), 0.18)
RGB1 = M("rgb1", (0.1, 0.5, 1.0), 0.3, 0.0, (0.03, 0.35, 1.0), 2.0)
RGB2 = M("rgb2", (0.3, 0.9, 1.0), 0.3, 0.0, (0.1, 0.8, 1.0), 1.6)
NEUR = M("neur", (0.75, 0.02, 0.03), 0.2, 0.0, (1.0, 0.03, 0.04), 0.9)
FLOORB = FLOOR.node_tree.nodes["Principled BSDF"]
# ---- seamless studio cove (lathe): flat floor that curves up into the wall ----
prof = [(12.0 + 0.5 * k, 0.002) for k in range(9)] + [(16 + 6 * math.sin(math.radians(a)), 6 - 6 * math.cos(math.radians(a))) for a in range(6, 91, 6)] + [(22, 30)]
vs, fs = [], []; NS = 96
for r_, z_ in prof:
    for j in range(NS): a = 2 * math.pi * j / NS; vs.append((r_ * math.cos(a), r_ * math.sin(a), z_))
for i in range(len(prof) - 1):
    for j in range(NS): j2 = (j + 1) % NS; fs.append((i * NS + j, i * NS + j2, (i + 1) * NS + j2, (i + 1) * NS + j))
COVEM = FLOOR.copy(); COVEM.name = "covem"; COVEM.shadow_method = "NONE"; COVEB = COVEM.node_tree.nodes["Principled BSDF"]
mesh_obj("cove", vs, fs, COVEM)
PEDM = M("pedm", (0.012, 0.012, 0.014), 0.12, 0.3); RIM = M("rim", (1, 0.1, 0.1), 0.3, 0.0, (1.0, 0.012, 0.03), 1.7)
bpy.ops.object.light_add(type="AREA"); KEY = bpy.context.object; KEY.data.size = 3.2; KEY.data.color = (1.0, 0.97, 0.95); KEY.data.use_shadow = False
SILV = M("silv", (0.86, 0.86, 0.89), 0.14, 1.0); GLS = M("gls", (0.9, 0.94, 1.0), 0.03, 0.0, (0.8, 0.85, 1.0), 0.05, alpha=0.24)
# world used for reflections: soft white studio strips over dark red, so silver and glass have something to reflect
nt = W_.node_tree; tc = nt.nodes.new("ShaderNodeTexCoord"); sx = nt.nodes.new("ShaderNodeSeparateXYZ"); rp = nt.nodes.new("ShaderNodeValToRGB"); mr = nt.nodes.new("ShaderNodeMapRange")
mr.inputs[1].default_value = -1; nt.links.new(tc.outputs["Generated"], sx.inputs[0]); nt.links.new(sx.outputs[2], mr.inputs[0]); nt.links.new(mr.outputs[0], rp.inputs[0]); nt.links.new(rp.outputs[0], bg.inputs[0])
cr = rp.color_ramp; cr.elements[0].position = 0.0; cr.elements[0].color = (0.05, 0.004, 0.006, 1); cr.elements[1].position = 1.0; cr.elements[1].color = (0.9, 0.9, 0.95, 1)
for ps, c_ in ((0.47, (0.16, 0.01, 0.015, 1)), (0.56, (0.3, 0.03, 0.035, 1)), (0.61, (1.5, 1.45, 1.45, 1)), (0.7, (1.5, 1.45, 1.45, 1)), (0.76, (0.25, 0.06, 0.07, 1))): e = cr.elements.new(ps); e.color = c_
# floor / wall gradient by height
GRADS = []
for m_ in (FLOOR, COVEM):
    n_ = m_.node_tree; b_ = n_.nodes["Principled BSDF"]; ge = n_.nodes.new("ShaderNodeNewGeometry"); sp_ = n_.nodes.new("ShaderNodeSeparateXYZ"); mp = n_.nodes.new("ShaderNodeMapRange"); mx = n_.nodes.new("ShaderNodeMixRGB")
    mp.interpolation_type = "SMOOTHSTEP"; mp.inputs[1].default_value = 0.0; mp.inputs[2].default_value = 9.0
    n_.links.new(ge.outputs["Position"], sp_.inputs[0]); n_.links.new(sp_.outputs[2], mp.inputs[0]); n_.links.new(mp.outputs[0], mx.inputs[0])
    n_.links.new(mx.outputs[0], b_.inputs["Base Color"]); n_.links.new(mx.outputs[0], b_.inputs["Emission Color"]); b_.inputs["Emission Strength"].default_value = 0.25; b_.inputs["Roughness"].default_value = 0.45; b_.inputs["Specular IOR Level"].default_value = 0.05; GRADS.append(mx)
def dup(src, parent, loc, mat=None, rot=(0, 0, 0), s=1.0):
    o = src.copy(); bpy.context.collection.objects.link(o); o.parent = parent; o.location = loc; o.rotation_euler = rot; o.scale = (s, s, s)
    if mat:
        o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = mat
    return o
def omat(o, m):
    if o.material_slots[0].material != m: o.material_slots[0].material = m
FONT = bpy.data.fonts.load("/home/claude/red/type.ttf")
def glyph(ch, size, mat, ext, parent):
    size = size * 0.625 / KADV
    bpy.ops.object.text_add(location=(0, 0, 0)); o = bpy.context.object; d = o.data
    d.body = ch; d.size = size; d.extrude = ext; d.bevel_depth = size * 0.018; d.bevel_resolution = 2; d.align_x = "CENTER"; d.font = FONT; d.resolution_u = 8
    d.materials.append(mat); o.parent = parent; o.rotation_euler = (math.pi / 2, 0, 0); return o
def _w(txt):
    bpy.ops.object.text_add(); o = bpy.context.object; o.data.body = txt; o.data.font = FONT; bpy.context.view_layer.update(); w = o.dimensions.x; bpy.data.objects.remove(o); return w
KADV = (_w("HHHHH") - _w("HHHH")) / ADV["H"]; print("KADV", KADV)
class Type3D:
    """extruded word; every letter is its own object so letters can drop in one after another"""
    def __init__(s, name, txt, parent, loc, size, mat, ext=None, track=0.0):
        s.r = root(name); s.r.parent = parent; s.r.location = loc; s.ch = []; s.size = size
        ext = ext if ext is not None else size * 0.13
        w = [ADV[c] * size * 0.638 + track for c in txt]; x = -sum(w) / 2
        for c, a in zip(txt, w):
            if c != " ": s.ch.append((glyph(c, size, mat, ext, s.r), x + a / 2))
            x += a
    def show(s, t, t0, t1=99, fall=1.6, st=0.05, instant=False):
        for k, (o, x) in enumerate(s.ch):
            u = (t - t0 - k * st) / 0.55
            if instant: u = 9
            v = (t - t1 - k * 0.02) / 0.22
            hd = u <= 0 or v >= 1; o.hide_render = hd
            if hd: continue
            if u < 0.5: z = fall * (1 - (u / 0.5) ** 2); q = 1.12
            elif u < 0.8: q_ = (u - 0.5) / 0.3; z = fall * 0.10 * 4 * q_ * (1 - q_); q = 0.86 + 0.14 * q_
            elif u < 1.0: q_ = (u - 0.8) / 0.2; z = fall * 0.02 * 4 * q_ * (1 - q_); q = 1.0
            else: z = 0; q = 1.0
            e = 1 - max(0, v) ** 2
            o.location = (x, 0, z); o.scale = (e / math.sqrt(q) , e * q, e)
def pedestal(name, parent, r=1.05, h=0.32, loc=(0, 0, 0), mat=None):
    c = cyl(name, r, h, (loc[0], loc[1], loc[2] + h / 2), SILV if mat else PEDM, parent, verts=96); ring(name + 'rm', r + 0.004, 0.014, (loc[0], loc[1], loc[2] + (h - 0.06 if not mat else 0.03)), RIM, parent)
    m = c.modifiers.new("b", "BEVEL"); m.width = 0.045; m.segments = 4; m.limit_method = "ANGLE"; c.data.use_auto_smooth = True
    return c
# ---- brain: folded surface from noise zero-crossings (gyri / sulci), split hemispheres, cerebellum, stem ----
def brain_mesh():
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=7, radius=1.0)
    for v in bm.verts:
        p = v.co.normalized(); sd = 1 if p.x >= 0 else -1
        q = Vector((abs(p.x) * 1.0, p.y * 1.15, p.z)) * 2.5 + Vector((sd * 7.3, 1.7, 3.1))
        wv = noise.noise_vector(q * 0.8) * 0.55; n = noise.noise(q + wv); n2 = noise.noise(q * 1.7 + wv * 1.5 + Vector((9, 4, 2)))
        groove = math.exp(-(n / 0.085) ** 2) * 0.115 + math.exp(-(n2 / 0.07) ** 2) * 0.05
        mid = math.exp(-(p.x / 0.05) ** 2) * 0.2 * max(0.0, min(1.0, p.z * 2 + 0.7))
        r = 1.0 + 0.03 * noise.noise(q * 0.5) - groove - mid
        x, y, z = p.x * r * 0.74, p.y * r * 1.0, p.z * r * 0.78
        if z < -0.28: z = -0.28 + (z + 0.28) * 0.42
        # temporal lobes bulge low on the sides
        x *= 1 + 0.12 * math.exp(-((p.z + 0.25) / 0.25) ** 2) * math.exp(-((p.y + 0.1) / 0.5) ** 2)
        v.co = (x, y, z)
    me = bpy.data.meshes.new("brain"); bm.to_mesh(me); bm.free()
    for f in me.polygons: f.use_smooth = True
    me.materials.append(PINK); return me
BRM = brain_mesh()
def brain(name, parent, loc, s, rz):
    r = root(name); r.parent = parent; r.location = loc; r.rotation_euler = (0, 0, rz); r.scale = (s, s, s)
    o = bpy.data.objects.new(name + "m", BRM); bpy.context.collection.objects.link(o); o.parent = r
    for k in range(7):
        c = ring(f"{name}cb{k}", 0.30 - 0.035 * abs(k - 3), 0.045, (0, 0.62, -0.40 - 0.05 * (k - 3)), PINKD, r); c.scale = (1.15, 0.8, 1)
    sph(name + "cbc", 0.27, (0, 0.62, -0.4), PINKD, r)
    st = cyl(name + "st", 0.12, 0.5, (0, 0.32, -0.55), PINKD, r, (0.35, 0, 0), 24)
    return r

ZD = {"bulb": -90, "cubes": -18, "tunnel": 54, "clock": 126, "pc": 198}
def Z(k): return root("z_" + k, zone_at(ZD[k]), math.radians(ZD[k] + 90))
# ================= CEN: the brain on a cream pedestal, giant "20" =================
CEN = root("centre")
pedestal("ped", CEN, 1.0, 0.34); pedestal("ped2", CEN, 0.72, 0.2, (0, 0, 0.34), OFFW)
BR0 = brain("br0", CEN, (0, 0, 1.12), 0.72, math.radians(62))
T20 = Type3D("t20", "20", CEN, (0, 0.75, 1.8), 1.75, TYPEW)
TWA = Type3D("twa", "WATTS", CEN, (0, -1.2, 0.02), 0.66, TYPEK)
TAL = Type3D("tal", "ALWAYS", CEN, (0, 0.7, 1.95), 0.72, TYPEW)
TON = Type3D("ton", "ON", CEN, (0, -1.3, 0.02), 0.95, ORNG)
random.seed(5); SPK = []
for k in range(34):
    a, b_ = random.uniform(0, 2 * math.pi), random.uniform(-0.1, 1.3)
    SPK.append((sph(f"sp{k}", 0.022, (0.76 * math.cos(a) * math.cos(b_), 1.02 * math.sin(a) * math.cos(b_), 0.8 * math.sin(b_)), SPARKM, BR0), random.uniform(0, 6.28), random.uniform(3, 7)))
# ================= bulb =================
Z1 = Z("bulb"); pedestal("bp", Z1, 0.95, 0.34)
BU = root("bu"); BU.parent = Z1; BU.location = (0, 0, 0.34)
GOLDB = M("goldb", (0.95, 0.66, 0.28), 0.2, 1.0)
cyl("bbase", 0.2, 0.34, (0, 0, 0.17), GOLDB, BU, verts=48)
for k in range(5): ring(f"bth{k}", 0.205, 0.022, (0, 0, 0.06 + 0.065 * k), GOLDB, BU, (0.06, 0, 0))
gp = [(0.19, 0.34), (0.2, 0.42), (0.27, 0.56), (0.4, 0.74), (0.5, 0.95), (0.52, 1.1), (0.48, 1.28), (0.37, 1.44), (0.2, 1.54), (0.0, 1.57)]
gv, gf = [], []
for r_, z_ in gp:
    for j in range(48): a = 2 * math.pi * j / 48; gv.append((r_ * math.cos(a), r_ * math.sin(a), z_))
for i in range(len(gp) - 1):
    for j in range(48): j2 = (j + 1) % 48; gf.append((i * 48 + j, i * 48 + j2, (i + 1) * 48 + j2, (i + 1) * 48 + j))
gl = mesh_obj("bglass", gv, gf, AMBER, BU); sb = gl.modifiers.new("s", "SUBSURF"); sb.levels = 1; sb.render_levels = 1
for sx in (-1, 1): cyl(f"bw{sx}", 0.012, 0.6, (sx * 0.1, 0, 0.62), BRASS, BU, (0, sx * 0.12, 0), 8)
FIL = tube_path("fil", [Vector((-0.14 + 0.28 * k / 60, 0.04 * math.cos(k * 0.9), 0.93 + 0.05 * math.sin(k * 0.9) + 0.1 * math.sin(math.pi * k / 60))) for k in range(61)], 0.013, FIRE, BU)
bpy.ops.object.light_add(type="POINT"); BL = bpy.context.object; BL.data.color = (1.0, 0.6, 0.25); BL.data.shadow_soft_size = 0.3; BL.data.use_shadow = False; BL.parent = BU; BL.location = (0, 0, 1.0)
RAYS = []
for k in range(14):   # radial burst behind the bulb
    a = 2 * math.pi * k / 14; o = box(f"ray{k}", (0.06, 0.06, 0.24), (0, 0, 0), OFFW, Z1, 0.03); RAYS.append((o, a))
T60 = Type3D("t60", "60 W", Z1, (0, 0.4, 2.4), 0.9, TYPEW)
TOB = Type3D("tob", "OLD BULB", Z1, (0, -1.2, 0.02), 0.46, TYPEK)
# ================= cubes: 100 blocks, 2 light up (weight), then 20 (energy) =================
Z2 = Z("cubes"); cb = box("cbsrc", (0.17, 0.17, 0.17), (0, 0, -50), CREAM, None, 0.03); random.seed(8)
CUBES = []
for i in range(10):
    for j in range(10):
        k = j * 10 + i; o = dup(cb, Z2, (0, 0, 0), CREAM)
        CUBES.append((o, Vector((-0.855 + 0.19 * i, 0, 0.12 + 0.19 * j)), Vector((random.uniform(-3, 3), random.uniform(-3, 2), random.uniform(1, 5))), random.uniform(0, 0.35)))
ORDER = list(range(100)); LIT = [44, 55, 45, 54, 34, 65, 46, 53, 35, 64, 43, 56, 33, 66, 36, 63, 24, 75, 25, 74]
T2 = Type3D("t2", "2%", Z2, (0, 0.1, 2.08), 1.2, TYPEW)
T20P = Type3D("t20p", "20%", Z2, (0, 0.1, 2.08), 1.2, TYPEW)
TWE = Type3D("twe", "OF YOUR WEIGHT", Z2, (0, -1.1, 0.02), 0.265, TYPEK, track=0.004)
TEN = Type3D("ten", "OF YOUR ENERGY", Z2, (0, -1.1, 0.02), 0.265, TYPEK, track=0.004)
# ================= tunnel of tiles with nerve cells =================
Z3 = Z("tunnel"); tl = box("tlsrc", (0.56, 0.6, 0.09), (0, 0, -50), CREAM, None, 0.035); TILES = []
for i in range(14):
    for j in range(16):
        a = 2 * math.pi * (j + 0.5 * (i % 2)) / 16; R_ = 1.62
        o = dup(tl, Z3, (R_ * math.cos(a), -3.4 + 0.68 * i, 1.72 + R_ * math.sin(a)), CREAM, (0, -a + math.pi / 2, 0)); TILES.append((o, i, j))
def neuron(name, parent, loc, s, seed):
    s = 0.6; d_ = math.hypot(loc[0], loc[2] - 1.72); q0 = min(1.0, 1.08 / d_); loc = (loc[0] * q0, loc[1], 1.72 + (loc[2] - 1.72) * q0)
    r = root(name); r.parent = parent; r.location = loc; r.scale = (s, s, s); rn = random.Random(seed)
    sph(name + "s", 0.13, (0, 0, 0), NEUR, r); sph(name + "c", 0.07, (0, -0.09, 0), FIRE, r)
    for k in range(9):
        d = Vector((rn.gauss(0, 1), rn.gauss(0, 1), rn.gauss(0, 1))).normalized(); p = Vector((0, 0, 0)); pts = [p.copy()]
        for m in range(7): d = (d + 0.35 * Vector((rn.gauss(0, 1), rn.gauss(0, 1), rn.gauss(0, 1)))).normalized(); p = p + d * 0.085; pts.append(p.copy())
        tp = tube_path(f"{name}d{k}", pts, 0.028, NEUR, r)
        for m, q_ in enumerate(tp.data.splines[0].points): q_.radius = 1.25 - 0.14 * m
        sph(f"{name}e{k}", 0.028, tuple(pts[-1]), FIRE, r)
    return r
NEU = [neuron(f"nu{k}", Z3, l_, s_, 20 + k) for k, (l_, s_) in enumerate((((-0.75, -0.6, 2.35), 0.85), ((0.8, 0.5, 1.0), 0.8), ((-0.7, 1.7, 1.05), 0.9), ((0.85, 2.7, 2.45), 0.9), ((-0.95, 4.2, 2.5), 0.9), ((0.95, 5.0, 1.0), 0.9)))]
T86 = Type3D("t86", "86", Z3, (0, 7.2, 1.72), 1.85, TYPEB)
TBI = Type3D("tbi", "BILLION", Z3, (0, 7.0, 1.08), 0.62, TYPEK)
# ================= stopwatch and a counter =================
Z4 = Z("clock"); pedestal("cp", Z4, 0.95, 0.3)
SW = root("sw"); SW.parent = Z4; SW.location = (0, 0, 1.12)
o = cyl("swb", 0.74, 0.24, (0, 0, 0), SILV, SW, (math.pi / 2, 0, 0), 96); m_ = o.modifiers.new("b", "BEVEL"); m_.width = 0.06; m_.segments = 4; m_.limit_method = "ANGLE"; o.data.use_auto_smooth = True
cyl("swf", 0.62, 0.03, (0, -0.125, 0), OFFW, SW, (math.pi / 2, 0, 0), 96)
for k in range(60):
    a = 2 * math.pi * k / 60; big = k % 5 == 0
    box(f"swt{k}", (0.022 if big else 0.009, 0.012, 0.1 if big else 0.045), (0.54 * math.sin(a), -0.146, 0.54 * math.cos(a)), CASEK, SW, 0, (0, a, 0))
HANDP = root("handp"); HANDP.parent = SW; HANDP.location = (0, -0.17, 0); box("swh", (0.03, 0.015, 0.62), (0, 0, 0.18), ORNG, HANDP, 0.008); cyl("swc", 0.05, 0.03, (0, 0, 0), ORNG, HANDP, (math.pi / 2, 0, 0), 24)
cyl("swk", 0.1, 0.16, (0, 0, 0.83), BRASS, SW, verts=32); ring("swr", 0.14, 0.03, (0, 0, 1.0), BRASS, SW, (math.pi / 2, 0, 0))
for sx in (-1, 1): cyl(f"swk{sx}", 0.055, 0.14, (sx * 0.56, 0, 0.6), BRASS, SW, (0, sx * 0.75, 0), 24)
CNT = glyph("0", 0.82, TYPEW, 0.1, Z4); CNT.location = (0, 0.35, 2.4)
TYE = Type3D("tye", "YEARS", Z4, (0, -1.2, 0.02), 0.64, ORNG)
# ================= gaming PC next to the brain =================
Z5 = Z("pc"); pedestal("pp", Z5, 0.98, 0.26, (-0.22, 0.25, 0))
PC = root("pcr"); PC.parent = Z5; PC.location = (-0.22, 0.25, 0.26)
PC.scale = (1.1, 1.1, 1.1); box("pcb", (0.82, 1.0, 1.42), (0, 0, 0.73), CASEK, PC, 0.05); box("pcf", (0.7, 0.02, 1.3), (0, -0.505, 0.73), DSTEEL, PC, 0.03)
FANS = []
for k in range(3):
    zf = 0.31 + 0.42 * k; ring(f"fr{k}", 0.18, 0.02, (0, -0.53, zf), (RGB1, RGB2, RGB1)[k], PC, (math.pi / 2, 0, 0))
    f = root(f"fan{k}"); f.parent = PC; f.location = (0, -0.53, zf); cyl(f"fh{k}", 0.05, 0.04, (0, 0, 0), OFFW, f, (math.pi / 2, 0, 0), 20); FANS.append(f)
    for j in range(7):
        a = 2 * math.pi * j / 7; box(f"fb{k}{j}", (0.055, 0.012, 0.11), (0.105 * math.sin(a), 0, 0.105 * math.cos(a)), OFFW, f, 0.004, (0.3, a, 0))
box("pcs", (0.02, 0.8, 0.05), (0.415, 0, 1.2), RGB2, PC, 0.01)
SM = root("sm"); SM.parent = Z5; SM.location = (0.76, -0.92, 0); pedestal("smp", SM, 0.42, 0.42, (0, 0, 0), OFFW)
BR5 = brain("br5", SM, (0, 0, 0.72), 0.36, math.radians(60))
T500 = Type3D("t500", "500 W", Z5, (-0.1, 0.6, 1.98), 0.95, TYPEW)
T20W = Type3D("t20w", "20 W", SM, (0, -0.55, 0.02), 0.36, TYPEK)
