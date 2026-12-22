# ---------------- #16 "Pagi kamu 1,4 cm lebih tinggi": morning vs evening glass dolls at a ruler, disc squeeze macro, bed rehydration ----------------
BONE = M("bone", (0.93, 0.86, 0.74), 0.45); DISCM = M("discm", (0.25, 0.65, 1.0), 0.15, 0.0, (0.15, 0.55, 1.0), 2.2)
DROP = M("drop", (0.3, 0.75, 1.0), 0.1, 0.0, (0.25, 0.7, 1.0), 6.0)
SUNM = M("sunm", (1.0, 0.75, 0.2), 0.3, 0.0, (1.0, 0.62, 0.12), 9.0); MOONM = M("moonm", (0.8, 0.85, 1.0), 0.4, 0.0, (0.75, 0.82, 1.0), 2.5)
BOARD = M("board", (0.10, 0.09, 0.09), 0.5); TICK = M("tick", (0.85, 0.82, 0.78), 0.5, 0.0, (0.9, 0.88, 0.85), 0.6)
SHIRT2 = M("shirt2", (0.12, 0.3, 0.7), 0.55); BEDW = M("bedw", (0.85, 0.83, 0.8), 0.7); BLANK = M("blank", (0.62, 0.12, 0.18), 0.8)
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
    discs = []
    for k in range(8):
        z = 0.30 + k * 0.125; cyl("vert", 0.075, 0.08, (0, 0.05, z), BONE, R, verts=20)
        if k < 7: discs.append(cyl("disc", 0.068, 0.04, (0, 0.05, z + 0.0625), DISCM, R, verts=20))
    return R, H, discs
# ================= CENTRE: PAGI doll vs MALAM doll in front of a height ruler =================
CEN = root("cen"); cyl("cenbase", 2.2, 0.14, (0, 0, 0.07), ZSLAB, CEN, verts=96); torus("cenrim", 2.2, 0.016, (0, 0, 0.14), REDG, CEN)
box("board", (2.4, 0.06, 2.75), (0, 0.75, 1.52), BOARD, CEN)
for k in range(26):
    z = 0.25 + k * 0.1; L = 0.34 if k % 5 == 0 else 0.16
    box("tk", (L, 0.02, 0.012), (-1.2 + L / 2 + 0.02, 0.71, z), TICK, CEN); box("tk", (L, 0.02, 0.012), (1.2 - L / 2 - 0.02, 0.71, z), TICK, CEN)
S_AM, S_PM = 1.0, 0.93           # height difference exaggerated for the picture (real: ~1 %); on-screen note says "ilustrasi"
AM, AMH, AMD = doll("am", CEN, (-0.58, 0, 0.14), S_AM, GKID)
PM, PMH, PMD = doll("pm", CEN, (0.58, 0, 0.14), S_PM, GMOM, hijab=True)
for d in PMD: d.scale.z = 0.45
H_AM = 0.14 + 1.97 * S_AM; H_PM = 0.14 + 1.97 * S_PM
box("lam", (2.3, 0.03, 0.022), (0, 0.69, H_AM), REDG, CEN); box("lpm", (2.3, 0.03, 0.022), (0, 0.69, H_PM), CYAN, CEN)
for x in (-0.58, 0.58):
    pass
SUN = root("sun", (-0.58, 0.45, 2.75)); SUN.parent = CEN; sph("sunb", 0.16, (0, 0, 0), SUNM, SUN)
for k in range(10): a = k * math.pi / 5; box("ray", (0.09, 0.02, 0.025), (0.27 * math.cos(a), 0, 0.27 * math.sin(a)), SUNM, SUN, rot=(0, -a, 0))
MOON = root("moon", (0.58, 0.45, 2.62)); MOON.parent = CEN; sph("moonb", 0.15, (0, 0, 0), MOONM, MOON); sph("moonc", 0.13, (0.08, -0.06, 0.05), BOARD, MOON)
# ================= ZONES =================
ZD = {"disc": -40, "bed": -140}
def Z(k): return root("z_" + k, zone_at(ZD[k]), math.radians(ZD[k] + 90))
# Z1: two big vertebrae, the disc between them squeezes and loses water
Z1 = Z("disc"); slab("z1s", Z1)
V0 = root("v0", (0, 0.2, 0.12)); V0.parent = Z1
cyl("vlow", 0.5, 0.42, (0, 0, 0.33), BONE, V0, verts=64); box("splow", (0.16, 0.7, 0.26), (0, 0.6, 0.36), BONE, V0, bevel=0.06)
DISC = cyl("bigdisc", 0.47, 1.0, (0, 0, 0.67), DISCM, V0, verts=64)
NUC = sph("nuc", 0.3, (0, 0, 0.67), M("nucm", (0.4, 0.8, 1.0), 0.1, 0.0, (0.3, 0.75, 1.0), 5.0), V0)
VUP = root("vup"); VUP.parent = V0
cyl("vupc", 0.5, 0.42, (0, 0, 0.21), BONE, VUP, verts=64); box("spup", (0.16, 0.7, 0.26), (0, 0.6, 0.18), BONE, VUP, bevel=0.06)
ARW = root("arw"); ARW.parent = V0
cyl("arws", 0.06, 0.5, (0, 0, 0.25), REDG, ARW, verts=16); bpy.ops.mesh.primitive_cone_add(radius1=0.16, depth=0.24, location=(0, 0, -0.1), rotation=(math.pi, 0, 0)); link(bpy.context.object, ARW, REDG)
DR = []
for k in range(26):
    a = k * 2 * math.pi / 26 + random.uniform(-0.1, 0.1); DR.append((ico(f"dr{k}", random.uniform(0.035, 0.055), DROP, V0), a, random.uniform(0, 0.6), random.uniform(-0.05, 0.05)))
# Z2: bed, lying doll, discs swell again, drops fly back in, moon
Z2 = Z("bed"); slab("z2s", Z2, 4.2, 3.2)
box("bedf", (2.5, 1.3, 0.3), (0, 0.1, 0.27), WOOD, Z2, bevel=0.04); box("matt", (2.4, 1.2, 0.2), (0, 0.1, 0.52), BEDW, Z2, bevel=0.06)
box("headb", (0.1, 1.3, 0.8), (1.25, 0.1, 0.55), WOOD, Z2, bevel=0.03); pl = box("pillow", (0.45, 0.8, 0.14), (0.62, 0.15, 0.68), WHITE, Z2, bevel=0.06)
BD, BDH, BDD = doll("bd", Z2, (-0.75, -0.05, 1.03), 0.78, GKID)
BD.rotation_euler = (0, math.radians(90), 0)
box("blanket", (1.15, 1.25, 0.05), (-0.55, 0.12, 0.66), BLANK, Z2, bevel=0.02)
BMOON = root("bmoon", (-0.2, 0.9, 2.3)); BMOON.parent = Z2; sph("bmb", 0.22, (0, 0, 0), MOONM, BMOON); sph("bmc", 0.19, (0.11, -0.09, 0.07), BOARD, BMOON)
STARS = [ico(f"st{k}", 0.025, TICK, Z2) for k in range(14)]
for o in STARS: o.location = (random.uniform(-1.6, 1.6), random.uniform(0.7, 1.4), random.uniform(1.6, 2.8))
BDR = [(ico(f"bdr{k}", random.uniform(0.03, 0.045), DROP, Z2), random.uniform(0, 2 * math.pi), random.uniform(0, 1), k % 7) for k in range(22)]

def hero_path(t): return zw(AM, (0, 0, 1)), 0.0
def zc(Zr, x, y, z): return tuple(zw(Zr, (x, y, z)))
bpy.context.view_layer.update()
def SPINE(): return zw(BD, (0, 0.05, 0.8))
T1 = wt("malam") - 0.35; T2 = wt("antara") - 0.4; T3 = wt("bantalan") - 0.25; T4 = wt("seharian") - 0.3; T5 = wt("airnya") - 0.3
T6 = wt("satu") - 0.35; T7 = wt("menyusut") - 0.2; T8 = wt("saat") - 0.35; T9 = wt("bantalan", 2) - 0.3; T10 = wt("makanya") - 0.3
SHOTS = [
 (0.0, (0.0, -4.35, 1.75), (0.0, 0, 1.45), (0.0, -4.0, 1.7), (0.0, 0, 1.45), 30, 31, 2.8),                          # both dolls + red/cyan lines (claim)
 (T1, (0.9, -2.3, 2.3), (0.15, 0.4, 2.0), (0.7, -2.0, 2.25), (0.2, 0.4, 2.02), 36, 40, 2.0),                          # the gap between the two head lines
 (T2, (-0.95, -1.35, 1.2), (-0.58, 0.05, 0.8), (-0.85, -1.15, 1.05), (-0.58, 0.05, 0.75), 40, 44, 1.8),               # spine inside the glass morning doll
 (T3, zc(Z1, 0.9, -2.6, 1.55), zc(Z1, 0, 0.2, 0.75), zc(Z1, 0.6, -2.3, 1.35), zc(Z1, 0, 0.2, 0.72), 34, 36, 2.2),   # big vertebrae + disc
 (T4, zc(Z1, -0.7, -1.7, 0.75), zc(Z1, 0, 0.2, 0.72), zc(Z1, -0.45, -1.5, 0.7), zc(Z1, 0, 0.2, 0.7), 36, 40, 2.0),   # low angle, disc squashes
 (T5, zc(Z1, 1.5, -2.2, 1.2), zc(Z1, 0.4, 0.2, 0.62), zc(Z1, 1.65, -1.9, 1.1), zc(Z1, 0.45, 0.2, 0.62), 34, 36, 2.0),  # drops leaving
 (T6, (1.45, -2.4, 1.85), (0.58, 0.2, 1.6), (1.2, -2.15, 1.8), (0.58, 0.2, 1.62), 34, 36, 2.0),                        # evening doll + cyan line
 (T7, (-1.7, -2.2, 2.0), (0.0, 0.6, 1.95), (-1.45, -2.0, 1.95), (0.0, 0.6, 1.95), 36, 38, 2.2),                        # ruler gap from the side
 (T8, zc(Z2, -0.4, -3.4, 2.0), zc(Z2, 0, 0.2, 0.95), zc(Z2, -0.2, -3.0, 1.85), zc(Z2, 0, 0.2, 0.95), 32, 34, 2.4),   # bed, moon
 (T9, zc(Z2, -0.25, -1.55, 1.25), zc(Z2, -0.1, 0.0, 1.02), zc(Z2, 0.05, -1.35, 1.2), zc(Z2, 0.0, 0.0, 1.02), 40, 42, 1.8),  # spine swells, drops fly in
 (T10, (0.6, -3.2, 1.9), (0.0, 0, 1.5), (0.15, -4.2, 1.75), (0.0, 0, 1.45), 30, 30, 2.6),                             # pull back into frame 0
]
TS = wt("tertekan") - 0.6; TR = wt("menyerap") - 0.5
def pose(t):
    ANCH.clear(); w = 2 * math.pi / TOTAL
    sq = ease((t - TS) / 2.2) if t < TR else 1 - ease((t - TR) / 2.0)
    th = 0.26 - 0.11 * sq; DISC.scale.z = th; NUC.scale = (1 + 0.15 * sq, 1 + 0.15 * sq, max(0.3, (th - 0.04) / 0.26))
    VUP.location.z = 0.54 + th; NUC.location.z = 0.54 + th / 2; DISC.location.z = 0.54 + th / 2
    ARW.location = (0, 0, 0.54 + th + 0.42 + 0.35 + 0.05 * math.sin(w * 8 * t)); hide(ARW, not (TS - 0.4 < t < TR))
    for o, a, ph, dz in DR:
        p = clamp((t - TS - ph * 1.6) / 1.4); r = 0.47 + 0.9 * eout(p)
        o.location = (r * math.cos(a), r * math.sin(a), 0.54 + th / 2 + dz - 0.15 * p * p); hide(o, p <= 0 or p >= 1 or t > TR)
    sw = 0.45 + 0.55 * ease((t - TR) / 2.2) if t > TR - 0.1 else 0.45
    for d in BDD: d.scale.z = sw
    sp = SPINE()
    for o, a, ph, k in BDR:
        p = clamp((t - TR - ph * 1.5) / 1.1); r = 0.8 * (1 - eout(p))
        lz = 0.32 + 0.125 * k; c = zw(BD, (0, 0.05, lz))
        o.location = c + Vector((0.0, -r * math.cos(a), r * math.sin(a))); hide(o, p <= 0 or p >= 1)
    SUN.rotation_euler.y = 0.3 * w * t; MOON.location.z = 2.62 + 0.04 * math.sin(w * 3 * t)
    AMH.rotation_euler = (math.radians(6), math.radians(-6) + 0.03 * math.sin(w * 4 * t), math.radians(10)); PMH.rotation_euler = (math.radians(6), math.radians(7), math.radians(-12) + 0.03 * math.sin(w * 3 * t))
    for k, o in enumerate(STARS): o.scale = (0.025 * (1 + 0.4 * math.sin(w * (9 + k) * t + k)),) * 3
    ANCH["lam"] = tuple(zw(CEN, (-1.0, 0.69, H_AM + 0.02))); ANCH["lpm"] = tuple(zw(CEN, (1.0, 0.69, H_PM - 0.02))); ANCH["spine"] = tuple(zw(AM, (0.0, 0.05, 0.85)))
    ANCH["disc"] = tuple(zw(V0, (0.47, 0, 0.54 + th / 2))); ANCH["vert"] = tuple(zw(V0, (-0.5, 0, 0.33))); ANCH["drops"] = tuple(zw(V0, (1.0, -0.6, 0.6)))
    ANCH["bed"] = tuple(zw(BD, (0, 0.05, 0.8))); ANCH["moon"] = tuple(zw(BMOON, (0, 0, -0.3)))
    shot_cam(t)
