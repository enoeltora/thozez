# ---------------- #19 "Sayap nyamuk 700x per detik" (nyamuk PART 4): hero mosquito + high-speed camera, 39 deg protractor, wing flip + vortices, ear ----------------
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
# ================= CENTRE: hero male mosquito hovering in front of a high-speed camera =================
CEN = root("cen"); cyl("cenbase", 2.2, 0.14, (0, 0, 0.07), ZSLAB, CEN, verts=96); torus("cenrim", 2.2, 0.016, (0, 0, 0.14), REDG, CEN)
HM, HB, HW = mosquito("hero", CEN, 4.2, male=True); HM.location = (0, 0, 1.5); HM.rotation_euler = (0, 0, math.radians(-125))
CAMR = root("hsc", (1.35, 1.1, 0.14)); CAMR.parent = CEN; CAMR.rotation_euler = (0, 0, math.radians(220))
cyl("tri", 0.05, 0.9, (0, 0, 0.45), STAND, CAMR, verts=16); box("cbody", (0.55, 0.38, 0.36), (0, 0, 1.08), DSTEEL, CAMR, bevel=0.04)
cyl("clens", 0.15, 0.36, (0.42, 0, 1.08), GRAPH, CAMR, rot=(0, math.pi / 2, 0), verts=32); cyl("cglass", 0.12, 0.02, (0.61, 0, 1.08), LENSM, CAMR, rot=(0, math.pi / 2, 0), verts=32)
REC = sph("rec", 0.035, (0.0, -0.2, 1.22), REDG, CAMR)
for k in range(2):
    bpy.ops.object.light_add(type="POINT", location=(-0.6 + 1.2 * k, -1.2, 2.4)); bpy.context.object.data.energy = 70; bpy.context.object.data.color = (0.8, 0.9, 1.0)
SRING = [torus(f"sr{k}", 0.4, 0.007, (0, 0, 1.5), SND, CEN, (math.pi / 2, 0, math.radians(17))) for k in range(3)]
# ================= ZONES =================
ZD = {"pro": -40, "flip": -140, "ear": 140}
def Z(k): return root("z_" + k, zone_at(ZD[k]), math.radians(ZD[k] + 90))
# Z1: protractor, one big wing sweeps exactly 39 degrees between two red lines
Z1 = Z("pro"); slab("z1s", Z1)
PB = root("pb", (0, 0.4, 0.12)); PB.parent = Z1
for k in range(0, 181, 5):
    a = math.radians(k); L = 0.22 if k % 15 == 0 else 0.1
    box("pt", (0.018, 0.012, L), (1.55 * math.cos(a), 0.3, 1.55 * math.sin(a) + 0.0), TICK, PB, rot=(0, -a + math.pi / 2, 0))
torus("parc", 1.55, 0.02, (0, 0.3, 0), TICK, PB, (math.pi / 2, 0, 0)); box("pbase", (3.3, 0.06, 0.05), (0, 0.3, 0.0), TICK, PB)
for a in (90 - 19.5, 90 + 19.5): box("plim", (0.03, 0.03, 1.7), (0.85 * math.cos(math.radians(a)), 0.25, 0.85 * math.sin(math.radians(a))), REDG, PB, rot=(0, -math.radians(a) + math.pi / 2, 0))
text3d("39°", 0.42, 0.05, REDG, PB, (0, 0.2, 1.95))
WP1 = piv("wp1", PB, (0, 0.15, 0.05)); w1 = sph("w1", 0.7, (0, 0, 0.72), BWING, WP1); w1.scale = (0.32, 0.03, 1.0)
tube_path("w1v", [(0, 0, 0.0), (0, 0, 1.4)], 0.012, VEINW, WP1, 2); tube_path("w1v2", [(0.05, 0, 0.1), (0.14, 0, 1.2)], 0.008, VEINW, WP1, 2)
sph("w1hub", 0.08, (0, 0, 0.02), MBLK, WP1)
# Z2: big wing seen from the side, flips (rotates) at the end of each stroke and sheds vortex rings off the trailing edge
Z2 = Z("flip"); slab("z2s", Z2)
WP2 = piv("wp2", Z2, (0, 0.1, 1.1)); WR2 = piv("wr2", WP2, (0, 0, 0))
w2 = sph("w2", 0.8, (0.8, 0, 0), BWING, WR2); w2.scale = (1.0, 0.2, 0.02)
tube_path("w2v", [(0, 0, 0), (1.6, 0, 0)], 0.014, VEINW, WR2, 2); tube_path("w2te", [(0.2, 0.2, 0), (1.5, 0.08, 0)], 0.009, VEINW, WR2, 2)
cyl("w2post", 0.05, 1.0, (0, 0.1, 0.55), STAND, Z2, verts=16); sph("w2hub", 0.1, (0, 0.1, 1.1), MBLK, Z2)
VR = [torus(f"vr{k}", 0.14, 0.018, (0, 0, 0), VORT, Z2) for k in range(6)]
text3d("pusaran", 0.26, 0.03, SIGN, Z2, (0.9, 0.9, 0.2), (math.pi / 2, 0, 0))
# Z3: your head (glass doll head), a mosquito near the ear, red sound rings flying into the ear
Z3 = Z("ear"); slab("z3s", Z3)
HEADR = root("headr", (0.35, 0.3, 1.25)); HEADR.parent = Z3
sph("hface", 0.62, (0, 0, 0), SKIN, HEADR); hh = sph("hhair", 0.66, (0, 0.1, 0.14), HAIR, HEADR); hh.scale = (1, 0.95, 0.9)
fr = piv("hfr", HEADR, (0, 0, 0)); face(fr, 0.62)
ear = sph("ear", 0.15, (-0.62, 0.0, 0.0), SKIN, HEADR); ear.scale = (0.4, 0.8, 1.2)
cyl("neck", 0.25, 0.6, (0.35, 0.3, 0.42), SKIN, Z3, verts=24)
EM, EB, EW = mosquito("emos", Z3, 1.6); EM.location = (-1.15, 0.2, 1.35)
ER = [torus(f"er{k}", 0.15, 0.012, (0, 0, 0), SND, Z3, (0, math.pi / 2, 0)) for k in range(5)]

def hero_path(t): return zw(HM, (0, 0, 0)), 0.0
def zc(Zr, x, y, z): return tuple(zw(Zr, (x, y, z)))
bpy.context.view_layer.update()
def W(w, n=0, d=0.35): return max(0.0, wt(w, n) - d)
T_open = W("caranya"); T1 = W("satu"); T1b = W("cuma"); T2 = W("dua"); T2b = W("berputar"); T3 = W("tiga"); T3b = W("mengangkat"); T4 = W("dengung"); T4b = W("itu"); T5 = W("diukur"); T5b = W("hasilnya")
SHOTS = [
 (0.0, (1.5, -4.6, 2.5), (0.0, 0, 1.45), (1.35, -4.3, 2.45), (0.0, 0, 1.45), 30, 31, 3.2),                    # claim: hero mosquito, blurred wings, sound rings
 (T_open, (-1.5, -1.8, 2.4), (0.0, 0.1, 1.6), (-1.3, -1.55, 2.3), (0.0, 0.1, 1.6), 38, 42, 1.9),              # close wings from above-left
 (T1, zc(Z1, 0.0, -3.4, 1.4), zc(Z1, 0, 0.4, 1.0), zc(Z1, 0.0, -3.0, 1.35), zc(Z1, 0, 0.4, 1.0), 32, 34, 2.6),    # protractor wide
 (T1b, zc(Z1, 0.5, -1.7, 1.9), zc(Z1, 0, 0.45, 1.45), zc(Z1, 0.3, -1.45, 1.95), zc(Z1, 0, 0.45, 1.6), 40, 42, 2.0), # 39 deg close
 (T2, zc(Z2, 0.8, -3.2, 2.2), zc(Z2, 0.8, 0.1, 1.05), zc(Z2, 0.6, -2.8, 2.1), zc(Z2, 0.8, 0.1, 1.05), 32, 34, 2.4), # big wing flips
 (T2b, zc(Z2, 1.9, -1.4, 1.3), zc(Z2, 0.9, 0.1, 1.05), zc(Z2, 1.7, -1.2, 1.25), zc(Z2, 0.9, 0.1, 1.0), 40, 44, 1.9), # trailing edge macro
 (T3, zc(Z2, -0.6, -2.0, 0.6), zc(Z2, 0.9, 0.1, 0.8), zc(Z2, -0.4, -1.7, 0.6), zc(Z2, 0.9, 0.1, 0.75), 36, 38, 2.0), # vortices from below
 (T3b, (1.2, -2.6, 1.0), (0.0, 0, 1.55), (1.0, -2.3, 1.1), (0.0, 0, 1.55), 34, 36, 2.4),                          # hero lifted
 (T4, zc(Z3, -1.5, -2.2, 1.6), zc(Z3, -0.5, 0.2, 1.3), zc(Z3, -1.3, -1.9, 1.55), zc(Z3, -0.5, 0.2, 1.3), 34, 36, 2.2),  # head + mosquito by the ear
 (T4b, zc(Z3, -1.4, -1.6, 1.6), zc(Z3, -0.6, 0.2, 1.3), zc(Z3, -1.25, -1.4, 1.55), zc(Z3, -0.6, 0.2, 1.3), 42, 44, 1.8),  # rings into the ear
 (T5, (2.2, -0.3, 1.9), (0.3, 0.5, 1.3), (1.9, -0.9, 1.85), (0.2, 0.3, 1.4), 32, 34, 2.4),                        # high-speed camera, REC light
 (T5b, (2.2, -4.0, 2.4), (0.0, 0, 1.45), (1.5, -4.6, 2.5), (0.0, 0, 1.45), 30, 30, 3.2),                      # back into frame 0
]
def pose(t):
    ANCH.clear(); w = 2 * math.pi / TOTAL
    HM.location.z = 1.5 + 0.04 * math.sin(w * 6 * t); HM.rotation_euler.z = math.radians(-90) + 0.05 * math.sin(w * 3 * t)
    flap(HW, t, 13.7, 0.34)                   # fast flap (reads as a blur with motion blur)
    for k, o in enumerate(SRING):
        u = ((t * 1.1 + k / 3) % 1.0); s = 1.2 + 1.8 * u; o.scale = (s, s, s); o.location = (0, 0.15, 1.6); hide(o, u > 0.9)
    a1 = math.radians(19.5) * math.sin(w * 22 * t); WP1.rotation_euler = (0, a1, 0)
    ph = (w * 14 * t) % (2 * math.pi); st = math.sin(ph); WP2.rotation_euler = (0, 0, 0.34 * st)
    flip = math.tanh(3 * math.cos(ph)); WR2.rotation_euler = (math.radians(45) * flip, 0, 0)
    for k, o in enumerate(VR):
        u = ((w * 14 * t / (2 * math.pi)) * 0.5 + k / 6) % 1.0
        o.location = zw(Z2, (1.5 + 0.2 * u, 0.1 - 0.8 * u, 1.1 - 0.5 * u)) - zw(Z2, (0, 0, 0)) + Vector((0, 0, 0))
        o.location = Vector((1.5 + 0.2 * u, 0.1 - 0.8 * u, 1.1 - 0.5 * u)); o.rotation_euler = (math.pi / 2, 0, 3.0 * u); s = 0.6 + 1.3 * u; o.scale = (s, s, s); hide(o, u > 0.9)
    flap(EW, t, 13.7, 0.34); EM.location = (-1.15 + 0.06 * math.sin(w * 5 * t), 0.2, 1.35 + 0.05 * math.sin(w * 7 * t)); EM.rotation_euler = (0, 0, math.radians(-20))
    for k, o in enumerate(ER):
        u = ((t * 1.3 + k / 5) % 1.0); o.location = Vector((-1.0, 0.25, 1.35)).lerp(Vector((-0.32, 0.3, 1.25)), u); s = 0.6 + 1.0 * u; o.scale = (s, s, s); hide(o, u > 0.95)
    hide(REC, (t * 2) % 1 > 0.6)
    ANCH["wing"] = tuple(zw(HM, (0, 0.6, 0.5))); ANCH["hero"] = tuple(zw(HM, (0, 0, -0.45))); ANCH["ang"] = tuple(zw(PB, (0, 0.2, 2.4)))
    ANCH["w2"] = tuple(zw(Z2, (1.6, 0.1, 1.3))); ANCH["vort"] = tuple(zw(Z2, (1.6, -0.6, 0.6))); ANCH["ear"] = tuple(zw(HEADR, (-0.7, 0, -0.3)))
    ANCH["cam"] = tuple(zw(CAMR, (0, 0, 1.4)))
    shot_cam(t)
