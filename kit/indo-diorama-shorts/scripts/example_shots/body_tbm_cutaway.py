random.seed(7)
bpy.ops.mesh.primitive_plane_add(size=120, location=(0, 0, 0)); link(bpy.context.object, None, FLOOR)
RING = 7.0
def zone_at(deg, r=RING): a = math.radians(deg); return Vector((r * math.cos(a), r * math.sin(a), 0))
bpy.ops.object.light_add(type="SUN"); SUNL = bpy.context.object; SUNL.data.energy = 2.0; SUNL.data.angle = math.radians(10)
SUNL.data.color = (1.0, 0.93, 0.84); SUNL.rotation_euler = (math.radians(50), 0, math.radians(-35))
for deg, col, en in ((-60, (1, 0.86, 0.74), 780), (60, (0.88, 0.92, 1.0), 560), (180, (1, 0.82, 0.7), 560)):
    bpy.ops.object.light_add(type="AREA"); L = bpy.context.object; L.data.size = 9; L.data.energy = en; L.data.color = col
    p = zone_at(deg, 15); L.location = (p.x, p.y, 9); d = Vector((0, 0, 1.0)) - L.location; L.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
def slab(name, parent, w=4.8, d=3.2, h=0.12, r=0.3):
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
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, location=loc, rotation=rot, major_segments=64, minor_segments=12)
    o = bpy.context.object; o.name = name; bpy.ops.object.shade_smooth(); return link(o, parent, mat)
def polar(a, r, z): a = math.radians(a); return Vector((r * math.cos(a), r * math.sin(a), z))
def zw(Zr, local): return Zr.matrix_world @ Vector(local)
def hide(o, h):
    o.hide_render = h
    for ch in o.children_recursive: ch.hide_render = h
def popscale(o, g, base=(1, 1, 1)):
    g = max(g, 0.0); o.scale = (base[0] * max(g, 0.001), base[1] * max(g, 0.001), base[2] * max(g, 0.001)); hide(o, g < 0.01)
def emis(mat, v): mat.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = v
ANCH = {}

# ---------------- materials (TBM palette: clay soil, concrete segments, foam white, warning yellow) ----------------
SOIL1 = M("soil1", (0.22, 0.13, 0.07), 0.9)
SOIL2 = M("soil2", (0.3, 0.19, 0.1), 0.9)
SOIL3 = M("soil3", (0.16, 0.1, 0.06), 0.92)
SEGC = M("segc", (0.55, 0.54, 0.5), 0.8)
FOAM = M("foam", (0.95, 0.95, 0.95), 0.6, 0.0, (1, 1, 1), 0.6)
YEL = M("yel", (0.9, 0.62, 0.05), 0.45)
SHELLG = M("shellg", (0.8, 0.85, 0.9), 0.05, 0.0, (0.5, 0.6, 0.7), 0.15, alpha=0.16)
LAMP = M("lamp", (1.0, 0.8, 0.5), 0.4, 0.0, (1.0, 0.75, 0.4), 5.0)
ROUTE = M("route", (0.9, 0.05, 0.06), 0.4, 0.0, (1.0, 0.06, 0.08), 3.0)
PICK = M("pick", (0.9, 0.05, 0.06), 0.4, 0.0, (1.0, 0.06, 0.08), 6.0)
STON = M("ston", (1.0, 0.8, 0.5), 0.4, 0.0, (1.0, 0.72, 0.4), 0.0)

# ================= CENTRE: soil block cut open; the TBM (X-ray shell) bores along +x, concrete rings behind it =================
CEN = root("cen"); cyl("cenbase", 2.6, 0.14, (0, 0, 0.07), ZSLAB, CEN, verts=96); torus("cenrim", 2.6, 0.016, (0, 0, 0.14), REDG, CEN)
AX_Z = 1.0; RAD = 0.62
# soil: back wall + floor bed in layers (cutaway: front open toward -y)
for k, (z0, h, m) in enumerate(((0.14, 0.32, SOIL3), (0.46, 0.5, SOIL1), (0.96, 0.55, SOIL2), (1.51, 0.4, SOIL1))):
    box("sback", (4.8, 0.6, h), (0, 0.95, z0 + h / 2), m, CEN, 0.01)
box("sbed", (4.8, 1.3, 0.3), (0, 0.0, 0.29), SOIL3, CEN, 0.01)
for k in range(30): sph("pebble", random.uniform(0.02, 0.05), (random.uniform(-2.3, 2.3), 0.64, random.uniform(0.3, 1.8)), (GREYP, SOIL2, GRAPH)[k % 3], CEN).scale = (1.3, 0.6, 1)
box("street", (4.8, 1.9, 0.06), (0, 0.35, 1.94), ASPH, CEN, 0.01)   # Jakarta street on top
for k in range(5): box("lane", (0.35, 0.04, 0.005), (-1.8 + k * 0.9, -0.1, 1.975), WHITE, CEN)
for k in range(4):
    bx = -1.6 + k * 1.05; hgt = (0.8, 1.2, 0.6, 1.0)[k]; box("bld", (0.5, 0.45, hgt), (bx, 1.0, 1.97 + hgt / 2), (WHITE, GREYP, GRAPH, WHITE)[k], CEN, 0.012)
for k in range(6): person((-2.0 + k * 0.7, -0.35, 1.97), CEN, WHITE, random.uniform(0, 6))
TBM = root("tbm"); TBM.parent = CEN; TBM.location = (0.2, 0, AX_Z)
# cutterhead at +x
CH_ = root("cutter"); CH_.parent = TBM; CH_.location = (1.35, 0, 0)
cyl("chdisc", RAD, 0.12, (0, 0, 0), STEEL, CH_, (0, math.pi / 2, 0), 64)
torus("chrim", RAD, 0.03, (0.06, 0, 0), YEL, CH_, (0, math.pi / 2, 0))
SPOKES = root("spokes"); SPOKES.parent = CH_
for k in range(6):
    a = k / 6 * 2 * math.pi
    box("spk", (0.05, 0.1, RAD * 1.9), (0.08, 0, 0), REDP, SPOKES, 0.01, (a, 0, 0))
    for j in range(4):
        r = 0.15 + j * 0.13; box("tooth", (0.07, 0.035, 0.035), (0.13, -r * math.sin(a), r * math.cos(a)), SILVER, SPOKES, 0.005)
sph("hub", 0.13, (0.1, 0, 0), YEL, SPOKES).scale = (0.6, 1, 1)
# shield: glass X-ray shell with steel frames
cyl("shell", RAD * 0.98, 2.6, (0.0, 0, 0), SHELLG, TBM, (0, math.pi / 2, 0), 64)
for x in (-1.2, -0.4, 0.4, 1.2): torus("frame", RAD * 0.97, 0.022, (x, 0, 0), DSTEEL, TBM, (0, math.pi / 2, 0))
# inside: thrust jacks, screw conveyor, erector arm, cabin lamp
for k in range(8):
    a = k / 8 * 2 * math.pi + 0.2; yy, zz = 0.45 * math.cos(a), 0.45 * math.sin(a)
    cyl("jack", 0.035, 0.7, (-0.75, yy, zz), STEEL, TBM, (0, math.pi / 2, 0), 12); cyl("jackb", 0.05, 0.35, (-0.35, yy, zz), YEL, TBM, (0, math.pi / 2, 0), 12)
SCREW = root("screw"); SCREW.parent = TBM; SCREW.location = (0.2, 0, -0.18); SCREW.rotation_euler = (0, math.radians(-12), 0)
cyl("screwt", 0.11, 2.0, (0, 0, 0), SHELLG, SCREW, (0, math.pi / 2, 0), 24)
pts = [(-1.0 + i * 0.02, 0.08 * math.cos(i * 0.5), 0.08 * math.sin(i * 0.5)) for i in range(100)]
HELIX = tube_path("helix", pts, 0.018, YEL, SCREW, 3)
ERECT = root("erector"); ERECT.parent = TBM; ERECT.location = (-1.1, 0, 0)
box("erarm", (0.08, 0.08, 0.5), (0, 0, 0.25), YEL, ERECT, 0.01)
SEGNEW = root("segnew"); SEGNEW.parent = ERECT; SEGNEW.location = (0, 0, 0)
LAMPS = [sph(f"lamp{k}", 0.03, (x, -0.3, 0.42), LAMP, TBM) for k, x in enumerate((-0.8, 0.0, 0.8))]
crew = [person((x, 0.05, -0.38), TBM, WHITE, math.pi / 2) for x in (-0.2, 0.5)]
# concrete segment rings behind the machine (6 segments each, 1.5 m wide -> 0.15 here x2 scale)
def segment(name, parent, a0, a1, xw=0.28):
    vs = []; fs = []; n = 8
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        for r in (RAD * 1.0, RAD * 1.12):
            for x in (-xw / 2, xw / 2): vs.append((x, r * math.cos(a), r * math.sin(a)))
    for i in range(n):
        b = i * 4; c = (i + 1) * 4
        fs += [(b, b + 1, c + 1, c), (b + 2, c + 2, c + 3, b + 3), (b, c, c + 2, b + 2), (b + 1, b + 3, c + 3, c + 1)]
    fs += [(0, 2, 3, 1), (n * 4, n * 4 + 1, n * 4 + 3, n * 4 + 2)]
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return link(o, parent, SEGC)
RINGS = []
for k in range(7):
    R = root(f"ring{k}"); R.parent = CEN; R.location = (-1.25 - k * 0.3, 0, AX_Z)
    segs = [segment("seg", R, math.radians(j * 60 + 2), math.radians(j * 60 + 58)) for j in range(6)]
    RINGS.append((R, segs))
NEWSEG = segment("newseg", SEGNEW, math.radians(-28), math.radians(28)); NEWSEG.data.materials[0] = PICK; NEWSEG.location = (0, 0, -RAD * 1.06)
FOAMS = [sph(f"fm{k}", 0.05, (0, 0, 0), FOAM, CEN) for k in range(14)]
CHUNKS = [box(f"ck{k}", (0.06, 0.06, 0.05), (0, 0, 0), SOIL2, CEN, 0.01) for k in range(10)]
box("face", (0.08, 1.2, 1.4), (2.15, 0.25, AX_Z), SOIL2, CEN, 0.02)   # soil face ahead of the cutter

ZD = {"map": -45, "time": 45}
def Z(k): return root("z_" + k, zone_at(ZD[k]), math.radians(ZD[k] + 90))
# ================= Z1: a map of the Jakarta tunnel: two routes, four mini TBMs meet at Setiabudi station =================
Z1 = Z("map"); slab("z1s", Z1, 5.0, 3.4)
for k in range(40):
    x = random.uniform(-2.2, 2.2); y = random.uniform(-1.3, 1.4)
    if abs(y - 0.0) < 0.25: continue
    hh = random.choice((0.08, 0.14, 0.2, 0.3)); box("blk", (0.22, 0.22, hh), (x, y, 0.12 + hh / 2), (GRAPH, GREYP, WHITE)[k % 3], Z1, 0.01)
for dy in (-0.07, 0.07): tube_path("rt", [(-2.2, dy, 0.14), (2.2, dy, 0.14)], 0.02, ROUTE, Z1, 3)
ST = root("station"); ST.parent = Z1; ST.location = (0.25, 0, 0.12)
STB = box("stbox", (0.5, 0.5, 0.18), (0, 0, 0.09), STON, ST, 0.02); box("stroof", (0.56, 0.56, 0.03), (0, 0, 0.2), WHITE, ST, 0.01)
MINI = []
for k, (sx, dy) in enumerate(((-1, -0.07), (-1, 0.07), (1, -0.07), (1, 0.07))):
    R = root(f"mini{k}"); R.parent = Z1
    cyl("mb", 0.06, 0.28, (0, 0, 0), YEL, R, (0, math.pi / 2, 0), 20); cyl("mf", 0.065, 0.03, (-sx * 0.15, 0, 0), REDP, R, (0, math.pi / 2, 0), 20)
    MINI.append((R, sx, dy))
for k in range(2): person((-1.9 + k * 0.22, -1.3, 0.12), Z1, WHITE, math.pi / 2)
# ================= Z2: timeline: start Sep 2015, target Dec 2016 (white flag), done Feb 2017 (red flag) =================
Z2 = Z("time"); slab("z2s", Z2, 5.0, 3.2)
box("track", (3.8, 0.18, 0.06), (0, 0, 0.15), GRAPH, Z2, 0.02)
FILL = box("fill", (1.0, 0.2, 0.08), (0, 0, 0.16), ROUTE, Z2, 0.02)
def flag(x, mat, h):
    cyl("pole", 0.02, h, (x, 0.0, 0.12 + h / 2), STEEL, Z2, verts=10); box("flag", (0.36, 0.02, 0.22), (x + 0.19, 0.0, 0.12 + h - 0.12), mat, Z2, 0.005)
X0, XT, XA = -1.8, 1.0, 1.55   # Sep 2015 .. Dec 2016 (15 months) .. Feb 2017 (+2)
flag(X0, WHITE, 0.6); flag(XT, WHITE, 0.9); flag(XA, PICK, 1.1)
GAP = box("gap", (XA - XT, 0.24, 0.1), ((XA + XT) / 2, 0, 0.17), PICK, Z2, 0.01)
for k in range(18): box("tick", (0.015, 0.12, 0.02), (X0 + k * (XA - X0) / 17, -0.16, 0.13), GREYP, Z2)
for k in range(2): person((-0.6 + k * 0.22, -1.2, 0.12), Z2, WHITE, math.pi / 2)

def hero_path(t):   # the shot target "hero" = centre of the cutterhead
    return zw(CH_, (0.15, 0, 0)), 0.0

def zc(Zr, x, y, z): return tuple(zw(Zr, (x, y, z)))
SHOTS = [
 (0.0, (2.6, -1.7, 1.3), "hero", (2.4, -1.4, 1.2), "hero", 40, 46, 1.8),
 (2.4, (0.3, -5.2, 1.6), (0.1, 0, 1.3), (0.2, -4.6, 1.5), (0.1, 0, 1.3), 30, 32, 2.4),
 (4.4, (-0.4, -2.4, 1.1), (0.2, 0, 1.0), (0.2, -2.2, 1.05), (0.3, 0, 1.0), 36, 38, 2.0),
 (6.2, (2.0, -1.6, 1.5), (1.8, 0, 1.0), (1.95, -1.3, 1.3), (1.8, 0, 1.0), 44, 48, 1.8),
 (10.6, (-0.5, -2.2, 1.3), (-0.9, 0, 1.0), (-0.7, -1.9, 1.2), (-0.9, 0, 1.0), 34, 36, 1.8),
 (13.95, (-1.8, -1.9, 1.3), (-1.8, 0, 1.0), (-1.6, -1.7, 1.2), (-1.7, 0, 1.0), 38, 40, 1.8),
 (16.4, (-1.2, -3.4, 1.4), (-0.5, 0, 1.0), (-0.4, -3.2, 1.3), (0.1, 0, 1.0), 30, 32, 2.2),
 (19.5, zc(Z1, 0, -3.4, 2.6), zc(Z1, 0, 0, 0.1), zc(Z1, 0, -2.9, 2.2), zc(Z1, 0, 0, 0.1), 30, 32, 2.4),
 (22.6, zc(Z1, 0.4, -1.6, 1.1), zc(Z1, 0.25, 0, 0.15), zc(Z1, 0.3, -1.3, 0.9), zc(Z1, 0.25, 0, 0.15), 40, 44, 1.8),
 (26.9, zc(Z2, 0.3, -2.6, 1.0), zc(Z2, 0.2, 0, 0.5), zc(Z2, 0.7, -2.2, 0.9), zc(Z2, 0.9, 0, 0.55), 32, 34, 2.2),
 (30.5, (0.8, -5.0, 2.2), (0.5, 0, 1.2), (1.2, -4.2, 1.8), (0.5, 0, 1.2), 30, 32, 2.4),
 (32.8, (2.9, -2.1, 1.45), "hero", (2.6, -1.7, 1.3), "hero", 36, 40, 1.8),
]
def pose(t):
    ANCH.clear()
    # machine advance: during "Tiga" shot it creeps forward, returns while the camera is on the map/timeline (loop-safe)
    t3 = wt("tiga") - 0.1; tback = wt("empat") + 0.3
    adv = 0.35 * ease((t - t3) / 3.2) * (1 - ease((t - tback) / 2.0))
    TBM.location.x = 0.2 + adv
    CH_.rotation_euler = (2 * math.pi * t / (TOTAL / 4), 0, 0)
    HELIX.rotation_euler = (2 * math.pi * t / (TOTAL / 8), 0, 0)
    # erector: places a new segment on "dua" (rotates up from below into ring position), resets later
    t2 = wt("dua") + 0.2; ue = ease((t - t2) / 1.6) * (1 - ease((t - tback) / 1.0))
    ERECT.rotation_euler = (math.radians(180) * ue, 0, 0); ERECT.location.x = -1.1
    # rings: number visible grows with the advance (a new ring appears at "cincin" 2nd mention)
    tc = wt("cincin", 1) - 0.2; extra = 1 if (t > tc and t < tback + 1.0) else 0
    for k, (R, segs) in enumerate(RINGS):
        R.location.x = -1.25 - k * 0.3 + adv; hide(R, k >= 6 + extra)
    # foam sprays from the cutter face, soil chunks fall into the screw
    for k, f in enumerate(FOAMS):
        u = ((t / (TOTAL / 17)) + k / 14) % 1.0; a = k * 2.4
        f.location = zw(CH_, (0.22 + 0.25 * u, 0.5 * (0.3 + u * 0.7) * math.cos(a + t * 2), 0.5 * (0.3 + u * 0.7) * math.sin(a + t * 2))); s = 0.6 + 1.1 * u * (1 - u); f.scale = (s, s, s)
    for k, c in enumerate(CHUNKS):
        u = ((t / (TOTAL / 13)) + k / 10) % 1.0
        c.location = zw(CH_, (-0.05 - 0.15 * u, 0.4 * math.sin(k * 1.7), 0.45 - 0.75 * u)); c.rotation_euler = (u * 4, k, u * 3)
    for k, L in enumerate(LAMPS): emis(LAMP, 5.0 + 0.6 * math.sin(t * 3))
    # map: mini TBMs creep toward the station from 2015 and arrive on "setiabudi"
    tm0 = wt("empat") - 0.2; tm1 = wt("setiabudi"); tm1 += 0.3
    um = ease((t - tm0) / max(tm1 - tm0, 0.5))
    for k, (R, sx, dy) in enumerate(MINI):
        x0 = sx * 2.05; x1 = 0.25 + sx * 0.38; R.location = (x0 + (x1 - x0) * um, dy, 0.2)
    emis(STON, 6.0 * ease((t - tm1) / 0.4))
    # timeline: fill runs Sep 2015 -> Feb 2017 on "faktanya"; the 2-month gap glows red
    tf = wt("faktanya") - 0.3; uf = ease((t - tf) / 1.4)
    L_ = (XA - X0) * max(uf, 0.01); FILL.scale = (L_, 1, 1); FILL.location.x = X0 + L_ / 2
    g = back((t - tf - 1.3) / 0.4); popscale(GAP, min(g, 1.05))
    ANCH["cutter"] = tuple(zw(CH_, (0.15, 0, RAD + 0.1))); ANCH["tbm"] = tuple(zw(TBM, (0, 0, RAD + 0.05))); ANCH["foam"] = tuple(zw(CH_, (0.4, -0.2, 0.3)))
    ANCH["seg"] = tuple(zw(ERECT, (0, -0.2, 0.5))); ANCH["ring"] = tuple(zw(RINGS[2][0], (0, -0.3, RAD + 0.15))); ANCH["jack"] = tuple(zw(TBM, (-0.6, -0.45, 0.1)))
    ANCH["street"] = tuple(zw(CEN, (-0.8, -0.3, 2.1))); ANCH["station"] = tuple(zw(ST, (0, 0, 0.35))); ANCH["minis"] = tuple(zw(MINI[0][0], (0, 0, 0.12)))
    ANCH["target"] = tuple(zw(Z2, (XT, 0, 1.02))); ANCH["actual"] = tuple(zw(Z2, (XA, 0, 1.22))); ANCH["start"] = tuple(zw(Z2, (X0, 0, 0.72)))
    shot_cam(t)

# ---------------- camera: SHOTS with hard cuts (reference playbook #4: a new hero shot every 2-4 s) ----------------
# each shot: (t_start, cam_from, tgt_from, cam_to, tgt_to, lens_from, lens_to, fstop); camera eases inside a shot and CUTS between shots.
bpy.ops.object.camera_add(); CAM = bpy.context.object; sc.camera = CAM
CAM.data.lens = 32; CAM.data.clip_end = 300; CAM.data.dof.use_dof = True; CAM.data.dof.aperture_fstop = 2.4
def look(cl, tg):
    CAM.location = cl; d = Vector(tg) - Vector(cl); CAM.rotation_euler = d.to_track_quat("-Z", "Y").to_euler(); CAM.data.dof.focus_distance = d.length
def zc(Zr, x, y, z): return tuple(zw(Zr, (x, y, z)))
def shot_cam(t):
    i = max(j for j in range(len(SHOTS)) if SHOTS[j][0] <= t) if t >= SHOTS[0][0] else 0
    t0 = SHOTS[i][0]; t1 = SHOTS[i + 1][0] if i + 1 < len(SHOTS) else TOTAL
    s = SHOTS[i]; u = clamp((t - t0) / max(t1 - t0, 0.01)); e = u * u * (3 - 2 * u) * 0.6 + u * 0.4
    def V(x): return hero_path(t)[0] + Vector((0, 0, 0.02)) if x == "hero" else Vector(x)
    cl = V(s[1]).lerp(V(s[3]), e); tg = V(s[2]).lerp(V(s[4]), e)
    look(cl, tg); CAM.data.lens = s[5] + (s[6] - s[5]) * e; CAM.data.dof.aperture_fstop = s[7]

def anchors_px():
    from bpy_extras.object_utils import world_to_camera_view
    bpy.context.view_layer.update(); out = {}
    for k, v in ANCH.items():
        c = world_to_camera_view(sc, CAM, Vector(v))
        if c.z > 0: out[k] = [round(c.x * 1080, 1), round((1 - c.y) * 1920, 1)]
    return out
if MODE == "test":
    import time
    os.makedirs("/home/claude/bor/test", exist_ok=True)
    for tt in A[1:]:
        t = float(tt); pose(t); sc.render.filepath = f"/home/claude/bor/test/t_{t:05.2f}.png"
        t0 = time.time(); bpy.ops.render.render(write_still=True); print("T", t, round(time.time() - t0, 2))
elif MODE == "render":
    os.makedirs(OUT, exist_ok=True); os.makedirs("/home/claude/bor/anch", exist_ok=True)
    for fi in range(int(A[1]), int(A[2]), int(A[3]) if len(A) > 3 else 1):
        path = f"{OUT}/f_{fi:05d}.png"
        if os.path.exists(path): continue
        pose(fi / FPS); json.dump(anchors_px(), open(f"/home/claude/bor/anch/a_{fi:05d}.json", "w"))
        sc.render.filepath = path; bpy.ops.render.render(write_still=True)
