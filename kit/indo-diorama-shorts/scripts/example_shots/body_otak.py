# ---------------- #24 "Otakmu makan 20% energimu": glass-head doll with glowing brain fed by energy streams, 50-block pictogram (2%), 5 plates (1 for the brain), resting vs thinking doll with equal meters ----------------
BRAING = M("braing", (0.85, 0.42, 0.48), 0.4, 0.0, (1.0, 0.35, 0.45), 1.0); BEDW = M("bedw", (0.85, 0.83, 0.8), 0.7); BLANK = M("blank", (0.62, 0.12, 0.18), 0.8)
SIGN = M("sign", (0.93, 0.92, 0.88), 0.5); PLATEM = M("platem", (0.9, 0.9, 0.88), 0.3); RICE = M("rice", (0.95, 0.93, 0.86), 0.6)
MEAT = M("meat", (0.45, 0.2, 0.08), 0.5); VEG = M("veg", (0.2, 0.55, 0.15), 0.6); EGGY = M("eggy", (1.0, 0.75, 0.2), 0.5)
BLOCK = M("block", (0.30, 0.30, 0.33), 0.5); BOOK = M("book", (0.15, 0.3, 0.6), 0.6); PAGE = M("page", (0.92, 0.9, 0.85), 0.7)
fnt = bpy.data.fonts.load("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf")
def text3d(txt, size, ext, mat, parent, loc, rot=(math.pi / 2, 0, 0)):
    cu = bpy.data.curves.new("txt", "FONT"); cu.body = txt; cu.font = fnt; cu.size = size; cu.extrude = ext; cu.bevel_depth = 0.006; cu.align_x = "CENTER"
    o = bpy.data.objects.new("txt", cu); bpy.context.collection.objects.link(o); cu.materials.append(mat); o.location = loc; o.rotation_euler = rot; o.parent = parent; return o
def hemi_mesh(sx):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=110, v_segments=72, radius=1.0)
    for v in bm.verts:
        p = v.co.copy(); q = Vector((p.x * 0.6 + sx * 7, p.y, p.z)); q += 0.35 * noise.noise_vector(q * 1.6)
        g = min(1.0, abs(noise.noise(q * 3.3)) * 6.5); r = 0.90 + 0.10 * math.sqrt(g); v.co = Vector((p.x * 0.33 * r + sx * 0.255, p.y * 0.74 * r, (p.z * 0.54 if p.z > 0 else p.z * 0.40) * r))
    me = bpy.data.meshes.new("hemi"); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(BRAING); return me
HME = [hemi_mesh(-1), hemi_mesh(1)]
def brain(parent, s, loc):
    B = root("brain"); B.parent = parent; B.location = loc; B.scale = (s, s, s)
    for me in HME:
        o = bpy.data.objects.new("hemi", me); bpy.context.collection.objects.link(o); o.parent = B
    cb = sph("cereb", 0.26, (0, 0.50, -0.30), BRAING, B); cb.scale = (1.4, 0.9, 0.7); return B
def gdoll(name, parent, loc, s, rz=0.0):   # glass doll with a GLASS head so the brain shows
    R = root(name, loc, rz); R.parent = parent; R.scale = (s, s, s)
    lathe(name + "b", [(0.50, 0.0), (0.54, 0.04), (0.50, 0.35), (0.42, 0.75), (0.36, 1.05), (0.30, 1.25), (0.19, 1.38)], GKID, R)
    H = root(name + "h"); H.parent = R; H.location = (0, 0, 1.68)
    sph("gh", 0.36, (0, 0, 0), GKID, H); fr = piv("fr", H, (0, -0.06, 0)); face(fr, 0.36)
    hh = sph("hair", 0.33, (0, 0.12, 0.16), HAIR, H); hh.scale = (1, 0.8, 0.6)
    Bn = brain(H, 0.42, (0, 0.02, 0.02)); return R, H, Bn
# ================= CENTRE: doll, glowing brain, energy streams from the body up into the head =================
CEN = root("cen"); cyl("cenbase", 2.2, 0.14, (0, 0, 0.07), ZSLAB, CEN, verts=96); torus("cenrim", 2.2, 0.016, (0, 0, 0.14), REDG, CEN)
KD, KDH, KB = gdoll("kid", CEN, (0, 0, 0.14), 1.3)
PATHS = [smooth([(0.30 * math.cos(a), 0.30 * math.sin(a), 0.15), (0.22 * math.cos(a), 0.22 * math.sin(a), 0.7), (0.12 * math.cos(a), 0.12 * math.sin(a), 1.2), (0.0, 0.0, 1.62)], 6) for a in (-2.3, -0.8, 0.8, 2.3)]
for k, P in enumerate(PATHS): tube_path(f"ep{k}", P, 0.008, VEIN, KD, 3)
NP = 7; EP = [[ico(f"e{k}{j}", 0.035, GCELL, KD) for j in range(NP)] for k in range(len(PATHS))]
ERATE = max(1, round(TOTAL * 0.45)) / TOTAL
# ================= ZONES =================
ZD = {"mass": -100, "plates": -20, "rest": 60}
def Z(k): return root("z_" + k, zone_at(ZD[k]), math.radians(ZD[k] + 90))
# Z0: 50 blocks = your body weight; 1 block = the brain (2%)
Z0 = Z("mass"); slab("z0s", Z0, 4.2, 3.0)
BLK = []
for k in range(50):
    x = -1.35 + 0.3 * (k % 10); y = -0.55 + 0.3 * (k // 10)
    if k == 44: BLK.append(brain(Z0, 0.22, (x, y, 0.3)))
    else: BLK.append(box(f"bk{k}", (0.22, 0.22, 0.22), (x, y, 0.24), BLOCK, Z0, bevel=0.03))
text3d("2% berat badan", 0.2, 0.025, SIGN, Z0, (0, -1.15, 0.14), (0, 0, 0))
LBL0 = text3d("1 dari 50", 0.24, 0.03, REDG, Z0, (0, 1.0, 0.9))
# Z1: 5 plates, the 5th rises to the brain
Z1 = Z("plates"); slab("z1s", Z1, 4.4, 3.0)
PL = []
for k in range(5):
    S = root(f"pl{k}", (-1.6 + 0.8 * k, -0.2, 0.2)); S.parent = Z1
    cyl("plate", 0.32, 0.04, (0, 0, 0), PLATEM, S, verts=40); torus("prim", 0.31, 0.015, (0, 0, 0.02), PLATEM, S)
    r = sph("rice", 0.13, (-0.08, 0.05, 0.06), RICE, S); r.scale = (1, 1, 0.6)
    sph("meat", 0.08, (0.11, 0.02, 0.05), MEAT, S).scale = (1.3, 1, 0.6); sph("veg", 0.06, (0.0, -0.13, 0.05), VEG, S); sph("egg", 0.05, (0.12, -0.1, 0.05), EGGY, S)
    PL.append(S)
PRING = torus("pring", 0.36, 0.018, (0, 0, 0.0), REDG, PL[4])
cyl("bst1", 0.04, 0.9, (1.6, 0.95, 0.6), STAND, Z1); PB = brain(Z1, 0.55, (1.6, 0.95, 1.35))
text3d("1 dari 5 piring", 0.2, 0.025, SIGN, Z1, (0, -1.15, 0.14), (0, 0, 0))
# Z2: resting doll on a bed (left) and thinking doll at a desk (right), two equal meters
Z2 = Z("rest"); slab("z2s", Z2, 5.0, 3.4)
box("bedf", (1.9, 1.0, 0.25), (-1.3, 0.2, 0.25), WOOD, Z2, bevel=0.04); box("matt", (1.85, 0.95, 0.16), (-1.3, 0.2, 0.44), BEDW, Z2, bevel=0.05)
box("pillow", (0.4, 0.7, 0.12), (-0.55, 0.2, 0.58), WHITE, Z2, bevel=0.05)
BD, BDH, BB = gdoll("bd", Z2, (-1.9, 0.18, 0.86), 0.62); BD.rotation_euler = (0, math.radians(90), 0)
box("blanket", (0.85, 0.98, 0.04), (-1.55, 0.22, 0.56), BLANK, Z2, bevel=0.02)
DD, DDH, DB = gdoll("dd", Z2, (1.3, 0.55, 0.12), 0.75)
box("desk", (1.3, 0.6, 0.06), (1.3, 0.0, 0.75), WOOD, Z2, bevel=0.02)
for sx in (-1, 1): box("leg", (0.05, 0.05, 0.7), (1.3 + sx * 0.6, 0.0, 0.38), WOOD, Z2)
BK = root("bk", (1.3, -0.05, 0.8)); BK.parent = Z2
for sx in (-1, 1): box("pg", (0.26, 0.34, 0.02), (sx * 0.14, 0, 0.0), PAGE, BK, rot=(0, sx * -0.18, 0))
box("cover", (0.56, 0.36, 0.01), (0, 0, -0.02), BOOK, BK)
BARS = []
for k, (x, lab) in enumerate(((0.05, "rebahan"), (0.6, "mikir keras"))):
    cyl("bbase", 0.14, 0.04, (x, -0.75, 0.16), STAND, Z2, verts=24)
    b = cyl(f"bar{k}", 0.11, 1.0, (x, -0.75, 0.68), BRAING, Z2, verts=24); BARS.append(b)
    text3d(lab, 0.12, 0.012, SIGN, Z2, (x, -1.0, 0.15), (0, 0, 0))

def hero_path(t): return zw(KB, (0, 0, 0)), 0.0
def zc(Zr, x, y, z): return tuple(zw(Zr, (x, y, z)))
bpy.context.view_layer.update()
def W(w, n=0, d=0.35): return max(0.0, wt(w, n) - d)
TP = W("padahal"); T1 = W("satu"); T1b = W("satu", 1); T2 = W("dua"); T3 = W("tiga"); T4 = W("jadi"); T5 = W("rebahan", 1)
SHOTS = [
 (0.0, (0.0, -2.8, 2.35), (0.0, 0, 2.15), (0.0, -2.55, 2.3), (0.0, 0, 2.12), 32, 34, 2.8),                               # doll, glowing brain (claim)
 (TP, zc(Z0, 0.0, -3.2, 2.0), zc(Z0, 0, 0.0, 0.35), zc(Z0, 0.3, -2.6, 1.6), zc(Z0, 0.3, 0.3, 0.35), 32, 36, 2.4),        # 50 blocks, 1 brain
 (T1, zc(Z1, 0.0, -3.3, 1.8), zc(Z1, 0, 0.1, 0.5), zc(Z1, 0.2, -3.0, 1.7), zc(Z1, 0.2, 0.1, 0.55), 30, 32, 2.6),        # 5 plates
 (T1b, zc(Z1, 1.0, -2.0, 1.4), zc(Z1, 1.5, 0.5, 1.0), zc(Z1, 1.2, -1.7, 1.45), zc(Z1, 1.6, 0.6, 1.1), 34, 38, 2.2),     # plate rises to the brain
 (T2, zc(Z2, -1.0, -2.4, 1.5), zc(Z2, -1.3, 0.2, 0.75), zc(Z2, -1.2, -2.1, 1.4), zc(Z2, -1.5, 0.2, 0.75), 34, 36, 2.2),  # resting doll
 (T3, zc(Z2, 0.8, -3.4, 1.75), zc(Z2, 0.7, 0.0, 0.95), zc(Z2, 0.5, -3.1, 1.65), zc(Z2, 0.5, -0.2, 0.9), 30, 32, 2.4),      # thinking doll + equal bars
 (T4, (2.2, -1.9, 1.8), (0.0, 0, 2.0), (1.2, -2.5, 2.0), (0.0, 0, 2.05), 32, 34, 2.4),                                    # back at centre, orbit
 (T5, (0.45, -2.8, 2.3), (0.0, 0, 2.1), (0.0, -2.8, 2.35), (0.0, 0, 2.15), 32, 32, 2.8),                               # into frame 0
]
def pose(t):
    ANCH.clear(); w = 2 * math.pi / TOTAL
    pulse = 0.5 + 0.5 * math.sin(w * 18 * t); emis(BRAING, 1.4 + 1.6 * pulse)
    KDH.rotation_euler = (math.radians(4), 0.05 * math.sin(w * 3 * t), 0)
    for k, P in enumerate(PATHS):
        for j, o in enumerate(EP[k]):
            u = (t * ERATE + j / NP + k * 0.13) % 1.0; o.location = along(P, u); s = 0.035 * (1 - 0.6 * u); o.scale = (s, s, s)
    # Z0: blocks pop in on "padahal" (re-hook), visible until the camera leaves
    for k, o in enumerate(BLK):
        g = back((t - TP - 0.15 - 0.012 * k) / 0.3) if TP <= t < T1 + 1.0 else 0.0
        popscale(o, g, (0.22, 0.22, 0.22) if k == 44 else (1, 1, 1))
    hide(LBL0, not (TP + 0.9 <= t < T1 + 1.0))
    # Z1: 5th plate lifts to the brain on "satu untuk otak"
    g = ease((t - T1b - 0.1) / 0.9) if T1b <= t < T2 + 0.8 else 0.0
    PL[4].location = Vector((1.6, -0.2, 0.2)).lerp(Vector((1.6, 0.55, 0.72)), g); hide(PRING, g < 0.05)
    # Z2: meters grow, nearly equal (rebahan 1.0, mikir keras 1.03: whole-brain use barely changes)
    for k, b in enumerate(BARS):
        h = (0.8 if k == 0 else 0.83) * (ease((t - T3 - 0.2 - 0.25 * k) / 0.8) if T3 <= t < T4 + 0.8 else 0.0)
        b.scale.z = max(h, 0.01); b.location.z = 0.18 + max(h, 0.01) / 2; hide(b, h < 0.02)
    DDH.rotation_euler = (math.radians(14), 0.0, 0.0); BDH.rotation_euler = (0, 0, 0.03 * math.sin(w * 2 * t))
    ANCH["brain"] = tuple(zw(KB, (0.35, 0, 0.1))); ANCH["doll"] = tuple(zw(KD, (0, 0, 2.2))); ANCH["body"] = tuple(zw(KD, (0.45, 0, 0.6)))
    ANCH["blocks"] = tuple(zw(Z0, (0, 0.0, 0.4))); ANCH["onebrain"] = tuple(zw(Z0, (1.05, 0.65, 0.45)))
    ANCH["plate"] = tuple(zw(PL[4], (0, 0, 0.1))); ANCH["pbrain"] = tuple(zw(PB, (0, 0, 0.4)))
    ANCH["bed"] = tuple(zw(BD, (0, 0, 2.0))); ANCH["desk"] = tuple(zw(DD, (0, 0, 2.3))); ANCH["bars"] = tuple(zw(Z2, (0.3, -0.75, 1.15)))
    shot_cam(t)
