# ---------------- #23 "22 mobil, jalan kosong, tetap macet" (Sugiyama dkk. 2008): ring track, 22 cars, jam wave moving backward ----------------
SIGN = M("sign", (0.93, 0.92, 0.88), 0.5); BOARD = M("board", (0.10, 0.09, 0.09), 0.5)
ASPH = M("asph", (0.05, 0.05, 0.055), 0.8); LINE = M("line", (0.9, 0.9, 0.85), 0.5, 0.0, (0.9, 0.9, 0.85), 0.4); GRASS = M("grass", (0.12, 0.3, 0.1), 0.85)
BRK = M("brk", (1.0, 0.05, 0.05), 0.3, 0.0, (1.0, 0.03, 0.03), 16.0); BRKD = M("brkd", (0.3, 0.02, 0.02), 0.4); HEADL = M("headl", (1, 0.95, 0.8), 0.2, 0.0, (1, 0.92, 0.75), 4.0)
WAVE = M("wave", (1.0, 0.1, 0.1), 0.3, 0.0, (1.0, 0.06, 0.06), 5.0, alpha=0.55)
GLASSC = M("glassc", (0.1, 0.12, 0.15), 0.1, 0.3)
CARC = [M(f"car{k}", c, 0.35, 0.3) for k, c in enumerate(((0.75, 0.75, 0.78), (0.05, 0.12, 0.35), (0.6, 0.55, 0.45), (0.15, 0.15, 0.16), (0.2, 0.35, 0.25), (0.5, 0.08, 0.06)))]
HEROC = M("heroc", (1.0, 0.55, 0.05), 0.3, 0.3, (1.0, 0.4, 0.02), 0.6)
fnt = bpy.data.fonts.load("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf")
def text3d(txt, size, ext, mat, parent, loc, rot=(math.pi / 2, 0, 0)):
    cu = bpy.data.curves.new("txt", "FONT"); cu.body = txt; cu.font = fnt; cu.size = size; cu.extrude = ext; cu.bevel_depth = 0.006; cu.align_x = "CENTER"
    o = bpy.data.objects.new("txt", cu); bpy.context.collection.objects.link(o); cu.materials.append(mat); o.location = loc; o.rotation_euler = rot; o.parent = parent; return o
RT = 2.6; NC = 22
CEN = root("cen"); cyl("base", 3.3, 0.14, (0, 0, 0.07), ZSLAB, CEN, verts=128); torus("rim", 3.3, 0.016, (0, 0, 0.14), REDG, CEN)
cyl("road", RT + 0.32, 0.03, (0, 0, 0.155), ASPH, CEN, verts=128); cyl("grass", RT - 0.32, 0.04, (0, 0, 0.16), GRASS, CEN, verts=128)
torus("lo", RT + 0.3, 0.012, (0, 0, 0.172), LINE, CEN); torus("li", RT - 0.3, 0.012, (0, 0, 0.182), LINE, CEN)
text3d("Lintasan 230 m", 0.24, 0.03, SIGN, CEN, (0, -0.9, 0.18), (0, 0, 0))
SGN = root("sgn", (0.9, 0.6, 0.18)); SGN.parent = CEN; cyl("pole", 0.025, 0.9, (0, 0, 0.45), SILVER, SGN, verts=12)
cyl("disc", 0.26, 0.03, (0, -0.02, 1.05), WHITE, SGN, rot=(math.pi / 2, 0, 0), verts=40); torus("dr", 0.24, 0.035, (0, -0.04, 1.05), REDG, SGN, (math.pi / 2, 0, 0))
text3d("30", 0.2, 0.02, BOARD, SGN, (0, -0.06, 0.98))
TWR = root("twr", (-0.8, 0.5, 0.18)); TWR.parent = CEN; cyl("tp", 0.04, 1.5, (0, 0, 0.75), SILVER, TWR, verts=12); box("tcam", (0.22, 0.14, 0.14), (0, 0, 1.55), BOARD, TWR, bevel=0.02)
def car(name, mat):
    R = root(name); R.parent = CEN
    box("body", (0.36, 0.17, 0.08), (0, 0, 0.09), mat, R, bevel=0.03); box("cab", (0.2, 0.15, 0.07), (-0.02, 0, 0.16), mat, R, bevel=0.03)
    box("win", (0.205, 0.155, 0.045), (-0.02, 0, 0.165), GLASSC, R, bevel=0.015)
    for x in (-0.11, 0.11):
        for y in (-0.085, 0.085): cyl("wh", 0.04, 0.03, (x, y, 0.045), TIRE, R, rot=(math.pi / 2, 0, 0), verts=16)
    for y in (-0.05, 0.05): box("hl", (0.01, 0.035, 0.02), (0.18, y, 0.1), HEADL, R)
    on = [box("bk", (0.012, 0.04, 0.022), (-0.18, y, 0.1), BRK, R) for y in (-0.055, 0.055)]
    off = [box("bd", (0.01, 0.04, 0.02), (-0.178, y, 0.1), BRKD, R) for y in (-0.055, 0.055)]
    return R, on
CARS = [car(f"car{i}", HEROC if i == 0 else CARC[(i * 5) % 6]) for i in range(NC)]
WARC = [ico(f"w{k}", 0.05, WAVE, CEN) for k in range(18)]
AR = root("arrow"); AR.parent = CEN; box("as", (0.5, 0.05, 0.02), (0, 0, 0), REDG, AR); box("ah1", (0.18, 0.05, 0.02), (-0.22, 0.05, 0), REDG, AR, rot=(0, 0, math.radians(-40)))
box("ah2", (0.18, 0.05, 0.02), (-0.22, -0.05, 0), REDG, AR, rot=(0, 0, math.radians(40)))
OM = 5 * math.pi / TOTAL; OW = 2 * math.pi / TOTAL; KJ = 0.66
def amp(t):
    if t < T1: return 1.0
    if t < T1 + 1.0: return 1 - ease(t - T1)
    if t < T2 + 0.4: return 0.0
    return ease((t - T2 - 0.4) / 2.6)
def carpose(i, t, A):
    psi = 2.3 - OW * t; ph = 2 * math.pi * i / NC + OM * t
    th = ph + A * KJ * math.sin(ph - psi)
    v = OM + A * KJ * math.cos(ph - psi) * (OM + OW)
    return th, v, psi
def hero_path(t):
    th, v, psi = carpose(0, t, amp(t)); return Vector((RT * math.cos(th), RT * math.sin(th), 0.3)), 0.0
def zc(Zr, x, y, z): return tuple(zw(Zr, (x, y, z)))
bpy.context.view_layer.update()
def W(w, n=0, d=0.35): return max(0.0, wt(w, n) - d)
TT = W("tanpa"); T1 = W("satu"); T2 = W("dua"); T3 = W("tiga"); T4 = W("gelombangnya"); T6 = W("libur")
def jam_xy(t, r=RT, z=0.35):
    psi = 2.3 - OW * t; a = psi + math.pi; return Vector((r * math.cos(a), r * math.sin(a), z)), a
SHOTS = [
 (0.0, (2.2, -5.0, 3.6), (-0.3, 0.3, 0.2), (2.0, -4.7, 3.4), (-0.3, 0.3, 0.2), 30, 31, 4.0),
 (TT, (-1.2, -3.6, 0.6), (-1.9, -1.4, 0.2), (-1.0, -3.3, 0.55), (-1.9, -1.4, 0.2), 38, 40, 2.4),
 (T1, (0.0, -5.6, 2.4), (0.0, 0.0, 0.4), (-1.5, -5.2, 2.3), (0.0, 0.0, 0.4), 30, 30, 4.0),
 (T2, "hero_cam", "hero", "hero_cam", "hero", 34, 36, 2.6),
 (T3, (0.0, -3.0, 6.2), (0.0, 0.2, 0.0), (0.4, -2.6, 6.4), (0.0, 0.2, 0.0), 30, 30, 5.0),
 (T4, (0.6, -1.6, 7.6), (0.0, 0.0, 0.0), (0.0, -1.2, 7.8), (0.0, 0.0, 0.0), 28, 28, 6.0),
 (T6, (2.6, -5.2, 3.8), (-0.3, 0.3, 0.2), (2.2, -5.0, 3.6), (-0.3, 0.3, 0.2), 30, 30, 4.0),
]
def HERO_CAM(t):   # chase camera: behind and outside the hero car (part_cam target "hero_cam")
    p, _ = hero_path(t); th = math.atan2(p.y, p.x); back = Vector((math.cos(th - 0.5), math.sin(th - 0.5), 0)) * (RT + 0.9)
    return Vector((back.x, back.y, 0.8))
def pose(t):
    ANCH.clear(); A = amp(t)
    for i, (R, on) in enumerate(CARS):
        th, v, psi = carpose(i, t, A)
        R.location = (RT * math.cos(th), RT * math.sin(th), 0.17); R.rotation_euler = (0, 0, th + math.pi / 2)
        for o in on: o.hide_render = v > 0.55 * OM
    pj, aj = jam_xy(t)
    for k, o in enumerate(WARC):
        a = aj + (k - 8.5) * 0.045; o.location = (RT * math.cos(a), RT * math.sin(a), 0.4); hide(o, A < 0.6 or not (T3 - 0.2 <= t < T6))
    a2 = aj - 0.55; AR.location = ((RT + 0.55) * math.cos(a2), (RT + 0.55) * math.sin(a2), 0.3); AR.rotation_euler = (0, 0, a2 - math.pi / 2)
    hide(AR, A < 0.6 or not (T4 - 0.2 <= t < T6))
    hp, _ = hero_path(t); ANCH["hero"] = tuple(hp + Vector((0, 0, 0.15))); ANCH["jam"] = tuple(pj + Vector((0, 0, 0.2)))
    ANCH["sign"] = tuple(zw(SGN, (0, 0, 1.35))); ANCH["arrow"] = tuple(AR.location); ANCH["cam"] = tuple(zw(TWR, (0, 0, 1.7)))
    shot_cam(t)
