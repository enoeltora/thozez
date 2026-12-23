# ---------------- #20 "Jantungmu berdetak 100.000 kali sehari": glass doll with beating heart, bed, 4 spoons, 5.7 L cylinder, 2.6 billion tower ----------------
BEDW = M("bedw", (0.85, 0.83, 0.8), 0.7); BLANK = M("blank", (0.62, 0.12, 0.18), 0.8); MOONM = M("moonm", (0.8, 0.85, 1.0), 0.4, 0.0, (0.75, 0.82, 1.0), 2.5)
BOARD = M("board", (0.10, 0.09, 0.09), 0.5); TICK = M("tick", (0.85, 0.82, 0.78), 0.5, 0.0, (0.9, 0.88, 0.85), 0.6)
BLOODL = M("bloodl", (0.6, 0.02, 0.04), 0.15, 0.0, (0.9, 0.03, 0.05), 1.6); PULSE = M("pulse", (1.0, 0.2, 0.25), 0.3, 0.0, (1.0, 0.1, 0.15), 5.0, alpha=0.6)
SIGN = M("sign", (0.93, 0.92, 0.88), 0.5); SPOON = SILVER; DISCR = M("discr", (0.75, 0.05, 0.08), 0.35, 0.2, (0.8, 0.04, 0.06), 0.5)
fnt = bpy.data.fonts.load("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf")
def text3d(txt, size, ext, mat, parent, loc, rot=(math.pi / 2, 0, 0)):
    cu = bpy.data.curves.new("txt", "FONT"); cu.body = txt; cu.font = fnt; cu.size = size; cu.extrude = ext; cu.bevel_depth = 0.006; cu.align_x = "CENTER"
    o = bpy.data.objects.new("txt", cu); bpy.context.collection.objects.link(o); cu.materials.append(mat); o.location = loc; o.rotation_euler = rot; o.parent = parent; return o
def doll(name, parent, loc, s, glass, hijab=False, rz=0.0):
    R = root(name, loc, rz); R.parent = parent; R.scale = (s, s, s)
    lathe(name + "b", [(0.50, 0.0), (0.54, 0.04), (0.50, 0.35), (0.42, 0.75), (0.36, 1.05), (0.30, 1.25), (0.19, 1.38)], glass, R)
    H = root(name + "h"); H.parent = R; H.location = (0, 0, 1.62)
    sph("face", 0.30, (0, -0.045, 0), SKIN, H); fr = piv("fr", H, (0, -0.045, 0)); face(fr, 0.30)
    if hijab:
        hj = sph("hij", 0.36, (0, 0.05, 0.03), HIJ, H); hj.scale = (1.0, 0.95, 1.04)
        torus("hijr", 0.285, 0.055, (0, -0.15, 0.0), HIJ, H, (math.pi / 2, 0, 0)).scale = (1.0, 1.08, 1.0)
    else:
        hh = sph("hair", 0.315, (0, 0.05, 0.07), HAIR, H); hh.scale = (1, 0.95, 0.92)
    return R, H
NB = max(1, round(TOTAL * 70 / 60)); BPS = NB / TOTAL      # ~70 beats per minute, periodic in TOTAL (seamless loop)
def beat(t):
    p = (t * BPS) % 1.0
    return math.exp(-((p - 0.06) / 0.045) ** 2) + 0.55 * math.exp(-((p - 0.24) / 0.05) ** 2)
# ================= CENTRE: glass doll, heart beating inside, pulse rings on the floor =================
CEN = root("cen"); cyl("cenbase", 2.2, 0.14, (0, 0, 0.07), ZSLAB, CEN, verts=96); torus("cenrim", 2.2, 0.016, (0, 0, 0.14), REDG, CEN)
KD, KDH = doll("kid", CEN, (0, 0, 0.14), 1.3, GKID)
HRT = heart(KD, 0.16, (0.06, -0.06, 1.08))
VEINS = [tube_path(f"vn{k}", smooth([(0.06, -0.06, 1.08), (0.15 * math.cos(a), 0.15 * math.sin(a) - 0.05, 0.75), (0.28 * math.cos(a), 0.28 * math.sin(a), 0.35)], 4), 0.012, VEIN, KD, 3) for k, a in enumerate((-2.2, -0.9, 3.6))]
PR = [torus(f"pr{k}", 1.0, 0.02, (0, 0, 0.16), PULSE, CEN) for k in range(3)]
# ================= ZONES =================
ZD = {"bed": 40, "spoon": -40, "lit": -140, "tower": 140}
def Z(k): return root("z_" + k, zone_at(ZD[k]), math.radians(ZD[k] + 90))
Z0 = Z("bed"); slab("z0s", Z0, 4.2, 3.2)
box("bedf", (2.5, 1.3, 0.3), (0, 0.1, 0.27), WOOD, Z0, bevel=0.04); box("matt", (2.4, 1.2, 0.2), (0, 0.1, 0.52), BEDW, Z0, bevel=0.06)
box("headb", (0.1, 1.3, 0.8), (1.25, 0.1, 0.55), WOOD, Z0, bevel=0.03); box("pillow", (0.45, 0.8, 0.14), (0.9, 0.15, 0.68), WHITE, Z0, bevel=0.06)
BD, BDH = doll("bd", Z0, (-0.75, -0.05, 1.0), 0.78, GKID); BD.rotation_euler = (0, math.radians(90), 0)
BHRT = heart(BD, 0.16, (0.06, -0.06, 1.08))
box("blanket", (1.15, 1.25, 0.05), (-0.65, 0.12, 0.66), BLANK, Z0, bevel=0.02)
BMOON = root("bmoon", (-0.2, 0.9, 2.3)); BMOON.parent = Z0; sph("bmb", 0.22, (0, 0, 0), MOONM, BMOON); sph("bmc", 0.19, (0.11, -0.09, 0.07), BOARD, BMOON)
# Z1: 4 tablespoons fill one by one (one beat = ~4 tbsp)
Z1 = Z("spoon"); slab("z1s", Z1)
SP = []
for k in range(4):
    S = root(f"sp{k}", (-1.2 + 0.8 * k, 0.0, 0.4)); S.parent = Z1
    b = sph("bowl", 0.26, (0, 0, 0), SPOON, S); b.scale = (1.0, 0.75, 0.38)
    box("handle", (0.07, 0.75, 0.04), (0, 0.55, 0.08), SPOON, S, bevel=0.015)
    cyl("spst", 0.03, 0.27, (0, 0.6, -0.12), STAND, S, verts=12)
    L = sph("liq", 0.22, (0, 0, 0.02), BLOODL, S); L.scale = (1.0, 0.72, 0.06); SP.append((S, L))
ZH = heart(Z1, 0.28, (0.0, 0.7, 1.75))
DROPS = [ico(f"d{k}", 0.06, BLOODL, Z1) for k in range(4)]
text3d("1 detak ≈ 4 sdm", 0.2, 0.025, SIGN, Z1, (0, -0.9, 0.14), (0, 0, 0))
# Z2: measuring cylinder fills to 5.7 L in one clock-minute
Z2 = Z("lit"); slab("z2s", Z2)
cyl("mcyl", 0.5, 2.3, (0, 0.2, 1.27), GLASS, Z2, verts=48); torus("mtop", 0.5, 0.02, (0, 0.2, 2.42), GLASS, Z2)
LQ = cyl("mliq", 0.47, 1.0, (0, 0.2, 0.62), BLOODL, Z2, verts=48)
for k in range(7):
    z = 0.12 + 0.35 * k; box("mt", (0.22, 0.02, 0.018), (-0.32, -0.29, z), TICK, Z2); text3d(f"{k}", 0.13, 0.01, SIGN, Z2, (-0.62, -0.3, z - 0.05))
text3d("5,7 L", 0.32, 0.04, REDG, Z2, (0, -0.32, 2.7))
CLK = root("clk", (1.2, 0.3, 1.2)); CLK.parent = Z2; torus("clr", 0.42, 0.03, (0, 0, 0), TICK, CLK, (math.pi / 2, 0, 0)); cyl("clf", 0.41, 0.02, (0, 0.03, 0), BOARD, CLK, rot=(math.pi / 2, 0, 0))
HAND = piv("hand", CLK, (0, -0.02, 0)); box("hd", (0.03, 0.02, 0.36), (0, 0, 0.16), REDG, HAND)
text3d("1 menit", 0.15, 0.015, SIGN, CLK, (0, -0.05, -0.62))
# Z3: tower of red beat-discs grows; "2,6 miliar" on top
Z3 = Z("tower"); slab("z3s", Z3)
TW = [cyl(f"tw{k}", 0.42 - 0.004 * k, 0.07, (0, 0.2, 0.17 + 0.085 * k), DISCR, Z3, verts=40) for k in range(34)]
TTXT = text3d("2,6 miliar", 0.34, 0.04, REDG, Z3, (0, 0.2, 3.3)); text3d("detak seumur hidup", 0.15, 0.015, SIGN, Z3, (0, -0.9, 0.14), (0, 0, 0))

def hero_path(t): return zw(HRT, (0, 0, 0)), 0.0
def zc(Zr, x, y, z): return tuple(zw(Zr, (x, y, z)))
bpy.context.view_layer.update()
def W(w, n=0, d=0.35): return max(0.0, wt(w, n) - d)
TB = W("bahkan"); T1 = W("satu"); T2 = W("dua"); T3 = W("tiga"); T3b = W("detak", 1); T4 = W("pegang"); T5 = W("hari"); T6 = W("totalnya")
SHOTS = [
 (0.0, (0.0, -3.9, 1.9), (0.0, 0, 1.55), (0.0, -3.6, 1.85), (0.0, 0, 1.55), 32, 33, 2.8),                                # doll + glowing heart (claim)
 (TB, zc(Z0, -2.7, -1.9, 1.7), zc(Z0, -0.1, 0.1, 0.95), zc(Z0, -2.4, -1.6, 1.6), zc(Z0, -0.1, 0.1, 0.95), 32, 34, 2.4),     # sleeping doll, heart still beats
 (T1, zc(Z1, 0.0, -3.1, 1.6), zc(Z1, 0, 0.1, 0.8), zc(Z1, 0.0, -2.7, 1.5), zc(Z1, 0, 0.1, 0.75), 32, 34, 2.4),           # 4 spoons fill
 (T2, zc(Z2, 0.7, -3.9, 2.1), zc(Z2, 0.45, 0.2, 1.6), zc(Z2, 0.5, -3.5, 2.0), zc(Z2, 0.4, 0.2, 1.6), 30, 32, 2.6),      # cylinder + clock
 (T3, zc(Z3, 0.8, -3.2, 1.0), zc(Z3, 0, 0.2, 1.4), zc(Z3, 0.6, -3.0, 1.6), zc(Z3, 0, 0.2, 2.2), 30, 32, 2.6),            # tower grows (tilt up)
 (T3b, zc(Z3, 0.3, -2.4, 3.2), zc(Z3, 0, 0.2, 3.1), zc(Z3, 0.15, -2.2, 3.25), zc(Z3, 0, 0.2, 3.2), 36, 38, 2.2),         # 2,6 miliar label
 (T4, (-0.6, -1.7, 1.8), (0.06, 0, 1.5), (-0.45, -1.45, 1.75), (0.06, 0, 1.52), 40, 44, 2.0),                             # hold your chest: heart close
 (T5, (1.6, -2.6, 1.3), (0.0, 0, 1.4), (1.2, -2.9, 1.5), (0.0, 0, 1.45), 32, 34, 2.4),                                    # low orbit, pulse rings
 (T6, (0.5, -3.3, 1.95), (0.0, 0, 1.55), (0.0, -3.9, 1.9), (0.0, 0, 1.55), 32, 32, 2.8),                                  # back into frame 0
]
def pose(t):
    ANCH.clear(); w = 2 * math.pi / TOTAL; b = beat(t)
    s = 1.0 + 0.16 * b; HRT.scale = (s, s, s); BHRT.scale = (s, s, s); ZH.scale = (s, s, s); emis(HEART, 1.2 + 4.0 * b)
    KDH.rotation_euler = (math.radians(5), 0.04 * math.sin(w * 3 * t), 0)
    for k, o in enumerate(PR):
        u = ((t * BPS) + k / 3) % 1.0; r = 0.5 + 1.6 * u; o.scale = (r, r, 1); hide(o, u > 0.9)
    # spoons: one beat fills all 4 in sequence during the spoon shot window, periodic elsewhere
    cyc = (t - T1) / 2.4 if T1 <= t < T2 + 0.5 else -1
    for k, (S, L) in enumerate(SP):
        f = clamp((cyc - 0.15 - 0.17 * k) / 0.15) if cyc >= 0 else (1.0 if t >= T2 + 0.5 and t < T6 else 0.0)
        L.scale = (1.0 * max(f, 0.01), 0.72 * max(f, 0.01), 0.06 + 0.3 * f); L.location.z = 0.02 + 0.06 * f; hide(L, f < 0.02)
        d = DROPS[k]; g = clamp((cyc - 0.17 * k) / 0.15) if cyc >= 0 else 0
        d.location = Vector((0.0, 0.7, 1.55)).lerp(Vector((-1.2 + 0.8 * k, 0.0, 0.5)), g); hide(d, not (0 < g < 1))
    m = clamp((t - T2) / 3.0) if t >= T2 else 0.0
    if t >= T6: m = 1 - ease((t - T6) / 0.6)
    lv = 0.05 + 2.0 * m; LQ.scale.z = lv; LQ.location.z = 0.13 + lv / 2; HAND.rotation_euler = (0, 2 * math.pi * m, 0)
    g3 = clamp((t - T3) / 2.6) if T3 <= t < T6 else (1.0 if T3 <= t else 0.0)
    if t >= T6: g3 = 0.0
    for k, o in enumerate(TW): hide(o, k >= int(g3 * len(TW) + 0.5))
    hide(TTXT, g3 < 0.85)
    ANCH["heart"] = tuple(zw(HRT, (0.3, 0, 0))); ANCH["doll"] = tuple(zw(KD, (0, 0, 2.0))); ANCH["bed"] = tuple(zw(BD, (0, 0.05, 1.1)))
    ANCH["spoon"] = tuple(zw(Z1, (1.2, 0, 0.75))); ANCH["cyl"] = tuple(zw(Z2, (0.5, 0.2, 1.0))); ANCH["clock"] = tuple(zw(CLK, (0, 0, 0.55)))
    ANCH["tower"] = tuple(zw(Z3, (0.5, 0.2, 1.5)))
    shot_cam(t)
