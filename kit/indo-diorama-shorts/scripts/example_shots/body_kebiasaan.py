# ---------------- #25 "Kebiasaan baru butuh 66 hari": doll + 66-day calendar wall, toppling "21" block, 18-tile row, 254-tile spiral, habit bars with one missed day ----------------
TON = M("ton", (1.0, 0.62, 0.15), 0.4, 0.0, (1.0, 0.45, 0.08), 3.2); TOFF = M("toff", (0.16, 0.16, 0.18), 0.6); BOARD = M("board", (0.05, 0.05, 0.06), 0.5)
SIGN = M("sign", (0.93, 0.92, 0.88), 0.5); BLOCK = M("block", (0.85, 0.84, 0.8), 0.5); GLASSW = M("glassw", (0.6, 0.85, 1.0), 0.05, 0.0, (0.2, 0.5, 0.8), 0.5, alpha=0.5)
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
def tile(name, parent, loc, s=0.2, flat=False):
    o = box(name, (s, s, 0.04) if flat else (s, 0.04, s), loc, TOFF, parent, bevel=0.012 * s / 0.2); return o
def lit(o, on): o.active_material = TON if on else TOFF
# ================= CENTRE: doll in front of a 66-day calendar wall, "21" block =================
CEN = root("cen"); cyl("cenbase", 2.4, 0.14, (0, 0, 0.07), ZSLAB, CEN, verts=96); torus("cenrim", 2.4, 0.016, (0, 0, 0.14), REDG, CEN)
box("board", (3.1, 0.08, 1.85), (0.2, 0.75, 1.75), BOARD, CEN, bevel=0.03)
for sx in (-1, 1): cyl("bleg", 0.04, 0.9, (0.2 + sx * 1.35, 0.78, 0.6), STAND, CEN, verts=12)
CT = [tile(f"ct{k}", CEN, (0.2 - 1.3 + 0.26 * (k % 11), 0.69, 2.4 - 0.26 * (k // 11))) for k in range(66)]
text3d("66 hari", 0.34, 0.04, REDG, CEN, (0.2, 0.7, 2.78))
KD, KDH = doll("kid", CEN, (-1.0, -0.45, 0.14), 1.05, GKID, hijab=True)
GL = root("gl"); GL.parent = KD; cyl("glc", 0.11, 0.3, (0, 0, 0), GLASSW, GL, verts=24); cyl("glw", 0.1, 0.18, (0, 0, -0.05), WATER, GL, verts=24)
B21 = root("b21", (1.25, -0.35, 0.14)); B21.parent = CEN
box("b21b", (0.7, 0.7, 0.7), (0, 0, 0.35), BLOCK, B21, bevel=0.05); text3d("21", 0.42, 0.03, REDP, B21, (0, -0.36, 0.2))
XM = root("xm", (1.25, -0.9, 0.5)); XM.parent = CEN
for a in (0.785, -0.785): box("xb", (0.75, 0.06, 0.1), (0, 0, 0), REDG, XM, rot=(0, a, 0))
# ================= ZONES =================
ZD = {"a": 0, "b": 80, "c": 160}
def Z(k): return root("z_" + k, zone_at(ZD[k]), math.radians(ZD[k] + 90))
ZA = Z("a"); slab("zas", ZA, 4.4, 2.6)
TA = [tile(f"ta{k}", ZA, (-1.7 + 0.2 * k, -0.2, 0.15), 0.16, True) for k in range(18)]
STAR = root("star", (1.95, -0.2, 0.55)); STAR.parent = ZA; torus("sr", 0.22, 0.04, (0, 0, 0), TON, STAR, (math.pi / 2, 0, 0)); sph("sc", 0.1, (0, 0, 0), TON, STAR)
text3d("18 hari", 0.3, 0.035, SIGN, ZA, (0, 0.6, 0.5)); DA, DAH = doll("da", ZA, (-1.9, 0.35, 0.12), 0.55, GKID)
ZB = Z("b"); slab("zbs", ZB, 4.4, 3.4)
TB_ = []
for k in range(254):
    a = 0.5 * math.sqrt(k * 9.0); r = 0.1 + 0.062 * a
    TB_.append(tile(f"tb{k}", ZB, (r * math.cos(a), r * math.sin(a) + 0.1, 0.15), 0.06, True))
text3d("254 hari", 0.3, 0.035, SIGN, ZB, (0, -1.45, 0.14), (0, 0, 0))
ZC = Z("c"); slab("zcs", ZC, 4.6, 2.8)
NBAR = 16; GAP = 7; BC = []
for k in range(NBAR):
    x = -1.6 + 0.21 * k
    if k == GAP:
        GX = root("gx", (x, 0, 0.35)); GX.parent = ZC
        for a in (0.785, -0.785): box("gxb", (0.22, 0.03, 0.04), (0, 0, 0), REDG, GX, rot=(0, a, 0))
        BC.append(None); continue
    BC.append(box(f"bc{k}", (0.15, 0.15, 1.0), (x, 0, 0.65), TON, ZC, bevel=0.01))
text3d("bolong 1 hari", 0.13, 0.015, REDG, ZC, (-1.6 + 0.21 * GAP, -0.25, 0.15), (0, 0, 0))
text3d("tetap naik", 0.24, 0.03, SIGN, ZC, (0.7, 0.3, 1.75))

def hero_path(t): return zw(KD, (0, 0, 1.6)), 0.0
def zc(Zr, x, y, z): return tuple(zw(Zr, (x, y, z)))
bpy.context.view_layer.update()
def W(w, n=0, d=0.35): return max(0.0, wt(w, n) - d)
TBK = W("bukan"); T1 = W("satu"); T2 = W("dua"); T3 = W("tiga"); TBL = W("bolong"); T4 = W("jadi"); T5 = W("kasih")
SHOTS = [
 (0.0, (0.15, -5.6, 2.1), (0.15, 0.4, 1.7), (0.15, -5.3, 2.07), (0.15, 0.4, 1.7), 33, 34, 3.2),                           # doll + full calendar (claim)
 (TBK, (0.9, -2.7, 1.25), (1.2, -0.4, 0.55), (0.7, -2.4, 1.15), (1.15, -0.5, 0.5), 34, 36, 2.4),                          # "21" block topples
 (T1, zc(ZA, -0.6, -3.0, 1.5), zc(ZA, -0.4, 0, 0.3), zc(ZA, 0.6, -2.8, 1.4), zc(ZA, 0.8, 0, 0.35), 30, 32, 2.6),         # 18 tiles
 (T2, zc(ZB, 0.0, -2.4, 3.2), zc(ZB, 0, 0.1, 0.1), zc(ZB, 0.0, -2.0, 2.7), zc(ZB, 0, 0.1, 0.1), 30, 32, 3.2),            # 254 spiral
 (T3, zc(ZC, -0.6, -3.4, 1.7), zc(ZC, -0.3, 0, 0.7), zc(ZC, 0.9, -3.2, 1.8), zc(ZC, 0.4, 0, 0.8), 30, 31, 2.6),          # bars with a gap
 (T4, (-2.4, -3.4, 1.95), (0.1, 0.4, 1.7), (-1.0, -4.6, 2.0), (0.1, 0.4, 1.72), 32, 35, 3.0),                            # back at the wall, it fills
 (T5, (-0.3, -5.5, 2.1), (0.15, 0.4, 1.7), (0.15, -5.6, 2.1), (0.15, 0.4, 1.7), 33, 33, 3.2),                           # into frame 0
]
def pose(t):
    ANCH.clear(); w = 2 * math.pi / TOTAL
    # centre wall: all 66 lit at frame 0 (payoff); off while the camera is away; fills 0 -> 66 from "Jadi" to the loop point
    if t < T1 + 1.0: n = 66
    elif t < T4: n = 0
    else: n = int(66 * clamp((t - T4 - 0.3) / (TOTAL - 0.8 - T4 - 0.3)) + 0.5)
    for k, o in enumerate(CT): lit(o, k < n)
    sip = max(0.0, math.sin(w * 8 * t)) ** 3
    GL.location = (0.42, -0.42 - 0.05 * sip, 0.9 + 0.35 * sip); GL.rotation_euler = (-0.5 * sip, 0, 0)
    KDH.rotation_euler = (math.radians(4) - 0.15 * sip, 0.05 * math.sin(w * 3 * t), 0)
    # "21" topples on "Bukan 21" (re-hook), X slams in; reset off-frame while the camera is at the zones
    f = ease((t - TBK - 0.45) / 0.6) if TBK <= t < T1 + 1.0 else 0.0
    B21.rotation_euler = (0, math.radians(90) * f, 0); B21.location = (1.25 + 0.35 * f, -0.35, 0.14)
    popscale(XM, back((t - TBK - 0.9) / 0.35) if TBK <= t < T1 + 1.0 else 0.0)
    # zone A: 18 tiles light, star pops
    g = clamp((t - T1 - 0.4) / (wt("hari", 1) - T1 + 0.2)) if T1 <= t < T2 + 1.0 else 0.0
    for k, o in enumerate(TA): lit(o, k < int(18 * g + 0.5))
    popscale(STAR, back((g - 0.98) / 0.02) if g > 0.98 else 0.0); STAR.rotation_euler = (0, 0, w * 4 * t)
    DA.location = (-1.9 + 3.4 * g, 0.35, 0.12)
    # zone B: 254 spiral fills
    g = clamp((t - T2 - 0.3) / 3.6) if T2 <= t < T3 + 1.0 else 0.0
    for k, o in enumerate(TB_): lit(o, k < int(254 * g + 0.5))
    # zone C: habit bars rise; the missed day is a gap, the curve keeps climbing
    g = clamp((t - T3 - 0.2) / 2.6) if T3 <= t < T4 + 1.0 else 0.0
    for k, o in enumerate(BC):
        if o is None: continue
        u = clamp(g * NBAR - k); h = (0.12 + 1.25 * (1 - math.exp(-k / 5.0))) * ease(u)
        o.scale.z = max(h, 0.01); o.location.z = 0.15 + max(h, 0.01) / 2; hide(o, h < 0.02)
    popscale(GX, back(g * NBAR - GAP) if g * NBAR > GAP else 0.0)
    ANCH["wall"] = tuple(zw(CEN, (1.2, 0.7, 2.1))); ANCH["doll"] = tuple(zw(KD, (0, 0, 2.0))); ANCH["b21"] = tuple(zw(CEN, (1.3, -0.35, 1.05)))
    ANCH["rowa"] = tuple(zw(ZA, (0.0, -0.2, 0.35))); ANCH["star"] = tuple(zw(ZA, (1.95, -0.2, 0.85))); ANCH["spiral"] = tuple(zw(ZB, (0.9, 0.1, 0.3)))
    ANCH["gap"] = tuple(zw(ZC, (-1.6 + 0.21 * GAP, 0, 0.6))); ANCH["bars"] = tuple(zw(ZC, (0.9, 0, 1.6)))
    shot_cam(t)
