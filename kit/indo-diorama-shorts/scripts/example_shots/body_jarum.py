MBLK = M("mblk", (0.03, 0.03, 0.036), 0.32, 0.1); MWHT = M("mwht", (0.85, 0.85, 0.85), 0.4); BLOOD = HEART
WING = M("wing", (0.8, 0.85, 0.9), 0.05, 0.0, (0.6, 0.7, 0.8), 0.3, alpha=0.3)
BWING = M("bwing", (0.75, 0.85, 1.0), 0.05, 0.0, (0.35, 0.6, 1.0), 1.5, alpha=0.7); VEINW = M("veinw", (0.1, 0.12, 0.16), 0.4)
VORT = M("vort", (0.3, 0.8, 1.0), 0.3, 0.0, (0.2, 0.7, 1.0), 5.0, alpha=0.7); SND = M("snd", (1.0, 0.3, 0.3), 0.3, 0.0, (1.0, 0.15, 0.15), 6.0, alpha=0.6)
TICK = M("tick", (0.85, 0.82, 0.78), 0.5, 0.0, (0.9, 0.88, 0.85), 0.6); SIGN = M("sign", (0.93, 0.92, 0.88), 0.5); LENSM = M("lensm", (0.1, 0.3, 0.5), 0.05, 0.6, (0.1, 0.4, 0.9), 1.5)
fnt = bpy.data.fonts.load("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf")
def text3d(txt, size, ext, mat, parent, loc, rot=(math.pi / 2, 0, 0)):
    cu = bpy.data.curves.new("txt", "FONT"); cu.body = txt; cu.font = fnt; cu.size = size; cu.extrude = ext; cu.bevel_depth = 0.006; cu.align_x = "CENTER"
    o = bpy.data.objects.new("txt", cu); bpy.context.collection.objects.link(o); cu.materials.append(mat); o.location = loc; o.rotation_euler = rot; o.parent = parent; return o
def mosquito(name, parent=None, s=1.0, male=False):
    MB = MBLK
    R = root(name); R.parent = parent; B = root(name + "b"); B.parent = R; B.scale = (s, s, s)
    th = sph("th", 0.09, (0, 0, 0), MB, B); th.scale = (1.1, 0.9, 0.9)
    for k in range(3): box("ts", (0.012, 0.05, 0.004), (-0.02 + 0.02 * k, 0, 0.083), MWHT, B)
    sph("hd", 0.05, (0.13, 0, 0.0), MB, B)
    sph("eye", 0.032, (0.15, 0.025, 0.01), EYEM, B); sph("eye2", 0.032, (0.15, -0.025, 0.01), EYEM, B)
    tube_path("prob", [(0.17, 0, -0.01), (0.33, 0, -0.08)], 0.006, MB, B, 3)
    for sy in (-1, 1):
        tube_path("ant", [(0.16, sy * 0.02, 0.02), (0.24, sy * 0.06, 0.07), (0.3, sy * 0.08, 0.06)], 0.005, MB, B, 3)
        if male:
            for j in range(7):
                u = 0.15 + j * 0.12; base = Vector((0.16, sy * 0.02, 0.02)).lerp(Vector((0.3, sy * 0.08, 0.06)), u)
                for a in (-1, 1): tube_path("hair", [tuple(base), tuple(base + Vector((0.0, sy * 0.03 + a * 0.02, 0.04 * a)))], 0.0025, MB, B, 1)
    for k in range(6):
        x = -0.1 - k * 0.05; r_ = 0.06 - k * 0.006
        a = sph("ab", r_, (x, 0, -0.02 - k * 0.012), MB, B); a.scale = (0.9, 1, 0.9)
        torus("band", r_ * 0.92, 0.008, (x + 0.02, 0, -0.02 - k * 0.012), MWHT, B, (0, math.pi / 2, 0))
    for side in (-1, 1):
        for k, ang in enumerate((-35, 5, 45)):
            a = math.radians(ang); bx = 0.03 - 0.03 * k
            p1 = (bx, side * 0.06, -0.04); p2 = (bx + 0.12 * math.cos(a), side * 0.2, 0.06); p3 = (bx + 0.22 * math.cos(a), side * 0.32, -0.2)
            tube_path("leg", [p1, p2, p3], 0.006, MB, B, 2)
            for u in (0.55, 0.75, 0.9):
                q = Vector(p2).lerp(Vector(p3), u); sph("lb", 0.009, tuple(q), MWHT, B)
    WG = []
    for side in (-1, 1):
        P = piv("wp", B, (0.0, side * 0.04, 0.07)); w = sph("wing", 0.1, (-0.06, side * 0.11, 0), WING, P); w.scale = (1.3, 0.75, 0.06); WG.append((P, side))
    return R, B, WG
EYEM = M("meye", (0.08, 0.02, 0.02), 0.2)
def flap(WG, t, hz, amp):
    for P, side in WG: P.rotation_euler = (side * (0.25 + amp * math.sin(t * 2 * math.pi * hz)), 0, 0)
# ---------------- #22 "Nyamuk menusukmu pakai 6 jarum" (nyamuk PART 5): mosquito on a skin cutaway, 6 colour-coded stylets, bending labrum, saliva, bump, microscope ----------------
BOARD = M("board", (0.10, 0.09, 0.09), 0.5)
EPI = M("epi", (0.66, 0.40, 0.28), 0.55); DERM = M("derm", (1.0, 0.75, 0.7), 0.1, 0.0, (0.4, 0.15, 0.12), 0.1, alpha=0.14)
VES = M("ves", (0.7, 0.03, 0.05), 0.2, 0.0, (0.9, 0.03, 0.05), 1.2, alpha=0.75); RBC = M("rbc", (0.8, 0.02, 0.04), 0.3, 0.0, (1.0, 0.05, 0.06), 3.0)
MAND = M("mand", (0.55, 0.55, 0.6), 0.3, 0.8); MAXI = M("maxi", (0.85, 0.85, 0.9), 0.2, 1.0, (0.7, 0.8, 1.0), 0.6)
HYPO = M("hypo", (0.1, 0.7, 1.0), 0.3, 0.0, (0.1, 0.65, 1.0), 4.0); LABR = M("labr", (1.0, 0.45, 0.1), 0.3, 0.0, (1.0, 0.4, 0.08), 4.0)
SAL = M("sal", (0.3, 0.8, 1.0), 0.3, 0.0, (0.2, 0.75, 1.0), 6.0); BUMP = M("bump", (0.85, 0.35, 0.3), 0.45, 0.0, (0.6, 0.08, 0.06), 0.4)
ITCH = M("itch", (1.0, 0.3, 0.3), 0.3, 0.0, (1.0, 0.15, 0.15), 6.0, alpha=0.6)
# ================= CENTRE: skin block (epidermis, glass dermis, vessel) + hero female mosquito =================
CEN = root("cen"); cyl("cenbase", 2.4, 0.14, (0, 0, 0.07), ZSLAB, CEN, verts=96); torus("cenrim", 2.4, 0.016, (0, 0, 0.14), REDG, CEN)
SK = 1.34
box("derm", (3.2, 2.0, 1.08), (0, 0, 0.14 + 0.54), DERM, CEN); box("epi", (3.2, 2.0, 0.12), (0, 0, SK - 0.06), EPI, CEN, bevel=0.02)
VZ = 0.55
cyl("vessel", 0.16, 3.3, (0, 0, VZ), VES, CEN, rot=(0, math.pi / 2, 0), verts=32)
CELLS = [ico(f"c{k}", 0.06, RBC, CEN) for k in range(12)]
HM, HB, HW = mosquito("hero", CEN, 2.6); HM.rotation_euler = (0, math.radians(38), 0)
bpy.context.view_layer.update()
tip = HB.matrix_world @ Vector((0.33, 0, -0.08)); HM.location = (-tip.x, -tip.y, SK - tip.z + 0.02); bpy.context.view_layer.update()
E = Vector((0, 0, SK))
def stylet(name, pts, r, mat): return tube_path(name, [tuple(p) for p in pts], r, mat, CEN, 4)
STY = []
for sy in (-1, 1):
    STY.append(stylet("mand", [E, E + Vector((-0.1, sy * 0.1, -0.3)), E + Vector((-0.17, sy * 0.17, -0.58))], 0.02, MAND))
    p0, p1 = E + Vector((0.07, sy * 0.08, -0.34)), E + Vector((0.13, sy * 0.2, -0.75))
    STY.append(stylet("maxi", [E, p0, p1], 0.022, MAXI))
    for j in range(5): sph("tooth", 0.026, tuple(p0.lerp(p1, 0.3 + 0.15 * j) + Vector((0, sy * 0.02, 0))), MAXI, CEN)
HYP = stylet("hypo", [E, E + Vector((0.03, 0, -0.36)), E + Vector((0.05, 0, -0.7))], 0.028, HYPO)
SALS = [ico(f"s{k}", 0.05, SAL, CEN) for k in range(10)]
cu = bpy.data.curves.new("labr", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.032; cu.bevel_resolution = 4; cu.use_fill_caps = True
LSP = cu.splines.new("POLY"); LSP.points.add(9); LAB = bpy.data.objects.new("labr", cu); bpy.context.collection.objects.link(LAB); cu.materials.append(LABR); LAB.parent = CEN
SUCK = [ico(f"u{k}", 0.04, RBC, CEN) for k in range(6)]
VT = Vector((0.28, 0, VZ + 0.12))     # labrum tip inside the vessel
PROBE = [Vector((-0.35, 0.1, 0.95)), Vector((0.3, -0.15, 1.0)), Vector((-0.1, 0.2, 0.75)), Vector((0.45, 0.1, 0.85))]
def set_lab(tipv, bend):
    mid = E + (tipv - E) * 0.5 + Vector((bend, 0, 0))
    for i in range(10):
        u = i / 9; p = (1 - u) ** 2 * E + 2 * u * (1 - u) * mid + u * u * tipv; LSP.points[i].co = (p.x, p.y, p.z, 1)
    return lambda u: (1 - u) ** 2 * E + 2 * u * (1 - u) * mid + u * u * tipv
# ================= ZONES =================
ZD = {"bump": 140, "scope": -140}
def Z(k): return root("z_" + k, zone_at(ZD[k], 6.2), math.radians(ZD[k] + 90))
Z1 = Z("bump"); slab("z1s", Z1)
box("bskin", (3.0, 2.2, 0.4), (0, 0.2, 0.32), EPI, Z1, bevel=0.06)
BMP = sph("bmp", 0.5, (0, 0.2, 0.52), BUMP, Z1); RIT = [torus(f"it{k}", 0.6, 0.02, (0, 0.2, 0.6), ITCH, Z1) for k in range(3)]
BSAL = [ico(f"bs{k}", 0.05, SAL, Z1) for k in range(8)]
text3d("Gatal = reaksi imun", 0.2, 0.02, REDG, Z1, (0, 0.2, 2.1))
Z2 = Z("scope"); slab("z2s", Z2)
box("mbase", (1.2, 0.9, 0.12), (0, 0.4, 0.2), WHITE, Z2, bevel=0.04); box("marm", (0.22, 0.25, 1.4), (0, 0.75, 0.9), WHITE, Z2, bevel=0.05)
box("mstage", (0.9, 0.7, 0.06), (0, 0.25, 0.75), BOARD, Z2, bevel=0.02)
MT = cyl("mtube", 0.13, 0.9, (0, 0.3, 1.5), BOARD, Z2, rot=(math.radians(-25), 0, 0), verts=24); cyl("mobj", 0.07, 0.25, (0, 0.25, 1.0), SILVER, Z2, verts=20)
cyl("mlens", 0.12, 0.04, (0, 0.5, 1.95), LENSM, Z2, rot=(math.radians(-25), 0, 0), verts=24)
SM, SB, SW = mosquito("smos", Z2, 0.9); SM.location = (0, 0.25, 0.88)
text3d("Choumet dkk. 2012", 0.17, 0.02, SIGN, Z2, (0, -0.95, 0.14), (0, 0, 0))
def hero_path(t): return E, 0.0
def zc(Zr, x, y, z): return tuple(zw(Zr, (x, y, z)))
bpy.context.view_layer.update()
def W(w, n=0, d=0.35): return max(0.0, wt(w, n) - d)
TT = W("dan"); T1 = W("satu", 1); T2 = W("dua", 1); T3 = W("tiga"); T4 = W("gatalnya"); T6 = W("jadi")
SHOTS = [
 (0.0, (0.3, -2.9, 1.3), (-0.2, 0, 1.2), (0.25, -2.7, 1.28), (-0.2, 0, 1.2), 30, 31, 3.0),        # claim: mosquito on skin, 6 stylets inside
 (TT, (0.9, -2.2, 1.0), (0.1, 0, 0.95), (0.7, -1.9, 0.95), (0.1, 0, 0.95), 34, 36, 2.2),          # labrum bends
 (T1, (-0.8, -1.7, 1.3), (0.0, 0, 1.1), (-0.6, -1.45, 1.25), (0.0, 0, 1.1), 38, 40, 2.0),        # mandibles + toothed maxillae
 (T2, (0.6, -1.6, 1.1), (0.05, 0, 1.0), (0.45, -1.35, 1.05), (0.05, 0, 0.98), 38, 40, 2.0),       # saliva
 (T3, (1.2, -2.2, 0.8), (0.2, 0, 0.75), (1.0, -1.9, 0.7), (0.25, 0, 0.62), 34, 36, 2.2),          # labrum into the vessel, blood up
 (T4, zc(Z1, 0.0, -3.0, 1.9), zc(Z1, 0, 0.2, 0.9), zc(Z1, 0.0, -2.6, 1.8), zc(Z1, 0, 0.2, 0.9), 32, 34, 2.4),  # bump
 (T6, (0.9, -2.6, 1.4), (-0.2, 0, 1.2), (0.3, -2.9, 1.3), (-0.2, 0, 1.2), 30, 30, 3.0),           # back into frame 0
]
def pose(t):
    ANCH.clear(); flap(HW, t, 1.0, 0.04); flap(SW, t, 1.0, 0.04)
    # labrum: in the vessel at the start (payoff) -> big bend on "menekuk" -> probing -> back in the vessel on "tiga"
    if t < TT or t >= T3 + 1.2: tipv, bend = VT, 0.12
    elif t < T1: u = ease((t - TT) / 1.0); tipv, bend = VT.lerp(PROBE[0], u), 0.12 + 0.45 * math.sin(math.pi * u)
    elif t < T3:
        k = (t - T1) / 1.3; i = int(k); u = ease(k - i); tipv = PROBE[i % 4].lerp(PROBE[(i + 1) % 4], u); bend = 0.25 * math.sin(2.3 * t)
    else: u = ease((t - T3) / 1.2); tipv = PROBE[int((T3 - T1) / 1.3 + 1) % 4].lerp(VT, u); bend = 0.3 * (1 - u) + 0.12
    LF = set_lab(tipv, bend)
    inv = t < TT or t >= T3 + 1.2
    for k, o in enumerate(SUCK):
        u = (t * 0.9 + k / 6) % 1.0; o.location = LF(1 - u); hide(o, not inv)
    for k, o in enumerate(CELLS): o.location = (-1.6 + ((t * 0.5 + k / 12) % 1.0) * 3.2, 0.06 * math.sin(k * 2.1), VZ + 0.05 * math.cos(k * 1.7))
    for k, o in enumerate(SALS):
        u = (t * 0.8 + k / 10) % 1.0; o.location = E + Vector((0.05 + 0.12 * math.sin(k * 2.4) * u, 0.1 * math.cos(k * 1.3) * u, -0.7 - 0.35 * u)); hide(o, not (T2 - 0.3 <= t < T4 + 0.5) or u > 0.9)
    # bump zone: saliva dots drift in, bump swells, itch rings
    gb = ease((t - T4) / 1.6) if T4 <= t < T6 else 0.0
    BMP.scale = (1.0 + 0.3 * gb, 1.0 + 0.3 * gb, 0.15 + 0.5 * gb)
    for k, o in enumerate(RIT):
        u = ((t - T4) / 1.1 + k / 3) % 1.0 if t >= T4 else 0; r = 1.0 + 1.0 * u; o.scale = (r, r, 1); hide(o, gb < 0.5 or u > 0.9)
    for k, o in enumerate(BSAL): o.location = (0.6 * math.cos(k * 0.8 + t), 0.2 + 0.5 * math.sin(k * 0.8 + t), 0.4 + 0.1 * math.sin(k * 3 + t * 2)); hide(o, gb < 0.05)
    ANCH["mand"] = tuple(zw(CEN, (-0.17, -0.17, 0.8))); ANCH["maxi"] = tuple(zw(CEN, (0.13, 0.2, 0.62))); ANCH["hypo"] = tuple(zw(CEN, (0.05, 0, 0.66)))
    ANCH["lab"] = tuple(LF(0.7)); ANCH["vessel"] = tuple(zw(CEN, (0.9, 0, VZ))); ANCH["bump"] = tuple(zw(Z1, (0.5, 0.2, 0.9))); ANCH["scope"] = tuple(zw(Z2, (0.2, 0.3, 2.0)))
    ANCH["mos"] = tuple(zw(HB, (0, 0, 0.3)))
    shot_cam(t)
