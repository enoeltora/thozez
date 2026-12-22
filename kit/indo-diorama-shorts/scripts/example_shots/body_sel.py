# ---------------- #17 "Tubuhmu ganti 330 miliar sel sehari": glass doll in a stream of new cells, 100-cell grid (90 blood), marrow bone, 80-day wall ----------------
def W(i): return WORDS[i][1]
fnt = bpy.data.fonts.load("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf")
def text3d(txt, size, ext, mat, parent, loc, rot=(math.pi / 2, 0, 0)):
    cu = bpy.data.curves.new("txt", "FONT"); cu.body = txt; cu.font = fnt; cu.size = size; cu.extrude = ext; cu.bevel_depth = 0.008; cu.align_x = "CENTER"
    o = bpy.data.objects.new("txt", cu); bpy.context.collection.objects.link(o); cu.materials.append(mat); o.location = loc; o.rotation_euler = rot; o.parent = parent; return o
RBC = M("rbc", (0.85, 0.06, 0.08), 0.35, 0.0, (0.9, 0.05, 0.07), 1.6); OLD = M("old", (0.45, 0.42, 0.42), 0.6)
GUT = M("gut", (0.25, 0.85, 0.45), 0.4, 0.0, (0.2, 0.9, 0.4), 2.2); DIMT = M("dimt", (0.30, 0.25, 0.25), 0.6)
BONE = M("bone", (0.93, 0.86, 0.74), 0.45); MARROW = M("marrow", (0.6, 0.08, 0.1), 0.5, 0.0, (0.6, 0.05, 0.06), 0.6)
TILE = M("tile", (0.22, 0.2, 0.2), 0.5); TILEON = M("tileon", (1.0, 0.85, 0.7), 0.4, 0.0, (1.0, 0.75, 0.45), 1.4); BRAING = M("braing", (0.75, 0.7, 0.72), 0.5)
def doll(name, parent, loc, s, glass, rz=0.0):
    R = root(name, loc, rz); R.parent = parent; R.scale = (s, s, s)
    lathe(name + "b", [(0.50, 0.0), (0.54, 0.04), (0.50, 0.35), (0.42, 0.75), (0.36, 1.05), (0.30, 1.25), (0.19, 1.38)], glass, R)
    H = root(name + "h"); H.parent = R; H.location = (0, 0, 1.62)
    sph("face", 0.30, (0, -0.045, 0), SKIN, H); fr = piv("fr", H, (0, -0.045, 0)); face(fr, 0.30)
    hh = sph("hair", 0.315, (0, 0.05, 0.07), HAIR, H); hh.scale = (1, 0.95, 0.92)
    return R, H
def rbc(name, r, parent, mat=RBC):
    o = ico(name, r, mat, parent); o.scale = (r, r, 0.42 * r); return o
# ================= CENTRE: glass doll, cells flowing inside, new cells spiral around, old grey cells drift out =================
CEN = root("cen"); cyl("cenbase", 2.2, 0.14, (0, 0, 0.07), ZSLAB, CEN, verts=96); torus("cenrim", 2.2, 0.016, (0, 0, 0.14), REDG, CEN)
DO, DH = doll("do", CEN, (0, 0, 0.14), 1.0, GKID)
VL = [smooth([(0.0, -0.1, 0.4), (0.3, -0.12, 0.6), (0.28, -0.1, 1.05), (0.0, -0.12, 1.25), (-0.28, -0.1, 1.05), (-0.3, -0.12, 0.6)], 8, True),
      smooth([(0.0, 0.1, 0.3), (0.38, 0.0, 0.4), (0.3, 0.05, 0.9), (0.0, 0.15, 1.15), (-0.3, 0.05, 0.9), (-0.38, 0.0, 0.4)], 8, True)]
for P in VL: tube_path("vein", P, 0.012, VEIN, DO, 5)
INC = [(rbc(f"ic{k}", random.uniform(0.03, 0.04), DO), VL[k % 2], k / 30, random.choice((3, 4))) for k in range(30)]
SW = [(rbc(f"sw{k}", random.uniform(0.045, 0.065), CEN), random.uniform(0, 1), random.uniform(0.85, 1.6), random.uniform(0, 2 * math.pi), random.choice((1, 2))) for k in range(150)]
OLDC = [(rbc(f"oc{k}", 0.045, CEN, OLD), random.uniform(0, 2 * math.pi), random.uniform(0, 1), random.uniform(0.3, 1.5)) for k in range(22)]
BRN = sph("brn", 0.17, (0, 0.0, 0.05), BRAING, DH)
# ================= ZONES =================
ZD = {"grid": -40, "bone": -140, "cal": 140}
def Z(k): return root("z_" + k, zone_at(ZD[k]), math.radians(ZD[k] + 90))
# Z1: 100 cells, 90 become blood (red), 8 gut (green)
Z1 = Z("grid"); slab("z1s", Z1, 4.2, 3.4)
GRID = []
for k in range(100):
    o = rbc(f"g{k}", 0.13, Z1, DIMT); o.location = (-1.62 + 0.36 * (k % 10), -1.45 + 0.32 * (k // 10), 0.2); o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = DIMT; GRID.append(o)
order = list(range(100)); random.shuffle(order); RANK = {g: i for i, g in enumerate(order)}
# Z2: a cut bone, red marrow face, a stream of new red cells shoots out into a vessel
Z2 = Z("bone"); slab("z2s", Z2, 4.2, 3.2)
BN = root("bn", (-0.3, 0.2, 0.75)); BN.parent = Z2; BN.rotation_euler = (0, math.radians(90), math.radians(-25))
cyl("shaft", 0.42, 2.2, (0, 0, -0.6), BONE, BN, verts=64); sph("knob", 0.6, (0, 0, -1.75), BONE, BN).scale = (1, 1, 0.8)
cyl("mface", 0.34, 0.05, (0, 0, 0.51), MARROW, BN, verts=64); torus("cortex", 0.38, 0.045, (0, 0, 0.52), BONE, BN)
for k in range(26):
    a = random.uniform(0, 2 * math.pi); r = 0.3 * math.sqrt(random.uniform(0, 1)); sph("pore", 0.035, (r * math.cos(a), r * math.sin(a), 0.53), M("pore", (0.35, 0.03, 0.05), 0.6), BN)
MOUTH = zw(BN, (0, 0, 0.55))
SP = smooth([tuple(MOUTH), tuple(MOUTH + Vector((0.6, -0.2, 0.3))), tuple(MOUTH + Vector((1.3, 0.1, 0.5))), tuple(MOUTH + Vector((1.9, 0.4, 0.2))), tuple(MOUTH + Vector((2.3, 0.9, 0.3)))], 10)
bpy.context.view_layer.update(); MOUTH = zw(BN, (0, 0, 0.55))
SP = smooth([tuple(MOUTH), tuple(MOUTH + Vector((0.55, -0.25, 0.35))), tuple(MOUTH + Vector((1.2, -0.1, 0.6))), tuple(MOUTH + Vector((1.7, 0.4, 0.45))), tuple(MOUTH + Vector((2.0, 1.0, 0.5)))], 10)
VES = M("ves", (1.0, 0.45, 0.45), 0.1, 0.0, (0.5, 0.08, 0.08), 0.3, alpha=0.2)
tube_path("ves", SP[12:], 0.13, VES, None, 8)
STR = [(rbc(f"s{k}", random.uniform(0.04, 0.06), None), k / 60, Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1))) * 0.06) for k in range(60)]
# Z3: a wall of 80 day tiles that flip on one by one
Z3 = Z("cal"); slab("z3s", Z3, 4.2, 3.0)
box("wall", (3.4, 0.1, 2.0), (0, 0.6, 1.25), BOARD if "BOARD" in dir() else DSTEEL, Z3)
TL = []
for k in range(80):
    o = box(f"t{k}", (0.28, 0.04, 0.17), (-1.5 + 0.333 * (k % 10), 0.53, 2.05 - 0.215 * (k // 10)), TILE, Z3, bevel=0.02); o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = TILE; TL.append(o)
text3d("80 HARI", 0.32, 0.03, M("numr", (0.9, 0.05, 0.07), 0.35, 0.0, (1.0, 0.05, 0.07), 0.8), Z3, (0, 0.5, 2.35))
CD = doll("cd", Z3, (1.45, -0.6, 0.12), 0.55, GKID)[0]
CDC = [rbc(f"cdc{k}", 0.03, CD) for k in range(40)]
for k, o in enumerate(CDC): o.location = (random.uniform(-0.3, 0.3), random.uniform(-0.25, 0.25), random.uniform(0.15, 1.2))

def hero_path(t): return zw(DO, (0, 0, 1)), 0.0
def zc(Zr, x, y, z): return tuple(zw(Zr, (x, y, z)))
bpy.context.view_layer.update()
SHOTS = [
 (0.0, (0.0, -4.4, 1.8), (0.0, 0, 1.3), (0.0, -4.05, 1.75), (0.0, 0, 1.3), 30, 31, 2.8),                                 # doll inside a stream of new cells
 (W(7) - 0.3, (0.7, -1.6, 1.2), (0.05, 0, 0.85), (0.5, -1.35, 1.1), (0.05, 0, 0.85), 38, 42, 1.8),                       # macro: cells in the veins, old cells drift out
 (W(12) - 0.3, zc(Z1, 0.6, -3.9, 2.4), zc(Z1, 0.0, -0.1, 0.2), zc(Z1, 0.3, -3.5, 2.2), zc(Z1, 0.0, -0.1, 0.2), 30, 31, 2.8),  # 100 cells, 90 turn red
 (W(16) - 0.3, zc(Z2, 0.6, -3.2, 1.9), zc(Z2, 0.2, 0.2, 0.8), zc(Z2, 0.3, -2.8, 1.7), zc(Z2, 0.2, 0.2, 0.8), 32, 34, 2.4),   # bone + marrow
 (W(20) - 0.3, zc(Z2, 1.5, -1.6, 1.3), zc(Z2, 0.75, 0.2, 0.95), zc(Z2, 1.8, -1.3, 1.35), zc(Z2, 1.2, 0.4, 1.1), 36, 40, 2.0),  # stream of new cells
 (W(24) - 0.3, zc(Z1, -0.9, -3.1, 1.8), zc(Z1, 0.0, -0.1, 0.2), zc(Z1, -0.6, -2.8, 1.7), zc(Z1, 0.0, 0.0, 0.2), 34, 36, 2.0),  # grid: gut cells
 (W(28) - 0.3, zc(Z3, 0.0, -3.6, 1.6), zc(Z3, 0.0, 0.5, 1.4), zc(Z3, 0.3, -3.2, 1.55), zc(Z3, 0.1, 0.5, 1.4), 30, 31, 2.8),   # 80 day tiles
 (W(35) - 0.3, (0.75, -1.5, 1.9), (0.0, 0, 1.62), (0.5, -1.25, 1.85), (0.0, 0, 1.68), 38, 42, 1.8),                       # head: not everything is new
 (W(41) - 0.3, (0.6, -3.1, 1.9), (0.0, 0, 1.35), (0.1, -4.3, 1.8), (0.0, 0, 1.3), 30, 30, 2.6),                         # pull back into frame 0
]
def pose(t):
    ANCH.clear(); w = 2 * math.pi / TOTAL
    for o, P, ph, n in INC: o.location = along(P, ph + n * t / TOTAL); o.rotation_euler = (t * 2 + ph * 9, ph * 5, 0)
    for o, u0, r, a0, n in SW:
        u = (u0 + n * t / TOTAL) % 1.0; a = a0 + 2 * math.pi * 3 * u; rr = r * (0.75 + 0.25 * math.sin(math.pi * u))
        o.location = (rr * math.cos(a), rr * math.sin(a), 0.25 + 2.3 * u); o.rotation_euler = (a, u * 7, 0); s = 0.055 * min(1, 6 * u, 6 * (1 - u)); o.scale = (s, s, 0.42 * s)
    for o, a, ph, h in OLDC:
        u = (ph + 2 * t / TOTAL) % 1.0; r = 0.25 + 1.4 * u
        o.location = (r * math.cos(a), r * math.sin(a), 0.4 + h * 0.8 + 0.5 * u); s = 0.045 * (1 - u); o.scale = (s, s, 0.42 * s); hide(o, s < 0.004)
    tg = W(12) - 0.1; tu = W(25) - 0.2
    for k, o in enumerate(GRID):
        r = RANK[k]
        if r < 90: on = t > tg + r * 0.022; mat = RBC if on else DIMT; lift = 0.06 * math.sin(math.pi * clamp((t - tg - r * 0.022) / 0.3))
        elif r < 98: on = t > tu + (r - 90) * 0.08; mat = GUT if on else DIMT; lift = 0.08 * math.sin(math.pi * clamp((t - tu - (r - 90) * 0.08) / 0.3))
        else: mat = DIMT; lift = 0
        o.material_slots[0].material = mat; o.location.z = 0.2 + lift
    for o, ph, j in STR:
        u = (ph + 5 * t / TOTAL) % 1.0; o.location = along(SP, u) + j * (0.3 + u); o.rotation_euler = (u * 20, ph * 7, 0); s = 0.05 * min(1, 8 * u); o.scale = (s, s, 0.42 * s)
    tc = W(28) - 0.2; tc2 = W(34)
    for k, o in enumerate(TL): o.material_slots[0].material = TILEON if t > tc + (tc2 - tc) * k / 80 and t < TOTAL - 1.5 else TILE
    nn = int(40 * clamp((t - tc) / max(tc2 - tc, 0.1)))
    for k, o in enumerate(CDC): hide(o, k >= nn or t > TOTAL - 1.5)
    DH.rotation_euler = (math.radians(6), 0.04 * math.sin(w * 3 * t), math.radians(8) + 0.04 * math.sin(w * 4 * t))
    ANCH["swirl"] = tuple(zw(CEN, (0.95, 0, 2.0))); ANCH["veins"] = tuple(zw(DO, (0.3, -0.12, 0.6))); ANCH["old"] = tuple(zw(CEN, (-0.9, -0.3, 1.2)))
    ANCH["grid"] = tuple(zw(Z1, (0, -1.5, 0.3))); ANCH["marrow"] = tuple(MOUTH); ANCH["stream"] = tuple(along(SP, 0.6)); ANCH["gut"] = tuple(zw(Z1, (0.0, -1.5, 0.3)))
    ANCH["tiles"] = tuple(zw(Z3, (0, 0.5, 2.25))); ANCH["brain"] = tuple(zw(DH, (0, 0, 0.12)))
    shot_cam(t)
