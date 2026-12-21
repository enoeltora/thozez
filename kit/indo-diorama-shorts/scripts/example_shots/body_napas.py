random.seed(14)
FLOOR.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.035, 0.075, 0.07, 1); bg.inputs[0].default_value = (0.008, 0.018, 0.030, 1)
TOTAL = 33.0
bpy.ops.mesh.primitive_plane_add(size=120, location=(0, 0, 0)); link(bpy.context.object, None, FLOOR)
RING = 5.2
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

# ---------------- "Nyamuk mencium napasmu" (#14, nyamuk PART 3): one straight stage from you (x = 0) to the mosquito (x = 5.7) ----------------
SKIN = M("skin", (0.66, 0.40, 0.28), 0.5); HAIR = M("hair", (0.02, 0.014, 0.012), 0.45); HIJ = M("hij", (0.10, 0.42, 0.40), 0.55); HIJ2 = M("hij2", (0.55, 0.12, 0.12), 0.55)
PINKC = M("pinkc", (0.95, 0.45, 0.45), 0.5); HEART = M("heart", (0.85, 0.05, 0.08), 0.3, 0.0, (1.0, 0.05, 0.08), 1.2); SHIRT = M("shirt", (0.80, 0.62, 0.30), 0.6)
GHOT = M("ghot", (1.0, 0.55, 0.25), 0.1, 0.0, (1.0, 0.14, 0.02), 0.3, alpha=0.5); RING_ = M("ringh", (1.0, 0.5, 0.15), 0.3, 0.0, (1.0, 0.16, 0.02), 2.2, alpha=0.35)
MBLK = M("mblk", (0.03, 0.03, 0.036), 0.32, 0.1); MWHT = M("mwht", (0.85, 0.85, 0.85), 0.4); BLOOD = HEART
WING = M("wing", (0.8, 0.85, 0.9), 0.05, 0.0, (0.6, 0.7, 0.8), 0.3, alpha=0.3); EYEG = M("eyeg", (0.05, 0.55, 0.42), 0.15, 0.75, (0.0, 0.5, 0.35), 0.35)
CMOL = M("cmol", (0.12, 0.12, 0.13), 0.3); OMOL = M("omol", (0.25, 0.8, 1.0), 0.3, 0.0, (0.08, 0.55, 1.0), 1.7); PUFF = M("puff", (0.6, 0.9, 1.0), 0.6, 0.0, (0.3, 0.75, 1.0), 0.25, alpha=0.05)
STAND = M("stand", (0.12, 0.12, 0.13), 0.4, 0.9); SIGN = M("sign", (0.93, 0.92, 0.88), 0.5); MAT_ = M("mat", (0.45, 0.30, 0.14), 0.85); BUSH = M("bush", (0.05, 0.20, 0.10), 0.8)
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
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=(4 if mat.name == "puff" else 2), radius=1.0); me = bpy.data.meshes.new("ico" + mat.name); bm.to_mesh(me); bm.free()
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
# ---------------- mosquito model (Aedes-style) ----------------
def mosquito(name, parent=None, s=1.0, male=False, mat=None):
    MB = mat or MBLK
    R = root(name); R.parent = parent; B = root(name + "b"); B.parent = R; B.scale = (s, s, s)
    th = sph("th", 0.09, (0, 0, 0), MB, B); th.scale = (1.1, 0.9, 0.9)
    for k in range(3): box("ts", (0.012, 0.05, 0.004), (-0.02 + 0.02 * k, 0, 0.083), MWHT, B)
    sph("hd", 0.05, (0.13, 0, 0.0), MB, B)
    sph("eye", 0.032, (0.15, 0.025, 0.01), M("meye", (0.08, 0.02, 0.02), 0.2), B); sph("eye2", 0.032, (0.15, -0.025, 0.01), M("meye2", (0.08, 0.02, 0.02), 0.2), B)
    PR = tube_path("prob", [(0.17, 0, -0.01), (0.33, 0, -0.08)], 0.006, MB, B, 3)
    for sy in (-1, 1):
        tube_path("ant", [(0.16, sy * 0.02, 0.02), (0.24, sy * 0.06, 0.07), (0.3, sy * 0.08, 0.06)], 0.005, MB, B, 3)
        if male:   # bushy (plumose) antennae = male
            for j in range(7):
                u = 0.15 + j * 0.12; base = Vector((0.16, sy * 0.02, 0.02)).lerp(Vector((0.3, sy * 0.08, 0.06)), u)
                for a in (-1, 1): tube_path("hair", [tuple(base), tuple(base + Vector((0.0, sy * 0.03 + a * 0.02, 0.04 * a)))], 0.0025, MB, B, 1)
    BEL = None
    for k in range(6):
        x = -0.1 - k * 0.05; r_ = 0.06 - k * 0.006
        a = sph("ab", r_, (x, 0, -0.02 - k * 0.012), MB, B); a.scale = (0.9, 1, 0.9)
        torus("band", r_ * 0.92, 0.008, (x + 0.02, 0, -0.02 - k * 0.012), MWHT, B, (0, math.pi / 2, 0))
    BEL = sph("belly", 0.07, (-0.2, 0, -0.04), BLOOD, B); BEL.scale = (1.9, 1, 1); hide(BEL, True)
    for side in (-1, 1):
        for k, ang in enumerate((-35, 5, 45)):
            a = math.radians(ang); bx = 0.03 - 0.03 * k
            p1 = (bx, side * 0.06, -0.04); p2 = (bx + 0.12 * math.cos(a), side * 0.2, 0.06); p3 = (bx + 0.22 * math.cos(a), side * 0.32, -0.2)
            tube_path("leg", [p1, p2, p3], 0.006, MB, B, 2)
            for u in (0.55, 0.75, 0.9):
                q = Vector(p2).lerp(Vector(p3), u); sph("lb", 0.009, tuple(q), MWHT, B)
    WG = []
    for side in (-1, 1):
        P = piv("wp", B, (0.0, side * 0.04, 0.07)); w = sph("wing", 0.1, (-0.1, side * 0.09, 0), WING, P); w.scale = (1.6, 0.6, 0.06); WG.append((P, side))
    return R, B, WG, BEL
def flap(WG, t, sp=1.0, fold=False):
    for P, side in WG: P.rotation_euler = (side * (0.05 if fold else 0.35 + 0.45 * math.sin(t * 47 * sp)), 0, 0)


CEN = root("cen"); box("track", (8.2, 2.9, 0.12), (2.6, 0.1, 0.06), ZSLAB, CEN, 0.04); box("trim", (8.2, 0.03, 0.02), (2.6, -1.33, 0.125), REDG, CEN)
box("mat", (1.9, 2.3, 0.03), (-0.45, 0.35, 0.135), MAT_, CEN, 0.01)
fnt = bpy.data.fonts.load("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf")
def text3d(txt, size, ext, mat, parent, loc, rot=(math.pi / 2, 0, 0)):
    cu = bpy.data.curves.new("txt", "FONT"); cu.body = txt; cu.font = fnt; cu.size = size; cu.extrude = ext; cu.bevel_depth = 0.006; cu.align_x = "CENTER"
    o = bpy.data.objects.new("txt", cu); bpy.context.collection.objects.link(o); cu.materials.append(mat); o.location = loc; o.rotation_euler = rot; o.parent = parent; return o
for x, s in ((1.1, "1 m"), (3.4, "15 m"), (5.7, "50 m")): text3d(s, 0.42, 0.04, SIGN, CEN, (x, -1.05, 0.13)); box("tick", (0.03, 2.4, 0.012), (x, 0.15, 0.125), CYAND, CEN)
for k in range(26):
    x = -1.6 + 0.35 * k; o = ico("bush", random.uniform(0.25, 0.5), BUSH, CEN); o.location = (x, 1.9 + random.uniform(-0.1, 0.4), 0.2)
cyl("lpost", 0.035, 2.3, (-1.35, 1.2, 1.2), STAND, CEN, verts=16); sph("lamp", 0.2, (-1.35, 1.2, 2.42), WARM, CEN)
bpy.ops.object.light_add(type="POINT", location=(-0.6, -0.4, 2.6)); bpy.context.object.data.energy = 90; bpy.context.object.data.color = (1.0, 0.75, 0.5); bpy.context.object.data.shadow_soft_size = 0.4
def doll(name, loc, rz, body, hijab):
    R = root(name, loc, rz); R.parent = CEN
    lathe("b", [(0.36, 0.0), (0.39, 0.03), (0.36, 0.25), (0.30, 0.52), (0.22, 0.72), (0.14, 0.80)], body, R)
    H = root("h"); H.parent = R; H.location = (0, 0, 1.0); f = sph("f", 0.27, (0, 0, 0), SKIN, H); face(piv("fp", H, (0, 0, 0)), 0.27)
    if hijab:
        h = sph("hj", 0.32, (0, 0.05, 0.03), HIJ, H); h.scale = (1, 0.95, 1.04); torus("hr", 0.255, 0.05, (0, -0.13, 0), HIJ, H, (math.pi / 2, 0, 0)); lathe("hc", [(0.36, -0.38), (0.38, -0.34), (0.3, -0.21), (0.24, -0.11)], HIJ, H)
    else: h = sph("hr", 0.285, (0, 0.05, 0.065), HAIR, H); h.scale = (1, 0.95, 0.93)
    return R, H, f
KAMU, KH, KF = doll("kamu", (0, 0, 0.15), math.pi / 2, GHOT, False); TEM, TH, TF = doll("teman", (-0.55, 0.95, 0.15), math.pi / 2 - 0.15, SHIRT, True)
KHEART = heart(KAMU, 0.075, (0.03, -0.08, 0.55))
tube_path("karm", smooth([(0.05, -0.20, 0.82), (0.22, -0.42, 0.72), (0.45, -0.52, 0.76), (0.60, -0.50, 0.80)], 8), 0.065, SKIN, CEN, 8); hd = sph("khand", 0.10, (0.66, -0.50, 0.80), SKIN, CEN); hd.scale = (1.3, 1, 0.6)
HR = [torus(f"hr{k}", 0.5, 0.012, (0, 0, 0.5), RING_, KAMU) for k in range(5)]
# CO2 molecules (O=C=O): one shared mesh
bm = bmesh.new(); T_ = __import__("mathutils").Matrix.Translation
for x, r_ in ((0, 0.55), (-0.85, 0.5), (0.85, 0.5)): bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r_, matrix=T_((x, 0, 0)))
CO2 = bpy.data.meshes.new("co2"); bm.to_mesh(CO2); bm.free(); CO2.materials.append(CMOL); CO2.materials.append(OMOL)
for p in CO2.polygons: p.use_smooth = True; p.material_index = 1 if abs(p.center.x) > 0.42 else 0
def plume(n, src, rng_):
    out = []
    for k in range(n):
        puff = k % 6 == 0; o = ico("pf", 1, PUFF, CEN) if puff else bpy.data.objects.new("co2", CO2)
        if not puff: bpy.context.collection.objects.link(o); o.parent = CEN
        out.append((o, k / n, random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(0.028, 0.045) if not puff else random.uniform(0.09, 0.15), random.uniform(0, 6)))
    return out, src
PK = plume(130, (0.30, 0.0, 1.10), 0); PT = plume(60, (-0.24, 0.93, 1.10), 1)
MO, MOB, MOW, _b = mosquito("mo", CEN, 1.0)
for o in list(MOB.children):
    if o.name.startswith("eye"): hide(o, True); o.scale = (0.01,) * 3
bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=0.044); FAC = bpy.data.meshes.new("fac"); bm.to_mesh(FAC); bm.free(); FAC.materials.append(EYEG)   # faceted compound eyes
for sy in (-1, 1): o = bpy.data.objects.new("ceye", FAC); bpy.context.collection.objects.link(o); o.parent = MOB; o.location = (0.142, sy * 0.030, 0.014)
FAR = (5.7, -0.25, 1.45)
KEYS = [(0, FAR), (9.4, FAR), (13.8, (3.3, -0.1, 1.5)), (19.6, (3.0, -0.1, 1.5)), (21.3, (1.8, -0.55, 1.45)), (22.7, (0.66, -0.50, 1.045)), (24.6, (0.66, -0.50, 1.045)), (26.2, (1.4, -0.15, 1.6)), (30.1, (1.4, -0.15, 1.6)), (31.1, (-1.5, -3.5, 3.5)), (31.12, FAR), (33.1, FAR)]
def hero_path(t):
    for (a, p), (b, q) in zip(KEYS, KEYS[1:]):
        if a <= t <= b: v = Vector(p).lerp(Vector(q), ease((t - a) / (b - a)) if b - a > 0.1 else 1.0); break
    w = 2 * math.pi / TOTAL; still = clamp(ease((t - 22.0) / 0.7) - ease((t - 24.6) / 0.5)); zig = ease((t - 9.6) / 0.8) * (1 - ease((t - 13.0) / 0.8))
    return v + (1 - still) * Vector((0.03 * math.sin(w * 13 * t), 0.05 * math.sin(w * 17 * t) + 0.22 * zig * math.sin((t - 9.6) * 4.2), 0.04 * math.sin(w * 23 * t))), still
SHOTS = [
 (0.0, (7.35, -0.95, 1.72), (4.3, -0.12, 1.32), (7.2, -0.9, 1.66), (4.3, -0.12, 1.32), 34, 36, 2.8),              # mosquito in your breath, you far behind
 (2.95, (1.75, -0.95, 1.35), (0.05, 0.0, 1.02), (1.5, -0.8, 1.3), (0.05, 0.0, 1.06), 38, 42, 2.0),                       # you, breathing
 (4.6, (4.75, -0.95, 1.60), "hero", (4.85, -0.80, 1.55), "hero", 38, 42, 1.8),                                           # mosquito, front
 (5.95, (0.75, -1.95, 1.3), (0.5, 0.0, 1.08), (0.9, -1.75, 1.3), (0.55, 0.0, 1.10), 34, 36, 2.0),                         # breath out, side
 (7.6, (1.25, -0.85, 1.25), (0.85, 0.0, 1.14), (1.35, -0.7, 1.22), (0.95, 0.0, 1.14), 40, 44, 1.6),                       # CO2 macro
 (9.1, (3.3, -6.6, 2.7), (2.85, 0.0, 0.85), (3.5, -6.1, 2.5), (3.0, 0.0, 0.9), 30, 31, 4.0),                              # the whole distance
 (11.5, (4.6, -1.8, 1.8), "hero", (3.0, -1.55, 1.7), "hero", 36, 38, 1.8),                                                  # following the trail
 (13.95, (2.25, -0.88, 1.68), "hero", (2.38, -0.72, 1.62), "hero", 42, 48, 1.6),                                           # compound eyes
 (16.3, (4.15, -0.62, 1.88), (1.4, 0.05, 1.18), (3.95, -0.55, 1.80), (1.2, 0.05, 1.15), 34, 36, 2.4),                      # over its shoulder: you
 (18.2, (2.35, -0.55, 1.45), (0.0, 0.1, 1.0), (1.95, -0.5, 1.35), (0.0, 0.05, 1.0), 38, 42, 2.0),                         # it sees you
 (19.65, (1.45, -2.15, 1.35), (0.25, -0.1, 0.80), (1.6, -1.9, 1.3), (0.3, -0.1, 0.85), 32, 34, 2.4),                       # heat rings
 (21.4, (1.75, -1.75, 1.45), "hero", (1.45, -1.5, 1.3), "hero", 36, 40, 1.8),                                              # landing on the hand
 (23.0, (1.55, -1.90, 1.35), (0.55, -0.42, 1.0), (1.4, -1.7, 1.28), (0.55, -0.42, 1.0), 40, 42, 1.8),                 # macro on the skin
 (24.6, (2.25, -1.45, 1.5), (-0.15, 0.35, 0.98), (2.05, -1.15, 1.42), (-0.2, 0.4, 1.0), 32, 34, 2.4),                      # you hold your breath, your friend does not
 (26.9, (1.15, 0.05, 1.38), (-0.45, 0.88, 1.06), (1.0, 0.1, 1.33), (-0.4, 0.88, 1.08), 38, 40, 1.8),                      # friend breathing
 (28.95, (2.55, -0.72, 1.85), (0.55, 0.0, 1.22), (2.4, -0.62, 1.78), (0.5, 0.0, 1.2), 34, 36, 2.2),                        # mosquito turns to you
 (30.7, (1.6, -1.7, 1.4), (0.7, 0.0, 1.10), (3.9, -1.75, 1.6), (3.6, -0.05, 1.25), 34, 34, 2.2),                           # ride the breath back to frame 0
]
def pose(t):
    ANCH.clear(); w = 2 * math.pi / TOTAL
    hold_ = lambda u: ease((t - 24.2 - u * 1.2) / 0.4) * (1 - ease((t - 28.6 - u * 1.2) / 0.5))
    for (P, src), me_ in ((PK, True), (PT, False)):
        for k, (o, ph, a, b, r_, q) in enumerate(P):
            u = (ph + 4 * t / TOTAL) % 1.0; X = 5.55 - src[0]; sp = 0.05 + 0.42 * u
            o.location = (src[0] + X * u ** 1.15, src[1] * (1 - ease(u * 1.6)) - 0.15 * u + sp * a + 0.12 * math.sin(u * 9 + 2 * w * 4 * t) * u, src[2] + 0.35 * u + 0.8 * sp * b + 0.05 * math.sin(u * 12 + q))
            g = clamp(u / 0.04) * clamp((1 - u) / 0.06) * (1 - (hold_(u) if me_ else 0)) * (1 + 0.5 * u); s = max(r_ * g, 0.0005); o.scale = (s, s, s); o.hide_render = g < 0.01
            o.rotation_euler = (q + w * 6 * t, q * 2 + w * 9 * t, q)
    # you: chest rises, heat glow in step 3, puffed cheeks while holding the breath
    h = ease((t - 24.3) / 0.6) * (1 - ease((t - 28.6) / 0.5)); br = 0.02 * math.sin(w * 11 * t)
    KF.scale = (1 + 0.10 * h, 1 + 0.03 * h, 1.0); KH.location.z = 1.0 + br + 0.02 * h; TH.location.z = 1.0 + 0.02 * math.sin(w * 12 * t); KH.rotation_euler = (0.03 * math.sin(w * 7 * t), 0.05 * math.sin(w * 5 * t), 0.06 * h * math.sin(t * 22))
    ht = ease((t - 19.5) / 0.7) * (1 - ease((t - 24.6) / 0.6)); emis(GHOT, 0.3 + 1.5 * ht); KHEART.scale = (1 + 0.1 * max(0, math.sin(w * 40 * t)) ** 3,) * 3
    for k, r in enumerate(HR):
        u = (k / 5 + 20 * t / TOTAL) % 1.0; s = (0.75 + 1.1 * u) * 1.0; r.scale = (s, s, s); r.location.z = 0.35 + 0.5 * u; hide(r, ht * math.sin(math.pi * u) < 0.12)
    p, still = hero_path(t); MO.location = p; land = still
    yaw = math.pi + 0.5 * (1 - land) + 0.35 * land + 0.08 * math.sin(w * 9 * t); MO.rotation_euler = (0, 0.12 * math.sin(w * 15 * t) * (1 - land) + 0.10 * land, yaw); flap(MOW, t, 1.0, fold=land > 0.97)
    ANCH["mo"] = tuple(p + Vector((0, 0, 0.14))); ANCH["eye"] = tuple(p + Vector((-0.14, -0.05, 0.05))); ANCH["kamu"] = (0, 0, 1.45); ANCH["breath"] = (0.75, 0, 1.30); ANCH["co2"] = (0.95, -0.02, 1.22)
    ANCH["skin"] = (0.62, -0.5, 0.85); ANCH["teman"] = (-0.55, 0.95, 1.5); ANCH["heat"] = (0.15, -0.25, 0.75)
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
    os.makedirs("/home/claude/napas/test", exist_ok=True)
    for tt in A[1:]:
        t = float(tt); pose(t); sc.render.filepath = f"/home/claude/napas/test/t_{t:05.2f}.png"
        t0 = time.time(); bpy.ops.render.render(write_still=True); print("T", t, round(time.time() - t0, 2))
elif MODE == "render":
    os.makedirs(OUT, exist_ok=True); os.makedirs("/home/claude/napas/anch", exist_ok=True)
    for fi in range(int(A[1]), int(A[2]), int(A[3]) if len(A) > 3 else 1):
        path = f"{OUT}/f_{fi:05d}.png"
        if os.path.exists(path): continue
        pose(fi / FPS); json.dump(anchors_px(), open(f"/home/claude/napas/anch/a_{fi:05d}.json", "w"))
        sc.render.filepath = path; bpy.ops.render.render(write_still=True)
