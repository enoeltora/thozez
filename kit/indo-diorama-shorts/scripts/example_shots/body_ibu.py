random.seed(13)
FLOOR.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.15, 0.065, 0.05, 1); bg.inputs[0].default_value = (0.045, 0.02, 0.017, 1)
TOTAL = 24.6
bpy.ops.mesh.primitive_plane_add(size=120, location=(0, 0, 0)); link(bpy.context.object, None, FLOOR)
RING = 5.6
def zone_at(deg, r=RING): a = math.radians(deg); return Vector((r * math.cos(a), r * math.sin(a), 0))
bpy.ops.object.light_add(type="SUN"); SUNL = bpy.context.object; SUNL.data.energy = 2.2; SUNL.data.angle = math.radians(10)
SUNL.data.color = (1.0, 0.93, 0.84); SUNL.rotation_euler = (math.radians(48), 0, math.radians(-30))
for deg, col, en in ((-60, (1, 0.86, 0.74), 780), (60, (0.88, 0.92, 1.0), 560), (180, (1, 0.82, 0.7), 560), (-120, (0.9, 0.92, 1.0), 480)):
    bpy.ops.object.light_add(type="AREA"); L = bpy.context.object; L.data.size = 9; L.data.energy = en; L.data.color = col
    p = zone_at(deg, 14); L.location = (p.x, p.y, 9); d = Vector((0, 0, 1.0)) - L.location; L.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
def slab(name, parent, w=4.0, d=3.0, h=0.12, r=0.3):
    o = rrect_prism(name, w, d, h, r, ZSLAB, parent); o.rotation_euler = (math.pi / 2, 0, 0); o.location = (0, 0, h / 2)
    box(name + "rim", (w - 0.2, 0.04, 0.02), (0, -d / 2 + 0.02, h), REDG, parent)
def piv(name, parent, loc):
    p = root(name); p.parent = parent; p.location = loc; return p
def tube_path(name, pts, rad, mat, parent=None, res=6):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = rad; cu.bevel_resolution = res; cu.use_fill_caps = True
    sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts): sp.points[i].co = (*p, 1)
    o = bpy.data.objects.new(name, cu); bpy.context.collection.objects.link(o); cu.materials.append(mat)
    if parent: o.parent = parent
    return o
def torus(name, R, r, loc, mat, parent=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, location=loc, rotation=rot, major_segments=48, minor_segments=10)
    o = bpy.context.object; o.name = name; bpy.ops.object.shade_smooth(); return link(o, parent, mat)
def zw(Zr, local): return Zr.matrix_world @ Vector(local)
def hide(o, h):
    o.hide_render = h
    for ch in o.children_recursive: ch.hide_render = h
def popscale(o, g, base=(1, 1, 1)):
    g = max(g, 0.0); o.scale = (base[0] * max(g, 0.001), base[1] * max(g, 0.001), base[2] * max(g, 0.001)); hide(o, g < 0.01)
def emis(mat, v): mat.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = v
ANCH = {}

# ---------------- "Selmu di tubuh ibumu" (#13): glass peg-doll mother + child, womb with placenta path, 59 women (37 lit), brain ----------------
from mathutils import noise
SKIN = M("skin", (0.66, 0.40, 0.28), 0.5); HAIR = M("hair", (0.02, 0.014, 0.012), 0.45)
HIJ = M("hij", (0.72, 0.16, 0.22), 0.55); HIJ2 = M("hij2", (0.60, 0.11, 0.17), 0.55)
GMOM = M("gmom", (1.0, 0.55, 0.55), 0.08, 0.0, (0.5, 0.12, 0.12), 0.25, alpha=0.30); GKID = M("gkid", (0.45, 0.7, 1.0), 0.08, 0.0, (0.08, 0.2, 0.45), 0.25, alpha=0.32)
VEIN = M("vein", (0.75, 0.05, 0.07), 0.3, 0.0, (0.8, 0.04, 0.06), 0.6); HEART = M("heart", (0.85, 0.05, 0.08), 0.3, 0.0, (1.0, 0.05, 0.08), 1.2)
GCELL = M("gcell", (1.0, 0.7, 0.2), 0.3, 0.0, (1.0, 0.45, 0.06), 4.5); BCELL = M("bcell", (0.3, 0.7, 1.0), 0.3, 0.0, (0.2, 0.6, 1.0), 6.0)
WOMB = M("womb", (1.0, 0.45, 0.45), 0.1, 0.0, (0.5, 0.1, 0.1), 0.3, alpha=0.22); PLAC = M("plac", (0.50, 0.05, 0.07), 0.45); CORD = M("cord", (0.9, 0.62, 0.6), 0.35)
BRAINM = M("brainm", (0.80, 0.42, 0.42), 0.4); PINKC = M("pinkc", (0.95, 0.55, 0.6), 0.5); CREAM = M("cream", (0.95, 0.88, 0.8), 0.5); FLAME = M("flame", (1.0, 0.7, 0.2), 0.3, 0.0, (1.0, 0.55, 0.1), 14.0)
STAND = M("stand", (0.12, 0.12, 0.13), 0.4, 0.9); DIM = M("dim", (0.42, 0.33, 0.31), 0.6)
def lathe(name, prof, mat, parent=None, seg=48):
    vs = []; fs = []
    for r, z in prof:
        for k in range(seg): a = 2 * math.pi * k / seg; vs.append((r * math.cos(a), r * math.sin(a), z))
    for i in range(len(prof) - 1):
        for k in range(seg): fs.append((i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k))
    fs += [tuple(range(seg))[::-1], tuple(range((len(prof) - 1) * seg, len(prof) * seg))]
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    for p in me.polygons: p.use_smooth = len(p.vertices) == 4
    return link(o, parent, mat)
_ICO = {}
def ico(name, r, mat, parent=None):
    if mat.name not in _ICO:
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0); me = bpy.data.meshes.new("ico" + mat.name); bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth = True
        me.materials.append(mat); _ICO[mat.name] = me
    o = bpy.data.objects.new(name, _ICO[mat.name]); bpy.context.collection.objects.link(o); o.scale = (r, r, r); o.parent = parent; return o
def along(P, u):   # point on a polyline at 0..1 of its length
    d = [0.0]
    for a, b in zip(P, P[1:]): d.append(d[-1] + (Vector(b) - Vector(a)).length)
    s = (u % 1.0) * d[-1]
    for i in range(len(P) - 1):
        if s <= d[i + 1]: return Vector(P[i]).lerp(Vector(P[i + 1]), (s - d[i]) / max(d[i + 1] - d[i], 1e-6))
    return Vector(P[-1])
def smooth(P, n=8, closed=False):   # Catmull-Rom
    out = []; m = len(P)
    for i in range(m if closed else m - 1):
        g = lambda j: Vector(P[j % m]) if closed else Vector(P[max(0, min(m - 1, j))])
        a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
        for k in range(n):
            u = k / n; out.append(tuple(0.5 * ((2 * b) + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3)))
    out.append(out[0] if closed else tuple(P[-1])); return out
def face(H, r):
    for sx in (-1, 1):
        e = [(sx * 0.36 * r + 0.13 * r * math.cos(a), -0.93 * r - 0.02 * r, 0.08 * r + 0.10 * r * math.sin(a)) for a in [math.pi * k / 8 for k in range(9)]]
        tube_path("eye", e, 0.032 * r, HAIR, H, 3)
        c = sph("cheek", 0.13 * r, (sx * 0.52 * r, -0.80 * r, -0.2 * r), PINKC, H); c.scale = (1, 0.35, 0.8)
    tube_path("smile", [(0.2 * r * math.cos(a), -0.965 * r, -0.2 * r + 0.13 * r * math.sin(a)) for a in [math.pi + math.pi * k / 8 for k in range(9)]], 0.032 * r, HIJ2, H, 3)
def heart(parent, s, loc):
    H = root("heart"); H.parent = parent; H.location = loc
    for sx in (-1, 1): o = sph("h", 0.55 * s, (sx * 0.38 * s, 0, 0.25 * s), HEART, H)
    c = lathe("hc", [(0.02 * s, -0.95 * s), (0.45 * s, -0.35 * s), (0.86 * s, 0.12 * s), (0.7 * s, 0.32 * s)], HEART, H); c.scale = (1, 0.62, 1); return H
# ================= CENTRE: mother + child =================
CEN = root("cen"); cyl("cenbase", 2.5, 0.14, (0, 0, 0.07), ZSLAB, CEN, verts=96); torus("cenrim", 2.5, 0.016, (0, 0, 0.14), REDG, CEN)
MOM = root("mom", (0.28, 0, 0.14)); MOM.parent = CEN
lathe("mbody", [(0.56, 0.0), (0.60, 0.04), (0.56, 0.35), (0.47, 0.75), (0.40, 1.05), (0.34, 1.25), (0.22, 1.38)], GMOM, MOM)
MH = root("mh"); MH.parent = MOM; MH.location = (0, 0, 1.62)
sph("mface", 0.30, (0, -0.045, 0), SKIN, MH); face_r = piv("mf", MH, (0, -0.045, 0)); face(face_r, 0.30)
hj = sph("hij", 0.36, (0, 0.05, 0.03), HIJ, MH); hj.scale = (1.0, 0.95, 1.04)
torus("hijr", 0.285, 0.055, (0, -0.15, 0.0), HIJ, MH, (math.pi / 2, 0, 0)).scale = (1.0, 1.08, 1.0)
lathe("hijc", [(0.44, -0.42), (0.46, -0.38), (0.36, -0.24), (0.27, -0.12)], HIJ, MH)
MHEART = heart(MOM, 0.11, (0.05, -0.12, 0.92))
VL = [smooth([(0.05, -0.12, 0.95), (0.26, -0.18, 1.02), (0.36, -0.10, 0.7), (0.40, -0.05, 0.3), (0.15, -0.30, 0.18), (-0.15, -0.30, 0.45), (-0.05, -0.24, 0.75)], 8, True),
      smooth([(0.02, -0.12, 0.9), (-0.22, -0.16, 1.05), (-0.32, -0.10, 0.75), (-0.38, 0.02, 0.35), (-0.1, 0.25, 0.2), (0.2, 0.22, 0.5), (0.1, 0.05, 0.8)], 8, True)]
for P in VL: tube_path("vein", P, 0.015, VEIN, MOM, 5)
MCELL = []
for k in range(34): MCELL.append((ico(f"mc{k}", random.uniform(0.026, 0.042), GCELL, MOM), VL[k % 2], k / 34 + random.uniform(0, 0.02), random.choice((3, 4)), Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1))) * 0.03))
KID = root("kid", (-0.62, -0.22, 0.14), math.radians(14)); KID.parent = CEN
lathe("kbody", [(0.36, 0.0), (0.39, 0.03), (0.36, 0.25), (0.30, 0.52), (0.22, 0.72), (0.14, 0.80)], GKID, KID)
KH = root("kh"); KH.parent = KID; KH.location = (0, 0, 1.0)
sph("kface", 0.27, (0, 0, 0), SKIN, KH); kf = piv("kf", KH, (0, 0, 0)); face(kf, 0.27)
kh = sph("khair", 0.285, (0, 0.05, 0.065), HAIR, KH); kh.scale = (1, 0.95, 0.93)
KHEART = heart(KID, 0.075, (0.03, -0.08, 0.55))
KV = smooth([(0.03, -0.1, 0.55), (0.18, -0.14, 0.45), (0.2, -0.14, 0.18), (0.0, -0.26, 0.12), (-0.2, -0.16, 0.25), (-0.15, -0.14, 0.5)], 8, True); tube_path("kvein", KV, 0.011, VEIN, KID, 5)
KCELL = [(ico(f"kc{k}", random.uniform(0.022, 0.032), BCELL, KID), k / 14) for k in range(14)]
# arms: mother around the child's shoulder, child around mother's waist
tube_path("marm", smooth([(-0.30, -0.05, 1.18), (-0.62, -0.28, 1.0), (-0.86, -0.50, 0.80), (-1.0, -0.52, 0.66)], 8), 0.085, HIJ2, MOM, 8); sph("mhand", 0.095, (-1.02, -0.52, 0.64), SKIN, MOM)
tube_path("karm", smooth([(-0.42, -0.30, 0.80), (-0.18, -0.52, 0.78), (0.08, -0.60, 0.74), (0.24, -0.56, 0.72)], 8), 0.06, M("ksl", (0.12, 0.3, 0.7), 0.55), CEN, 8); sph("khand", 0.07, (0.26, -0.55, 0.72), SKIN, CEN)
# cake with "27" (the longest interval in the 1996 study)
CK = root("cake", (1.72, -0.95, 0.14), math.radians(18)); CK.parent = CEN
cyl("plate", 0.52, 0.03, (0, 0, 0.12), STAND, CK, verts=48); cyl("foot", 0.12, 0.11, (0, 0, 0.055), STAND, CK)
cyl("ck1", 0.44, 0.24, (0, 0, 0.255), PINKC, CK, verts=64); torus("cr", 0.42, 0.04, (0, 0, 0.375), CREAM, CK)
for k in range(16): a = k * math.pi / 8; sph("dollop", 0.05, (0.43 * math.cos(a), 0.43 * math.sin(a), 0.15), CREAM, CK)
fnt = bpy.data.fonts.load("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf")
def text3d(txt, size, ext, mat, parent, loc, rot=(math.pi / 2, 0, 0)):
    cu = bpy.data.curves.new("txt", "FONT"); cu.body = txt; cu.font = fnt; cu.size = size; cu.extrude = ext; cu.bevel_depth = 0.008; cu.align_x = "CENTER"
    o = bpy.data.objects.new("txt", cu); bpy.context.collection.objects.link(o); cu.materials.append(mat); o.location = loc; o.rotation_euler = rot; o.parent = parent; return o
text3d("27", 0.62, 0.045, M("numr", (0.9, 0.05, 0.07), 0.35, 0.0, (1.0, 0.05, 0.07), 0.8), CK, (0, 0, 0.38))
FL = []
for x in (-0.3, -0.1, 0.1, 0.3): cyl("cnd", 0.017, 0.22, (x, -0.22, 0.49), CREAM, CK, verts=12); f = sph("fl", 0.035, (x, -0.22, 0.65), FLAME, CK); f.scale = (0.7, 0.7, 1.5); FL.append(f)

ZD = {"womb": -40, "brain": -140}
def Z(k): return root("z_" + k, zone_at(ZD[k]), math.radians(ZD[k] + 90))
# ================= Z1: womb with baby, cord, placenta, mother's vessel =================
Z1 = Z("womb"); slab("z1s", Z1); cyl("wst", 0.3, 0.12, (0, 0.1, 0.18), STAND, Z1); 
W0 = root("w0", (-0.15, 0.1, 1.2)); W0.parent = Z1
sph("womb", 0.98, (0, 0, 0), WOMB, W0)
BABY = root("baby", (-0.28, 0, -0.1)); BABY.parent = W0; BABY.rotation_euler = (0, math.radians(-15), 0)
sph("bh", 0.30, (-0.05, 0, 0.32), SKIN, BABY); bb = sph("bb", 0.27, (-0.03, 0, -0.14), SKIN, BABY); bb.scale = (0.95, 0.85, 1.2)
for sy in (-1, 1):
    tube_path("bl", smooth([(0.0, sy * 0.13, -0.32), (0.28, sy * 0.15, -0.22), (0.26, sy * 0.13, -0.46)], 6), 0.075, SKIN, BABY, 6); sph("bf", 0.085, (0.3, sy * 0.13, -0.48), SKIN, BABY)
    tube_path("ba", smooth([(0.05, sy * 0.2, 0.04), (0.22, sy * 0.22, 0.0), (0.24, sy * 0.12, 0.16)], 6), 0.055, SKIN, BABY, 6)
    tube_path("be", [(0.2 + 0.0 * k, -0.02 + sy * (0.10 + 0.05 * math.cos(math.pi * k / 6)), 0.33 - 0.03 * math.sin(math.pi * k / 6)) for k in range(7)], 0.01, HAIR, BABY, 2)
PL = root("pl", (0.80, 0, 0.30)); PL.parent = W0; PL.rotation_euler = (0, math.radians(-20), 0)
for k in range(17):
    a = k * 2.4; r_ = 0.115 * math.sqrt(k); sph("lobe", 0.13, (0.02, r_ * math.cos(a), r_ * math.sin(a)), PLAC, PL).scale = (0.75, 1, 1)
CP = smooth([(-0.10, -0.10, -0.24), (0.12, -0.36, -0.42), (0.40, -0.34, -0.20), (0.30, -0.36, 0.12), (0.52, -0.22, 0.32), (0.72, -0.04, 0.32)], 10)
tube_path("cord", CP, 0.036, CORD, W0, 6)
VP = smooth([(0.72, -0.04, 0.32), (0.98, -0.12, 0.38), (1.22, -0.18, 0.62), (1.20, -0.16, 1.0), (1.36, -0.1, 1.5)], 10); tube_path("mv", VP[6:], 0.04, VEIN, W0, 6)
FULL = CP + VP[1:]
GF = [(ico(f"gf{k}", random.uniform(0.034, 0.048), GCELL, W0), k / 26, Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1))) * 0.03) for k in range(26)]
BF = [(ico(f"bf{k}", random.uniform(0.034, 0.048), BCELL, W0), k / 26, Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1))) * 0.03) for k in range(26)]
# ================= Z2: 59 women (37 light up) in front of a brain =================
Z2 = Z("brain"); slab("z2s", Z2, 4.4, 3.4)
bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=20, radius1=0.10, radius2=0.045, depth=0.24, matrix=__import__("mathutils").Matrix.Translation((0, 0, 0.12))); bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=0.072, matrix=__import__("mathutils").Matrix.Translation((0, 0, 0.29)))
WMESH = bpy.data.meshes.new("wom"); bm.to_mesh(WMESH); bm.free()
for p in WMESH.polygons: p.use_smooth = True
WMESH.materials.append(DIM); WOMEN = []
for k in range(59):
    o = bpy.data.objects.new(f"w{k}", WMESH); bpy.context.collection.objects.link(o); o.parent = Z2; o.location = (-1.62 + 0.36 * (k % 10), -1.3 + 0.32 * (k // 10), 0.12); o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = DIM; WOMEN.append(o)
order = list(range(59)); random.shuffle(order); LIT = {w: i for i, w in enumerate(order[:37])}
GWOM = M("gwom", (1.0, 0.62, 0.15), 0.4, 0.0, (1.0, 0.42, 0.05), 1.6)
BR = root("br", (0, 0.95, 1.45)); BR.parent = Z2; cyl("bst", 0.05, 0.75, (0, 0.95, 0.5), STAND, Z2)
def hemi(sx):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=150, v_segments=100, radius=1.0)
    for v in bm.verts:
        p = v.co.copy(); q = Vector((p.x * 0.6 + sx * 7, p.y, p.z)); q += 0.35 * noise.noise_vector(q * 1.6)
        g = min(1.0, abs(noise.noise(q * 3.3)) * 6.5); r = 0.90 + 0.10 * math.sqrt(g); v.co = Vector((p.x * 0.33 * r + sx * 0.255, p.y * 0.74 * r, (p.z * 0.54 if p.z > 0 else p.z * 0.40) * r))
    me = bpy.data.meshes.new("hemi"); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new("hemi", me); bpy.context.collection.objects.link(o); return link(o, BR, BRAINM), me
BME = [hemi(-1)[1], hemi(1)[1]]; cb = sph("cereb", 0.26, (0, 0.50, -0.36), BRAINM, BR); cb.scale = (1.4, 0.9, 0.7); tube_path("stemb", [(0, 0.3, -0.35), (0, 0.32, -0.72)], 0.1, BRAINM, BR, 6)
BC = []
for k in range(26):
    me = BME[k % 2]
    while True:
        v = random.choice(me.vertices).co
        if v.y < 0.25 and v.z > -0.2: break
    BC.append(ico(f"bc{k}", 0.036, GCELL, BR)); BC[-1].location = v * 1.01

def hero_path(t): return zw(MOM, (0, 0, 1)), 0.0
def zc(Zr, x, y, z): return tuple(zw(Zr, (x, y, z)))
bpy.context.view_layer.update()
SHOTS = [
 (0.0, (0.45, -3.3, 1.6), (-0.1, 0, 1.2), (0.3, -2.95, 1.5), (-0.06, 0, 1.17), 34, 36, 2.4),                    # hug, cells glowing inside the glass mother
 (2.45, (1.35, -2.75, 1.25), (1.6, -0.9, 0.72), (1.75, -2.35, 1.1), (1.65, -0.9, 0.72), 34, 38, 2.0),               # cake "27"
 (4.5, (0.75, -1.55, 1.25), (0.3, 0, 0.95), (0.5, -1.30, 1.15), (0.3, 0, 0.95), 38, 42, 1.8),                       # macro: heart + cells in her veins
 (6.75, zc(Z1, -0.5, -3.1, 1.75), zc(Z1, 0.05, 0.1, 1.22), zc(Z1, -0.3, -2.7, 1.6), zc(Z1, 0.05, 0.1, 1.22), 32, 34, 2.4),   # womb
 (8.45, zc(Z1, 0.1, -1.55, 1.35), zc(Z1, 0.25, -0.1, 1.2), zc(Z1, 0.5, -1.4, 1.5), zc(Z1, 0.55, 0.0, 1.45), 36, 38, 1.8),    # along the cord to the placenta
 (10.2, zc(Z1, 1.35, -2.0, 1.75), zc(Z1, 0.85, 0.0, 1.7), zc(Z1, 1.55, -1.8, 2.0), zc(Z1, 0.95, 0.0, 1.9), 34, 36, 2.0),   # into the mother's vessel
 (11.65, zc(Z2, 0.9, -3.9, 2.3), zc(Z2, 0.0, -0.3, 0.75), zc(Z2, 0.5, -3.4, 2.1), zc(Z2, 0.0, -0.3, 0.75), 30, 31, 2.8),   # 59 women
 (13.6, zc(Z2, -0.7, -2.5, 0.95), zc(Z2, 0.1, -0.4, 0.45), zc(Z2, -0.35, -2.3, 0.9), zc(Z2, 0.1, -0.3, 0.55), 34, 36, 2.0),  # 37 lit, low angle
 (14.95, zc(Z2, 0.65, -1.35, 1.95), zc(Z2, 0.0, 0.8, 1.5), zc(Z2, 0.4, -1.1, 1.85), zc(Z2, 0.0, 0.8, 1.45), 32, 34, 1.8),    # brain macro
 (16.7, (-0.95, -2.35, 1.3), (-0.45, -0.1, 0.95), (-0.75, -2.1, 1.25), (-0.4, -0.1, 0.98), 34, 36, 2.0),              # the child
 (18.7, zc(Z1, 0.75, -2.2, 1.75), zc(Z1, 0.45, 0.0, 1.45), zc(Z1, 0.2, -1.9, 1.4), zc(Z1, 0.15, 0.0, 1.2), 34, 36, 2.0),   # mother's blue cells flow back
 (20.75, (-1.15, -1.75, 1.0), (-0.62, -0.2, 0.85), (-1.0, -1.6, 0.95), (-0.6, -0.2, 0.85), 36, 38, 1.8),              # blue cells inside the child
 (22.1, (0.0, -4.0, 1.9), (-0.05, 0, 1.0), (0.3, -3.5, 1.75), (-0.05, 0, 1.08), 30, 32, 2.8),                          # wide hug, push back into frame 0
]
def pose(t):
    ANCH.clear(); w = 2 * math.pi / TOTAL
    beat = 1 + 0.09 * max(0, math.sin(w * 26 * t)) ** 3; MHEART.scale = (beat,) * 3; KHEART.scale = (1 + 0.1 * max(0, math.sin(w * 32 * t)) ** 3,) * 3
    for o, P, ph, n, j in MCELL: o.location = along(P, ph + n * t / TOTAL) + j
    for o, ph in KCELL: o.location = along(KV, ph + 3 * t / TOTAL) + Vector((0, 0, 0.012 * math.sin(ph * 40)))
    MH.rotation_euler = (math.radians(9) + 0.02 * math.sin(w * 6 * t), 0, math.radians(-14) + 0.02 * math.sin(w * 4 * t)); MH.rotation_euler.y = math.radians(-9)
    KH.rotation_euler = (math.radians(-10), math.radians(13) + 0.025 * math.sin(w * 5 * t), 0.02 * math.sin(w * 3 * t))
    for k, f in enumerate(FL): f.scale = (0.7, 0.7, 1.5 + 0.25 * math.sin(w * (60 + 7 * k) * t + k))
    BABY.location.z = -0.1 + 0.02 * math.sin(w * 6 * t); BABY.rotation_euler.x = 0.05 * math.sin(w * 4 * t)
    rev = t > 15.0   # child -> mother first; mother -> child after "Dan sel ibumu" (switched while the camera is at the brain)
    for o, ph, j in GF: hide(o, rev); o.location = along(FULL, ph + 7 * t / TOTAL) + j
    for o, ph, j in BF: hide(o, not rev); o.location = along(FULL, ph - 7 * t / TOTAL) + j
    ts = wt("63%") - 0.1
    for k, o in enumerate(WOMEN):
        on = k in LIT and ts + LIT[k] * 0.035 < t < 20; o.material_slots[0].material = GWOM if on else DIM
        o.location.z = 0.12 + (0.05 * math.sin(math.pi * clamp((t - ts - LIT[k] * 0.035) / 0.35)) if k in LIT else 0)
    td = wt("dna") - 0.35
    for k, o in enumerate(BC): popscale(o, back((t - td - k * 0.035) / 0.3), (0.036,) * 3)
    BR.rotation_euler = (0, 0, 0.12 * math.sin(w * 2 * t))
    ANCH["cells"] = tuple(zw(MOM, (0.36, -0.12, 0.72))); ANCH["cake"] = tuple(zw(CK, (0, 0, 0.85))); ANCH["plac"] = tuple(zw(W0, (0.80, -0.1, 0.62))); ANCH["cord"] = tuple(zw(W0, CP[25]))
    ANCH["baby"] = tuple(zw(W0, (-0.33, 0, 0.5))); ANCH["mv"] = tuple(zw(W0, VP[25])); ANCH["brain"] = tuple(zw(BR, (0, -0.1, 0.55))); ANCH["kid"] = tuple(zw(KID, (0, 0, 1.3))); ANCH["kcell"] = tuple(zw(KID, (0.0, -0.26, 0.14)))
    shot_cam(t)
# ---------------- camera: SHOTS joined by CAMERA MOVES (person, Dec 20: no hard cuts, use motion camera control) ----------------
# Each shot = a slow drift from (cam_from, tgt_from) to (cam_to, tgt_to). In the last MOVE seconds of a shot the camera flies
# (smooth ease-in-out, slight arc up and a lens breathe) from that shot's end pose into the next shot's start pose.
# Never jump. The last shot flies back into shot 0's start pose, so the loop is seamless.
MOVE = 0.7          # seconds of camera move between shots (0.5-0.9 s; long gaps: up to 1.2 s)
ARC = 0.35          # metres the camera rises mid-move (0 for a straight push / pull)
bpy.ops.object.camera_add(); CAM = bpy.context.object; sc.camera = CAM
CAM.data.lens = 32; CAM.data.clip_end = 300; CAM.data.dof.use_dof = True; CAM.data.dof.aperture_fstop = 2.4
sc.eevee.use_motion_blur = True; sc.eevee.motion_blur_shutter = 0.5   # the fast moves read as camera motion, not as jumps
def look(cl, tg):
    CAM.location = cl; d = Vector(tg) - Vector(cl); CAM.rotation_euler = d.to_track_quat("-Z", "Y").to_euler(); CAM.data.dof.focus_distance = d.length
def _V(x, t): return hero_path(t)[0] + Vector((0, 0, 0.02)) if x == "hero" else Vector(x)
def _pose(s, e, t):   # pose inside one shot at eased progress e
    return _V(s[1], t).lerp(_V(s[3], t), e), _V(s[2], t).lerp(_V(s[4], t), e), s[5] + (s[6] - s[5]) * e
def shot_cam(t):
    n = len(SHOTS); i = max(j for j in range(n) if SHOTS[j][0] <= t) if t >= SHOTS[0][0] else 0
    t0 = SHOTS[i][0]; t1 = SHOTS[i + 1][0] if i + 1 < n else TOTAL
    s = SHOTS[i]; nxt = SHOTS[(i + 1) % n]; mv = min(MOVE, 0.45 * (t1 - t0))
    hold_end = t1 - mv
    if t < hold_end:   # drift inside the shot
        u = clamp((t - t0) / max(hold_end - t0, 0.01)); e = u * u * (3 - 2 * u) * 0.6 + u * 0.4
        cl, tg, lens = _pose(s, e, t)
    else:              # camera move into the next shot's start pose
        a_cl, a_tg, a_lens = _pose(s, 1.0, t); b_cl, b_tg, b_lens = _pose(nxt, 0.0, t)
        u = clamp((t - hold_end) / mv); e = u * u * u * (u * (u * 6 - 15) + 10)   # smootherstep
        arc = ARC * math.sin(math.pi * e) * min(1.0, (a_cl - b_cl).length / 1.5)
        cl = a_cl.lerp(b_cl, e) + Vector((0, 0, arc)); tg = a_tg.lerp(b_tg, e)
        lens = a_lens + (b_lens - a_lens) * e - 4.0 * math.sin(math.pi * e)   # slight widen mid-move
    look(cl, tg); CAM.data.lens = lens; CAM.data.dof.aperture_fstop = s[7]

def anchors_px():
    from bpy_extras.object_utils import world_to_camera_view
    bpy.context.view_layer.update(); out = {}
    for k, v in ANCH.items():
        c = world_to_camera_view(sc, CAM, Vector(v))
        if c.z > 0: out[k] = [round(c.x * 1080, 1), round((1 - c.y) * 1920, 1)]
    return out
if MODE == "test":
    import time
    os.makedirs("/home/claude/ibu/test", exist_ok=True)
    for tt in A[1:]:
        t = float(tt); pose(t); sc.render.filepath = f"/home/claude/ibu/test/t_{t:05.2f}.png"
        t0 = time.time(); bpy.ops.render.render(write_still=True); print("T", t, round(time.time() - t0, 2))
elif MODE == "render":
    os.makedirs(OUT, exist_ok=True); os.makedirs("/home/claude/ibu/anch", exist_ok=True)
    for fi in range(int(A[1]), int(A[2]), int(A[3]) if len(A) > 3 else 1):
        path = f"{OUT}/f_{fi:05d}.png"
        if os.path.exists(path): continue
        pose(fi / FPS); json.dump(anchors_px(), open(f"/home/claude/ibu/anch/a_{fi:05d}.json", "w"))
        sc.render.filepath = path; bpy.ops.render.render(write_still=True)
