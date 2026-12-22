# ---------------- #18 "Tsunami secepat pesawat jet": sea cross-section with a travelling wave + jet, Aceh 51 m column, receding-water beach + run to high ground ----------------
def W(i): return WORDS[i][1]
fnt = bpy.data.fonts.load("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf")
def text3d(txt, size, ext, mat, parent, loc, rot=(math.pi / 2, 0, 0)):
    cu = bpy.data.curves.new("txt", "FONT"); cu.body = txt; cu.font = fnt; cu.size = size; cu.extrude = ext; cu.bevel_depth = 0.008; cu.align_x = "CENTER"
    o = bpy.data.objects.new("txt", cu); bpy.context.collection.objects.link(o); cu.materials.append(mat); o.location = loc; o.rotation_euler = rot; o.parent = parent; return o
WATER = M("water", (0.08, 0.45, 0.75), 0.08, 0.0, (0.05, 0.35, 0.7), 0.5, alpha=0.62); SAND = M("sand", (0.78, 0.62, 0.40), 0.8); ROCK = M("rock", (0.30, 0.27, 0.25), 0.8)
FOAM = M("foam", (0.9, 0.95, 1.0), 0.4, 0.0, (0.8, 0.9, 1.0), 1.2); JETM = M("jetm", (0.88, 0.88, 0.9), 0.3, 0.4); LEAF = M("leaf", (0.12, 0.45, 0.18), 0.6)
FISH = M("fish", (1.0, 0.5, 0.1), 0.4, 0.0, (1.0, 0.4, 0.05), 0.8); HOUSE = M("house", (0.9, 0.85, 0.78), 0.6); ROOF = M("roof", (0.7, 0.2, 0.12), 0.6)
NUMR = M("numr", (0.9, 0.05, 0.07), 0.35, 0.0, (1.0, 0.05, 0.07), 0.8); NUMW = M("numw", (0.9, 0.9, 0.9), 0.4, 0.0, (0.9, 0.9, 0.9), 0.6)
SEA = 2.3; X0, X1 = -3.2, 3.2; NX = 161; XS = [X0 + (X1 - X0) * i / (NX - 1) for i in range(NX)]
def bed(x):
    if x < 0.3: return 0.4
    if x < 2.55: u = (x - 0.3) / 2.25; return 0.4 + 1.9 * u * u * (3 - 2 * u)
    return SEA + (x - 2.55) * 0.5
def slabmesh(name, zt_list, zb_list, mat, parent):
    vs = []; fs = []
    for i, x in enumerate(XS): vs += [(x, -0.5, zt_list[i]), (x, 0.5, zt_list[i]), (x, -0.5, zb_list[i]), (x, 0.5, zb_list[i])]
    for i in range(NX - 1):
        a = 4 * i; b = 4 * (i + 1)
        fs += [(a, b, b + 1, a + 1), (a + 2, a, b, b + 2)[::-1], (a + 1, b + 1, b + 3, a + 3)[::-1], (a + 2, b + 2, b + 3, a + 3)[::-1]]
    fs += [(0, 1, 3, 2), (4 * (NX - 1), 4 * (NX - 1) + 2, 4 * (NX - 1) + 3, 4 * (NX - 1) + 1)]
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    for p in me.polygons: p.use_smooth = True
    return link(o, parent, mat), me
# ================= CENTRE: the sea cross-section =================
CEN = root("cen"); box("tankbase", (6.9, 1.5, 0.16), (0, 0, 0.08), ZSLAB, CEN, bevel=0.04); box("rim", (6.9, 0.03, 0.02), (0, -0.74, 0.16), REDG, CEN)
BEDO, BEDM = slabmesh("seabed", [bed(x) for x in XS], [0.16] * NX, SAND, CEN)
WATO, WATM = slabmesh("water", [SEA] * NX, [bed(x) for x in XS], WATER, CEN)
for k in range(9): sph("rk", random.uniform(0.08, 0.16), (random.uniform(-3, 2.2), random.uniform(-0.4, 0.4), bed(0) + 0.05 if k < 4 else 1.2), ROCK, CEN)
for k, x in enumerate((2.75, 2.95, 3.12)):
    z = bed(x); box("h", (0.13, 0.16, 0.11), (x, -0.15 + 0.2 * (k % 2), z + 0.055), HOUSE, CEN); box("r", (0.15, 0.18, 0.03), (x, -0.15 + 0.2 * (k % 2), z + 0.125), ROOF, CEN)
PALM = root("palm", (2.85, 0.3, bed(2.85))); PALM.parent = CEN; tube_path("trunk", smooth([(0, 0, 0), (0.03, 0, 0.18), (0.08, 0, 0.36)], 6), 0.018, WOOD, PALM, 4)
for k in range(6): a = k * math.pi / 3; tube_path("lf", smooth([(0.08, 0, 0.36), (0.08 + 0.1 * math.cos(a), 0.1 * math.sin(a), 0.4), (0.08 + 0.18 * math.cos(a), 0.18 * math.sin(a), 0.33)], 5), 0.012, LEAF, PALM, 3)
JET = root("jet"); JET.parent = CEN
cyl("fus", 0.07, 0.62, (0, 0, 0), JETM, JET, rot=(0, math.pi / 2, 0), verts=24); sph("nose", 0.07, (0.31, 0, 0), JETM, JET).scale = (1.8, 1, 1)
box("wing", (0.2, 0.75, 0.02), (0.0, 0, -0.01), JETM, JET, bevel=0.01); box("tail", (0.1, 0.02, 0.16), (-0.28, 0, 0.08), JETM, JET); box("stab", (0.08, 0.28, 0.015), (-0.29, 0, 0.02), JETM, JET)
for sy in (-1, 1): cyl("eng", 0.03, 0.1, (0.03, sy * 0.18, -0.05), DSTEEL, JET, rot=(0, math.pi / 2, 0), verts=12)
RUL = box("ruler", (0.03, 0.03, 0.1), (-2.0, -0.52, SEA + 0.05), REDG, CEN)
FOAMS = [ico(f"fm{k}", 0.03, FOAM, CEN) for k in range(18)]
# ================= ZONES =================
ZD = {"aceh": -60, "surut": -120}
def Z(k): return root("z_" + k, zone_at(ZD[k], 9.5), math.radians(ZD[k] + 90))
Z1 = Z("aceh"); slab("z1s", Z1, 4.0, 3.0)
COL = box("col", (0.6, 0.6, 1.0), (0.45, 0.2, 0.62), WATER, Z1, bevel=0.03); COL.scale.z = 0.01
ONE = box("one", (0.6, 0.6, 0.05), (-0.65, 0.2, 0.145), REDG, Z1)
T51 = text3d("51 m", 0.3, 0.03, NUMW, Z1, (0.45, -0.15, 3.0)); text3d("1 m", 0.22, 0.03, NUMR, Z1, (-0.65, -0.15, 0.3))
for k, x in enumerate((-1.35, -1.05)): box("h", (0.22, 0.22, 0.35), (x, 0.3, 0.295), HOUSE, Z1); box("r", (0.26, 0.26, 0.05), (x, 0.3, 0.495), ROOF, Z1)
Z2 = Z("surut"); slab("z2s", Z2, 4.2, 3.2)
box("sbed", (3.4, 1.6, 0.3), (-0.5, 0.0, 0.27), SAND, Z2, bevel=0.05)
HILL = sph("hill", 1.0, (1.45, 0.1, 0.12), LEAF, Z2); HILL.scale = (0.9, 0.85, 0.75)
SW = box("swater", (2.6, 1.55, 1.0), (-0.9, 0.0, 0.42), WATER, Z2); SW.scale.z = 0.4
FI = []
for k in range(4):
    F_ = root(f"fish{k}", (-1.6 + 0.5 * k, -0.3 + 0.2 * (k % 2), 0.47), random.uniform(0, 6)); F_.parent = Z2
    b_ = sph("fb", 0.07, (0, 0, 0), FISH, F_); b_.scale = (1.6, 0.6, 0.9); bpy.ops.mesh.primitive_cone_add(radius1=0.06, depth=0.08, location=(-0.13, 0, 0), rotation=(0, math.pi / 2, 0)); link(bpy.context.object, F_, FISH); FI.append(F_)
RUNP = smooth([(0.55, -0.5, 0.45), (0.75, -0.5, 0.55), (0.9, -0.45, 0.75), (1.35, -0.25, 0.86)], 10)
tube_path("arrow", RUNP, 0.025, REDG, Z2, 4); bpy.ops.mesh.primitive_cone_add(radius1=0.06, depth=0.14, location=RUNP[-1], rotation=(0, math.radians(70), math.radians(20))); link(bpy.context.object, Z2, REDG)
RD = root("rd"); RD.parent = Z2
lathe("rdb", [(0.5, 0.0), (0.54, 0.04), (0.5, 0.35), (0.42, 0.75), (0.36, 1.05), (0.30, 1.25), (0.19, 1.38)], GKID, RD)
RDH = root("rdh"); RDH.parent = RD; RDH.location = (0, 0, 1.62); sph("face", 0.30, (0, -0.045, 0), SKIN, RDH); fr_ = piv("fr", RDH, (0, -0.045, 0)); face(fr_, 0.30)
sph("hair", 0.315, (0, 0.05, 0.07), HAIR, RDH).scale = (1, 0.95, 0.92); RD.scale = (0.14, 0.14, 0.14)

V = 0.31; TA = W(15) - 0.3; TB = W(24) - 0.2; TE = TOTAL - 3.4
def xc(t):
    if t >= TE: return -1.9 - V * (TOTAL - t)
    if t < TA: return -1.9 + V * t
    xa = -1.9 + V * TA
    if t < TB: return xa + (2.5 - xa) * (t - TA) / (TB - TA)
    return 2.5 + 0.45 * eout((t - TB) / 1.4)
def amp(t):
    x = xc(t); a = 0.25 + 0.9 * clamp((x - 0.55) / 1.95) ** 2
    if t > TB + 1.4: a *= 1 - ease((t - TB - 1.4) / 1.2)
    if TB + 2.6 < t < TE: a = 0.0
    if t >= TE: a *= ease((t - TE) / 1.0)
    return a
def hero_path(t): return zw(CEN, (xc(t), 0, SEA)), 0.0
def zc(Zr, x, y, z): return tuple(zw(Zr, (x, y, z)))
bpy.context.view_layer.update()
SHOTS = [
 (0.0, (-1.2, -6.2, 4.3), (-1.5, 0, 2.7), (-1.0, -5.8, 4.2), (-1.25, 0, 2.7), 30, 31, 2.8),                     # deep wave + jet above (claim)
 (W(5) - 0.3, (-1.0, -1.7, 2.6), "hero", (-0.6, -1.5, 2.55), "hero", 38, 42, 2.0),                                  # macro: small hump, 1 m ruler
 (TA, (0.3, -4.8, 3.9), (1.2, 0, 2.4), (1.0, -4.4, 3.7), (1.8, 0, 2.4), 30, 32, 2.4),                                # wave nears the shore, jet flies ahead
 (W(21) - 0.3, (3.0, -1.9, 2.55), (2.3, 0, 2.6), (3.3, -1.6, 2.5), (2.6, 0, 2.7), 32, 34, 2.0),                     # low angle at the beach, wave rises
 (TB - 0.1, zc(Z1, -0.5, -4.1, 2.0), zc(Z1, 0.0, 0.2, 1.4), zc(Z1, -0.2, -3.7, 2.2), zc(Z1, 0.0, 0.2, 1.6), 30, 31, 2.8),   # Aceh: 51 m vs 1 m
 (W(31) - 0.3, zc(Z2, -0.2, -3.5, 2.0), zc(Z2, 0.0, 0.0, 0.5), zc(Z2, -0.5, -3.1, 1.8), zc(Z2, -0.3, 0.0, 0.45), 30, 32, 2.6),  # water recedes, fish exposed
 (W(37) - 0.3, zc(Z2, 1.5, -2.1, 1.3), zc(Z2, 0.8, -0.3, 0.7), zc(Z2, 1.9, -1.8, 1.4), zc(Z2, 1.2, -0.2, 0.85), 34, 36, 2.2),   # run to high ground
 (TE, (-2.4, -4.6, 3.8), (-2.2, 0, 2.6), (-1.3, -6.0, 4.25), (-1.5, 0, 2.7), 30, 30, 2.8),                           # back into frame 0
]
def pose(t):
    ANCH.clear(); w = 2 * math.pi / TOTAL
    c = xc(t); A = amp(t); wd = 0.9 - 0.5 * clamp((c - 0.55) / 1.95)
    zt = []
    for i, x in enumerate(XS):
        e = A * math.exp(-((x - c) / wd) ** 2)
        if c > 1.2: e -= 0.4 * A * math.exp(-((x - c - 1.5 * wd) / wd) ** 2)
        e += 0.012 * math.sin(7 * x - w * 9 * t) + 0.008 * math.sin(13 * x + w * 14 * t)
        zb = bed(x); z = max(SEA + e, zb + 0.002); zt.append(z)
        for j in (0, 1): WATM.vertices[4 * i + j].co.z = z
    WATM.update()
    jx = (-1.9 + 0.55 * t) if t < TE else c
    JET.location = (jx, 0, SEA + 1.0); JET.rotation_euler = (0.04 * math.sin(w * 5 * t), 0, 0); hide(JET, jx > 3.7 or jx < -3.6 or W(21) - 0.3 < t < TE)
    RUL.location = (c, -0.53, SEA + 0.05); hide(RUL, not (W(5) - 0.5 < t < TA + 0.5))
    for k, o in enumerate(FOAMS):
        x = c - wd * 0.3 + 0.05 * (k % 6); o.location = (x, -0.45 + 0.9 * k / 17, SEA + A * math.exp(-((x - c) / wd) ** 2) + 0.03); hide(o, A < 0.05)
    ta = TB + 0.2; g = ease((t - ta) / 2.2) if t < TE else 0.0
    COL.scale.z = max(0.01, 2.55 * g); COL.location.z = 0.12 + 1.275 * g; T51.location.z = 0.2 + 2.55 * g + 0.1; hide(T51, g < 0.05)
    ts = W(34) - 0.2; s_ = ease((t - ts) / 1.5) if t < TE else 0.0
    SW.scale.z = 0.4 - 0.33 * s_; SW.location.z = 0.42 + (0.4 - 0.33 * s_) / 2 - 0.2
    for k, F_ in enumerate(FI): F_.rotation_euler.x = 0.4 * s_ * math.sin(w * (40 + 5 * k) * t)
    tr = W(37) - 0.4; r_ = ease((t - tr) / 1.8) if t < TE else 0.0
    RD.location = along(RUNP, r_) + Vector((0, 0, 0.0)) if r_ > 0 else Vector(RUNP[0]); RD.location.z += 0.02 * abs(math.sin(w * 60 * t)) * (0 < r_ < 1)
    ANCH["wave"] = tuple(zw(CEN, (c, -0.5, SEA + A + 0.1))); ANCH["jet"] = tuple(zw(JET, (0, 0, 0.15))); ANCH["ruler"] = tuple(zw(CEN, (c, -0.5, SEA + 0.12)))
    ANCH["beach"] = tuple(zw(CEN, (2.95, -0.3, bed(2.95) + 0.2))); ANCH["col"] = tuple(zw(Z1, (0.15, -0.1, 0.2 + 2.55 * g))); ANCH["house"] = tuple(zw(Z1, (-1.2, 0.2, 0.6)))
    ANCH["fish"] = tuple(zw(Z2, (-1.1, -0.3, 0.55))); ANCH["hill"] = tuple(zw(Z2, (1.35, -0.25, 1.0)))
    shot_cam(t)
