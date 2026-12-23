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
# ---------------- #21 "Kamu berkedip 16.000 kali sehari": giant eye, book, rest / talk / read zones, 150-people pictogram ----------------
EYEW = M("eyew", (0.95, 0.94, 0.92), 0.15); IRIS = M("iris", (0.30, 0.15, 0.05), 0.3, 0.0, (0.35, 0.17, 0.05), 0.5)
PUP = M("pup", (0.005, 0.005, 0.006), 0.1); HL = M("hl", (1, 1, 1), 0.1, 0.0, (1, 1, 1), 9.0); LID = M("lid", (0.62, 0.38, 0.27), 0.55)
BOOKC = M("bookc", (0.62, 0.12, 0.18), 0.6); PAGE = M("page", (0.95, 0.92, 0.85), 0.7); BUB = M("bub", (0.95, 0.95, 0.95), 0.4)
BARG = M("barg", (0.9, 0.9, 0.95), 0.1, 0.0, (1, 1, 1), 0.3, alpha=0.22)
def eye(name, parent, loc, r):
    E = root(name); E.parent = parent; E.location = loc
    sph(name + "w", r, (0, 0, 0), EYEW, E)
    i = sph(name + "i", 0.42 * r, (0, -0.86 * r, 0), IRIS, E); i.scale = (1, 0.36, 1)
    p = sph(name + "p", 0.2 * r, (0, -0.93 * r, 0), PUP, E); p.scale = (1, 0.4, 1)
    sph(name + "h", 0.06 * r, (0.13 * r, -1.0 * r, 0.14 * r), HL, E)
    lids = []
    prof = [(1.05 * r * math.cos(a), 1.05 * r * math.sin(a)) for a in [math.pi / 2 * k / 10 for k in range(10)]] + [(0.01, 1.05 * r)]
    for k in range(2):
        pv = piv(name + f"lp{k}", E, (0, 0, 0)); lathe(name + f"l{k}", prof, LID, pv)
        if k == 0:
            for j in range(9):
                ph = math.radians(-64 + 16 * j); q = Vector((1.05 * r * math.sin(ph), -1.05 * r * math.cos(ph), 0))
                tube_path("lash", [tuple(q), tuple(q * 1.13 + Vector((0, 0, -0.04 * r)))], 0.012 * r, HAIR, pv, 2)
        lids.append(pv)
    return E, lids
def set_lids(lids, c):   # c = 0 open, 1 closed
    lids[0].rotation_euler = (math.radians(-35 + 80 * c), 0, 0); lids[1].rotation_euler = (math.radians(215 - 15 * c), 0, 0)
def blink(t, per, ph):
    u = (t - ph) % per; return clamp(1 - abs(u - 0.11) / 0.11)
# ================= CENTRE: giant eye on a plinth =================
CEN = root("cen"); cyl("cenbase", 2.2, 0.14, (0, 0, 0.07), ZSLAB, CEN, verts=96); torus("cenrim", 2.2, 0.016, (0, 0, 0.14), REDG, CEN)
cyl("estem", 0.08, 0.7, (0, 0, 0.5), STAND, CEN, verts=16)
BIG, BLIDS = eye("big", CEN, (0, 0, 1.55), 0.72)
BOOK = root("book"); BOOK.parent = CEN
for sx in (-1, 1):
    pg = piv("pg", BOOK, (0, 0, 0)); pg.rotation_euler = (0, sx * math.radians(-62), 0)
    box("cov", (0.62, 0.86, 0.025), (sx * 0.31, 0, 0), BOOKC, pg, bevel=0.01); box("pages", (0.58, 0.82, 0.05), (sx * 0.30, 0, 0.035), PAGE, pg, bevel=0.01)
BOOK.rotation_euler = (math.radians(-70), 0, 0)
RINGS = [torus(f"br{k}", 1.0, 0.012, (0, 0, 0), REDG, CEN, (math.pi / 2, 0, 0)) for k in range(2)]
# ================= ZONES =================
ZD = {"rest": 40, "talk": -40, "read": -140, "crowd": 140}
def Z(k): return root("z_" + k, zone_at(ZD[k]), math.radians(ZD[k] + 90))
Z0 = Z("rest"); slab("z0s", Z0)
D0, D0H = doll("d0", Z0, (0, 0.2, 0.12), 0.9, GKID); E0, L0 = eye("e0", Z0, (0, 0.2, 2.35), 0.24)
text3d("17 / menit", 0.24, 0.03, SIGN, Z0, (0, -1.0, 0.14), (0, 0, 0)); text3d("Diam", 0.2, 0.02, REDG, Z0, (0, 0.2, 2.75))
Z1 = Z("talk"); slab("z1s", Z1)
D1, _ = doll("d1", Z1, (-0.75, 0.2, 0.12), 0.85, GKID, rz=math.radians(-60)); D2, _ = doll("d2", Z1, (0.75, 0.2, 0.12), 0.85, GMOM, True, rz=math.radians(60))
E1, L1 = eye("e1", Z1, (0, 0.2, 2.3), 0.24); text3d("26 / menit", 0.24, 0.03, SIGN, Z1, (0, -1.0, 0.14), (0, 0, 0)); text3d("Ngobrol", 0.2, 0.02, REDG, Z1, (0, 0.2, 2.7))
BUBS = []
for k, (x, z) in enumerate(((-0.35, 1.95), (0.4, 2.0), (-0.2, 2.05))):
    b = root(f"bub{k}", (x, -0.1, z)); b.parent = Z1; s_ = sph("bb", 0.2, (0, 0, 0), BUB, b); s_.scale = (1.3, 0.5, 0.85)
    for j in range(3): sph("bd", 0.03, (-0.09 + 0.09 * j, -0.1, 0), BOARD, b)
    BUBS.append(b)
Z2 = Z("read"); slab("z2s", Z2)
D3, D3H = doll("d3", Z2, (-0.5, 0.25, 0.12), 0.9, GKID)
RB = root("rbook", (-0.5, -0.25, 1.15)); RB.parent = Z2; RB.rotation_euler = (math.radians(-60), 0, 0)
for sx in (-1, 1):
    pg = piv("pg", RB, (0, 0, 0)); pg.rotation_euler = (0, sx * math.radians(-62), 0)
    box("cov", (0.3, 0.42, 0.015), (sx * 0.15, 0, 0), BOOKC, pg, bevel=0.005); box("pages", (0.28, 0.4, 0.03), (sx * 0.145, 0, 0.02), PAGE, pg, bevel=0.005)
E3, L3 = eye("e3", Z2, (-0.5, 0.25, 2.35), 0.24); text3d("4,5 / menit", 0.24, 0.03, SIGN, Z2, (0, -1.0, 0.14), (0, 0, 0)); text3d("Membaca", 0.2, 0.02, REDG, Z2, (-0.5, 0.25, 2.75))
BG = cyl("barg", 0.22, 2.0, (0.75, 0.2, 1.12), BARG, Z2, verts=32); text3d("17", 0.22, 0.02, SIGN, Z2, (0.75, 0.2, 2.25))
BR = cyl("barr", 0.2, 1.0, (1.3, 0.2, 0.62), REDG, Z2, verts=32); BRT = text3d("4,5", 0.22, 0.02, REDG, Z2, (1.3, 0.2, 0.9))
Z3 = Z("crowd"); slab("z3s", Z3, 4.4, 3.2)
PB = lathe("pbody", [(0.07, 0.0), (0.075, 0.01), (0.06, 0.1), (0.04, 0.17), (0.02, 0.2)], GKID, Z3); PB.location = (99, 0, 0)
PPL = []
for k in range(150):
    i, j = k % 15, k // 15; x = -1.54 + 0.22 * i; y = -0.9 + 0.22 * j
    o = bpy.data.objects.new("pp", PB.data); bpy.context.collection.objects.link(o); o.parent = Z3; o.location = (x, y, 0.12)
    h = ico("ph", 0.045, SKIN, Z3); h.location = (x, y, 0.36); PPL.append((o, h, i + j))
text3d("150 orang", 0.3, 0.04, REDG, Z3, (0, 1.2, 0.9))
def hero_path(t): return zw(BIG, (0, 0, 0)), 0.0
def zc(Zr, x, y, z): return tuple(zw(Zr, (x, y, z)))
bpy.context.view_layer.update()
def W(w, n=0, d=0.35): return max(0.0, wt(w, n) - d)
TT = W("tapi"); T1 = W("satu"); T2 = W("dua"); T3 = W("tiga"); T4 = W("hampir", 1); T5 = W("itu"); T6 = W("totalnya")
SHOTS = [
 (0.0, (0.0, -3.3, 1.75), (0.0, 0, 1.85), (0.0, -3.0, 1.72), (0.0, 0, 1.85), 32, 34, 2.8),                               # giant eye blinking (claim)
 (TT, (0.9, -3.4, 1.3), (0.0, -0.6, 1.4), (0.6, -3.0, 1.25), (0.0, -0.6, 1.45), 32, 34, 2.6),                           # book flies up, eye stays wide open
 (T1, zc(Z0, 0.0, -3.4, 1.9), zc(Z0, 0, 0.2, 1.6), zc(Z0, 0.0, -3.0, 1.85), zc(Z0, 0, 0.2, 1.6), 32, 34, 2.4),          # rest
 (T2, zc(Z1, 0.3, -3.4, 1.9), zc(Z1, 0, 0.2, 1.6), zc(Z1, 0.0, -3.0, 1.85), zc(Z1, 0, 0.2, 1.6), 32, 34, 2.4),          # talk
 (T3, zc(Z2, -0.9, -3.2, 1.9), zc(Z2, -0.5, 0.2, 1.6), zc(Z2, -0.6, -2.8, 1.85), zc(Z2, -0.5, 0.2, 1.6), 32, 34, 2.4),  # read
 (T4, zc(Z2, 1.6, -2.9, 1.5), zc(Z2, 1.0, 0.2, 1.2), zc(Z2, 1.3, -2.6, 1.45), zc(Z2, 1.0, 0.2, 1.2), 32, 34, 2.4),      # bars 17 vs 4,5
 (T5, zc(Z3, 0.0, -3.0, 2.6), zc(Z3, 0, 0.1, 0.3), zc(Z3, 0.0, -2.6, 2.5), zc(Z3, 0, 0.2, 0.4), 32, 34, 2.6),           # 150 people
 (T6, (0.6, -3.0, 1.8), (0.0, 0, 1.85), (0.0, -3.3, 1.75), (0.0, 0, 1.85), 32, 32, 2.8),                                 # back into frame 0
]
PER = TOTAL / 16
def pose(t):
    ANCH.clear()
    c = blink(t, PER, 0.9)
    if TT - 0.2 <= t < T1 + 0.4: c = 0.0
    set_lids(BLIDS, c)
    g = eout((t - TT) / 0.6) * (1 - ease((t - (T1 - 0.1)) / 0.7)) if t >= TT else 0.0
    BOOK.location = (0, -1.25, -0.6 + 1.5 * g); popscale(BOOK, min(1.0, g * 3))
    for k, o in enumerate(RINGS):
        u = ((t - 0.9) % PER) / PER * 2 - k * 0.5; u = clamp(u); r = 0.8 + 1.2 * u
        o.location = (0, -0.6, 1.55); o.scale = (r, r, r); hide(o, not (0.02 < u < 0.9) or (TT - 0.2 <= t < T6))
    set_lids(L0, blink(t, 1.2, 0.3)); set_lids(L1, blink(t, 0.78, 0.2))
    set_lids(L3, blink(t, TOTAL / 5, T3 + 1.6 - TOTAL / 5 * int((T3 + 1.6) / (TOTAL / 5))))
    for k, b in enumerate(BUBS):
        u = ((t - T2) / 0.9 - k) % 3.0 if t >= T2 - 0.5 else 9; popscale(b, back(u / 0.3) * (1 - ease((u - 0.8) / 0.2)) if u < 1.0 else 0.0)
    D3H.rotation_euler = (math.radians(-18), 0, 0)
    gb = clamp((t - T4) / 1.2) if T4 <= t < T6 else 0.0
    h = 0.05 + 0.48 * gb * 1.0; BR.scale.z = max(h, 0.05); BR.location.z = 0.12 + h / 2; BRT.location.z = 0.2 + h + 0.05; hide(BR, gb < 0.02); hide(BRT, gb < 0.6)
    gp = (t - T5 - 0.1) / 1.4 if T5 <= t < T6 + 0.3 else (-1 if t < T5 else 2)
    for o, hd, d in PPL:
        s = back(clamp(gp * 1.8 - d * 0.05)) if 0 <= gp < 2 else (1.0 if gp >= 2 and t < T6 else 0.0)
        o.scale = (max(s, 0.001),) * 3; hd.scale = (0.045 * max(s, 0.001),) * 3; o.hide_render = s < 0.01; hd.hide_render = s < 0.01
    ANCH["eye"] = tuple(zw(BIG, (0.75, 0, 0.6))); ANCH["book"] = tuple(zw(BOOK, (0.5, 0, 0)))
    ANCH["rest"] = tuple(zw(E0, (0.3, 0, 0))); ANCH["talk"] = tuple(zw(E1, (0.3, 0, 0))); ANCH["read"] = tuple(zw(E3, (0.3, 0, 0)))
    ANCH["bar"] = tuple(zw(Z2, (0.95, 0.2, 2.1))); ANCH["crowd"] = tuple(zw(Z3, (1.2, 0, 0.6)))
    shot_cam(t)
