# ---------------- #28 "Perutmu bisa melar 75x": toy stomach (live mesh: fill + folds), fist, accordion, food falling in, four 1-litre bottles, clock ----------------
ORANGE = (0.85, 0.20, 0.015); REDW = (0.42, 0.008, 0.015); YELW = (0.95, 0.46, 0.02); TEALW = (0.01, 0.26, 0.28); WHT = (0.78, 0.74, 0.70); PURP = (0.16, 0.02, 0.30)
STOM = M("stom", (0.95, 0.22, 0.28), 0.18, 0.0, (0.9, 0.1, 0.15), 0.12); MILK = M("milk", (0.35, 0.75, 1.0), 0.08, 0.0, (0.1, 0.4, 0.8), 0.25); RICE = PORC; BROWN = gm("brown", (0.32, 0.10, 0.02), 0.3); GREENF = gm("greenf", (0.10, 0.45, 0.04), 0.35)
_CL = smooth([(-0.10, 0, 1.05), (-0.08, 0, 0.80), (0.10, 0, 0.52), (0.20, 0, 0.12), (0.06, 0, -0.30), (-0.30, 0, -0.46), (-0.62, 0, -0.34), (-0.80, 0, -0.16)], 8)
_N = len(_CL); _SEG = 72
def _rad(u):   # radius profile along the J: oesophagus, big fundus, body, antrum, pylorus
    P = [(0.0, 0.10), (0.12, 0.13), (0.24, 0.42), (0.42, 0.54), (0.58, 0.47), (0.72, 0.34), (0.86, 0.22), (1.0, 0.12)]
    for (a, x), (b, y) in zip(P, P[1:]):
        if a <= u <= b: e = (u - a) / (b - a); e = e * e * (3 - 2 * e); return x + (y - x) * e
    return P[-1][1]
class Stomach:
    def __init__(s, parent, loc, sc_, fc=True):
        s.R = root("stR", loc); s.R.parent = parent; s.R.scale = (sc_,) * 3
        fs = [(i * _SEG + k, i * _SEG + (k + 1) % _SEG, (i + 1) * _SEG + (k + 1) % _SEG, (i + 1) * _SEG + k) for i in range(_N - 1) for k in range(_SEG)]
        s.me = bpy.data.meshes.new("stom"); s.me.from_pydata([(0, 0, 0)] * (_N * _SEG), [], fs + [tuple(range((_N - 1) * _SEG, _N * _SEG))]); s.me.materials.append(STOM)
        for p in s.me.polygons: p.use_smooth = True
        o = bpy.data.objects.new("stom", s.me); bpy.context.collection.objects.link(o); o.parent = s.R; s.o = o; s.fc = None
        if fc: s.fc = piv("sfc", s.R, (0, 0, 0)); face(s.fc, 0.42)
        s.set(1.0)
    def set(s, f, wob=0.0, ph=0.0):   # f = fill 0..1
        co = []; k0 = 0.42 + 0.63 * f; fold = 0.20 * max(0.0, 1 - f) ** 1.3
        for i, c in enumerate(_CL):
            u = i / (_N - 1); c = Vector(c); a = Vector(_CL[max(0, i - 1)]); b = Vector(_CL[min(_N - 1, i + 1)]); T = (b - a).normalized(); Nn = Vector((T.z, 0, -T.x)); By = Vector((0, 1, 0))
            body = math.sin(math.pi * clamp((u - 0.12) / 0.8)) ** 0.5 if 0.12 < u < 0.92 else 0.0
            r = _rad(u) * (1 + (k0 - 1) * body) * (1 + wob * body * math.sin(6.3 * u * 1.6 - ph))
            cc = Vector((c.x * (0.72 + 0.28 * f) if u > 0.3 else c.x, 0, c.z * (0.80 + 0.20 * f) if c.z < 0.6 else c.z - 0.12 * (1 - f) * 0))
            for k in range(_SEG):
                th = 2 * math.pi * k / _SEG; rr_ = r * (1 + fold * body * (math.cos(11 * th + 2.2 * math.sin(5 * u * 3)) + 0.45 * math.cos(17 * u * 6.28 * 0.5 + 3 * th))); co += tuple(cc + Nn * (rr_ * math.cos(th)) + By * (rr_ * math.sin(th)))
        s.me.vertices.foreach_set("co", co); s.me.update()
        if s.fc: q = 0.42 + 0.63 * f; s.fc.location = (0.14 * (0.72 + 0.28 * f), -(0.54 * q * (1 + fold) - 0.38), 0.16); s.fc.scale = (0.75 + 0.35 * f,) * 3
def food(kind, parent):
    R = root("fd"); R.parent = parent
    if kind == 0: sph("f", 0.17, (0, 0, 0), RICE, R)
    elif kind == 1: torus("f", 0.14, 0.07, (0, 0, 0), BROWN, R, (0.6, 0, 0)); torus("f2", 0.14, 0.055, (0, -0.02, 0.03), CRIM, R, (0.6, 0, 0))
    elif kind == 2: o = sph("f", 0.16, (0, 0, 0), BROWN, R); o.scale = (0.85, 0.85, 1.15); cyl("b", 0.03, 0.2, (0, 0, -0.24), PORC, R); sph("b2", 0.05, (0.02, 0, -0.34), PORC, R)
    elif kind == 3: sph("f", 0.13, (0, 0, 0), CRIM, R); cyl("l", 0.012, 0.09, (0, 0, 0.15), GREENF, R)
    else: b = box("f", (0.3, 0.2, 0.1), (0, 0, 0), YEL, R, bevel=0.03); box("f2", (0.3, 0.2, 0.05), (0, 0, 0.08), CRIM, R, bevel=0.02); box("f3", (0.3, 0.2, 0.06), (0, 0, 0.13), PORC, R, bevel=0.02)
    return R
CEN = root("cen"); cyl("cb", 2.4, 0.14, (0, 0, 0.07), WSLAB, CEN, verts=96); S0 = Stomach(CEN, (0, 0, 1.3), 1.22); FD0 = [food(k % 5, CEN) for k in range(5)]
N75 = chunky("75x", 0.62, YEL, CEN, (0, -1.35, 0.16))
ZD = {"a": 0, "b": 72, "c": 144, "d": 216, "e": 288}
def Z(k): return root("z_" + k, zone_at(ZD[k]), math.radians(ZD[k] + 90))
def base(k): z = Z(k); cyl("zs", 1.8, 0.12, (0, 0, 0.06), WSLAB, z, verts=72); return z
# A: fist vs empty stomach
ZA = base("a"); FI_ = root("fist", (-0.52, 0, 1.15)); FI_.parent = ZA; o = sph("palm", 0.34, (0, 0.05, 0), SKIN, FI_); o.scale = (1.0, 0.8, 0.95)
for k in range(4): o = sph("fg", 0.115, (-0.27 + 0.18 * k, -0.24, 0.12 - 0.015 * abs(k - 1.2)), SKIN, FI_); o.scale = (0.85, 1.1, 1.75)
o = sph("thumb", 0.1, (0.05, -0.36, -0.13), SKIN, FI_); o.scale = (2.2, 0.8, 0.9); cyl("wr", 0.2, 0.85, (0, 0.05, -0.62), SKIN, FI_, verts=32); cyl("cuff", 0.25, 0.3, (0, 0.05, -0.92), BLUEG, FI_, verts=32)
SA = Stomach(ZA, (0.60, 0, 1.2), 0.78)
# B: accordion + folded stomach
ZB = base("b"); AC = root("acc", (0, -0.55, 0.62)); AC.parent = ZB; NP = 12; PL = []
for k in range(NP): PL.append((box("pa", (0.05, 0.42, 0.52), (0, 0, 0), CRIM if k % 2 else PORC, AC, bevel=0.012), k))
AE = [box("ae", (0.2, 0.48, 0.6), (0, 0, 0), BLACKM, AC, bevel=0.04) for _ in range(2)]
for k in range(5): box("key", (0.03, 0.06, 0.09), (0.11, -0.12 + 0.0 * k, -0.22 + 0.11 * k), PORC, AE[1], bevel=0.008)
SB = Stomach(ZB, (0.1, 0.45, 1.75), 0.85)
# C: food falls into the stomach
ZC = base("c"); SC_ = Stomach(ZC, (0, 0, 1.2), 1.1); FDC = [food(k % 5, ZC) for k in range(8)]
# D: four 1-litre bottles
ZDz = base("d"); BT = []
for k in range(4):
    b = root("bt", (-0.75 + 0.5 * k, 0, 0.12)); b.parent = ZDz
    lathe("gl", [(0.19, 0.0), (0.2, 0.03), (0.2, 0.75), (0.17, 0.88), (0.08, 1.0), (0.08, 1.12)], MILK, b); cyl("cap", 0.1, 0.1, (0, 0, 1.15), CRIM, b); box("lb", (0.24, 0.02, 0.2), (0, -0.2, 0.42), PORC, b, bevel=0.01); chunky("1 L", 0.13, CRIM, b, (0, -0.22, 0.37)); BT.append(b)
C4 = chunky("4 LITER", 0.42, CRIM, ZDz, (0, 0.1, 1.55))
# E: clock + emptying stomach
ZE = base("e"); CK = root("ck", (-0.5, 0.4, 2.0)); CK.parent = ZE; cyl("cf", 0.55, 0.1, (0, 0, 0), PORC, CK, (math.pi / 2, 0, 0), 64); torus("cr", 0.56, 0.06, (0, -0.03, 0), CRIM, CK, (math.pi / 2, 0, 0))
for k in range(12): a = math.pi * k / 6; box("tk", (0.03, 0.02, 0.09), (0.43 * math.sin(a), -0.06, 0.43 * math.cos(a)), BLACKM, CK, rot=(0, a, 0))
HH = piv("hh", CK, (0, -0.08, 0)); box("hb", (0.05, 0.02, 0.28), (0, 0, 0.12), BLACKM, HH); MH = piv("mh", CK, (0, -0.1, 0)); box("mb", (0.03, 0.02, 0.4), (0, 0, 0.18), CRIM, MH); sph("hc", 0.04, (0, -0.11, 0), CRIM, CK)
SE = Stomach(ZE, (0.35, -0.1, 1.0), 0.8)
def hero_path(t): return zw(S0.R, (0, 0, 0)), 0.0
def zc(Zr, x, y, z): return tuple(zw(Zr, (x, y, z)))
bpy.context.view_layer.update()
def W(w, n=0, d=0.15): return max(0.0, wt(w, n) - d)
P1 = W("saat"); P2 = W("satu"); P3 = W("dua"); P4 = W("tiga"); P5 = W("lalu"); P6 = W("jadi"); LQ = W("liburan")
SHOTS = [
 (0.0, (0.0, -4.1, 1.7), (0.0, 0, 1.72), (0.0, -3.9, 1.68), (0.0, 0, 1.7), 33, 34, 3.4),                               # stretched stomach (claim)
 (P1, zc(ZA, 0.0, -3.7, 1.6), zc(ZA, 0.05, 0, 1.4), zc(ZA, 0.1, -3.4, 1.55), zc(ZA, 0.05, 0, 1.38), 32, 33, 3.0),        # fist = empty stomach
 (P2, zc(ZB, -0.7, -3.9, 1.5), zc(ZB, 0, 0, 1.45), zc(ZB, 0.5, -3.6, 1.6), zc(ZB, 0, 0, 1.45), 32, 33, 3.0),              # accordion
 (P3, zc(ZC, 0.5, -4.0, 2.1), zc(ZC, 0, 0, 1.75), zc(ZC, 0.0, -3.7, 1.7), zc(ZC, 0, 0, 1.6), 32, 33, 3.0),                # food in, folds open
 (P4, zc(ZDz, -0.6, -3.9, 1.5), zc(ZDz, 0, 0, 1.3), zc(ZDz, 0.2, -3.6, 1.45), zc(ZDz, 0, 0, 1.3), 32, 32, 3.0),          # 4 bottles
 (P5, zc(ZE, 0.6, -4.0, 1.7), zc(ZE, 0, 0, 1.65), zc(ZE, 0.1, -3.7, 1.7), zc(ZE, 0, 0, 1.65), 32, 33, 3.0),               # clock, empties
 (P6, (1.4, -4.2, 2.1), (0.0, 0, 1.8), (0.3, -4.0, 1.8), (0.0, 0, 1.75), 32, 33, 3.0),                                    # holiday feast, into frame 0
]
WORLDS = [(0.0, ORANGE), (P1, YELW), (P2, TEALW), (P3, REDW), (P4, WHT), (P5, PURP), (P6, ORANGE)]
def fall(R, u, x0, z0, z1, k):   # item drops from z0 into the opening at z1, shrinks inside
    q = clamp(u); z = z0 + (z1 - z0) * q * q; x = x0 * (1 - q) ** 1.2; R.location = (x - 0.11, -0.05, z); s = min(1.0, u / 0.1) * (1 - ease((q - 0.86) / 0.14)); popscale(R, s if 0 < u < 1 else 0.0); R.rotation_euler = (0.4 * math.sin(3 * u + k), 2.5 * u * (1 if k % 2 else -1), 0.6 * k)
def pose(t):
    ANCH.clear(); w = 2 * math.pi / TOTAL; world(t)
    only(t, {CEN: [(0, P1), (P6, TOTAL + 1)], ZA: [(P1, P2)], ZB: [(P2, P3)], ZC: [(P3, P4)], ZDz: [(P4, P5)], ZE: [(P5, P6)]})
    # centre: frame 0 = full and wobbling; on "75" it snaps small and inflates again (stretch shown live); refills from P6
    if t < P1 + 0.5: f = 1.0 if t < 0.55 else (1 - ease((t - 0.55) / 0.35) if t < 0.95 else 0.02 + 0.98 * back((t - 1.0) / 0.9))
    else: f = 0.15 + 0.85 * ease((t - P6) / (TOTAL - 0.6 - P6))
    if P6 - 1 > t > P1 + 1: pass
    else: S0.set(clamp(f, 0, 1.08), 0.05, w * 20 * t)
    popscale(N75, back((t - 1.0) / 0.5) if t < P1 + 0.7 else ease((t - TOTAL + 0.5) / 0.4) * 0.0)
    for k, R in enumerate(FD0): u = ((t - P6 - 0.3 - 0.55 * k) / 1.0) if t > P6 - 0.5 else -1; fall(R, u, 0.5 * (-1) ** k, 4.0, 2.55, k)
    if P1 - 1 < t < P2 + 1: SA.set(0.02 + 0.05 * (0.5 + 0.5 * math.sin(5 * t)), 0.03, 6 * t); FI_.rotation_euler = (0, 0.06 * math.sin(4 * t), 0.15 * math.sin(2.5 * t))
    a = 0.5 - 0.5 * math.cos(2 * math.pi * 0.75 * (t - P2))
    if P2 - 1 < t < P3 + 1: SB.set(0.35 * a, 0.0, 0)
    L_ = 0.65 + 0.85 * a
    for o, k in PL: x = -L_ / 2 + L_ * (k + 0.5) / NP; o.location = (x, 0, 0); o.rotation_euler = (0, (0.35 if k % 2 else -0.35) * a, 0)
    AE[0].location = (-L_ / 2 - 0.1, 0, 0); AE[1].location = (L_ / 2 + 0.1, 0, 0)
    if P3 - 1 < t < P4 + 1: SC_.set(0.03 + 0.92 * ease((t - P3 - 0.6) / 2.4), 0.04, 9 * t)
    for k, R in enumerate(FDC): fall(R, (t - P3 - 0.1 - 0.33 * k) / 0.85, 0.45 * (-1) ** k, 3.7, 2.35, k)
    for k, b in enumerate(BT): s = back((t - P4 - 0.15 - 0.22 * k) / 0.35) if P4 - 1 < t < P5 + 1 else 0; popscale(b, s)
    popscale(C4, back((t - wt("4") + 0.1) / 0.4))
    g = ease((t - P5 - 0.4) / 2.4); MH.rotation_euler = (0, 2 * math.pi * 4 * g, 0); HH.rotation_euler = (0, 2 * math.pi * 4 / 12 * g, 0)
    if P5 - 1 < t < P6 + 1: SE.set(0.95 * (1 - g) + 0.03, 0.05, 9 * t)
    ANCH["st"] = tuple(zw(S0.R, (0.5, -0.2, 0.3))); ANCH["fist"] = tuple(zw(FI_, (0, -0.2, 0.35))); ANCH["empty"] = tuple(zw(SA.R, (0.1, -0.2, 0.4))); ANCH["fold"] = tuple(zw(SB.R, (0.15, -0.2, 0.45))); ANCH["clock"] = tuple(zw(CK, (0, 0, 0.6)))
    shot_cam(t)
