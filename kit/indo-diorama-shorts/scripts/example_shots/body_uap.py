# ---------------- #26 "Jangan menguap": yawning toy trio, 328-person crowd (222 yawn), 15x counter, empathy heart, young vs old, big "?" ----------------
ORANGE = (0.85, 0.20, 0.015); REDW = (0.42, 0.008, 0.015); YELW = (0.95, 0.46, 0.02); WHT = (0.72, 0.66, 0.62); TEALW = (0.01, 0.26, 0.28)
CEN = root("cen"); cyl("cb", 2.6, 0.14, (0, 0, 0.07), WSLAB, CEN, verts=96)
T0 = Toy(CEN, (0, 0, 0.14), 1.0, YEL, hair=HAIR)
T1_ = Toy(CEN, (-1.12, 0.55, 0.14), 0.95, CRIM, hijab=TEAL, rz=0.12); T2_ = Toy(CEN, (1.12, 0.55, 0.14), 0.95, BLUEG, rz=-0.12)
ZD = {"a": 0, "b": 72, "c": 144, "d": 216, "e": 288}
def Z(k): return root("z_" + k, zone_at(ZD[k]), math.radians(ZD[k] + 90))
# A: exactly 328 people (16 x 20 + 8), 222 of them yawn; TV with a yawner in front of them
ZA = Z("a"); box("as", (4.0, 5.2, 0.1), (0, 0.5, 0.05), WSLAB, ZA, bevel=0.04)
PB = lathe("pbody", [(0.075, 0.0), (0.08, 0.01), (0.065, 0.1), (0.045, 0.17), (0.02, 0.2)], PORC, ZA); PB.location = (0, 0, -90)
PBY = lathe("pbodyy", [(0.075, 0.0), (0.08, 0.01), (0.065, 0.1), (0.045, 0.17), (0.02, 0.2)], YEL, ZA); PBY.location = (0, 0, -90)
rr = random.Random(5); idx = list(range(328)); rr.shuffle(idx); YSET = {k: n for n, k in enumerate(idx[:222])}
assert len(YSET) == 222
PPL = []
for k in range(328):
    i, j = k % 16, k // 16
    x = -1.65 + 0.22 * i if j < 20 else -1.65 + 0.22 * (i + 4); y = 2.55 - 0.22 * j
    o = bpy.data.objects.new("pp", PB.data); bpy.context.collection.objects.link(o); o.parent = ZA; o.location = (x, y, 0.1)
    h = ico("ph", 0.075, SKIN, ZA); h.location = (x, y, 0.36); m = None
    if k in YSET: m = ico("pm", 0.03, MOUTH, ZA); m.location = (x, y - 0.066, 0.36)
    PPL.append((o, h, m, i + j, YSET.get(k)))
N222 = chunky("222", 0.8, YEL, ZA, (0, 2.95, 0.55)); N328 = chunky("328", 0.8, PORC, ZA, (0, 2.95, 0.55))
# B: counter 15x
ZB = Z("b"); cyl("bs", 1.7, 0.12, (0, 0, 0.06), WSLAB, ZB, verts=72)
TB = Toy(ZB, (0, 0.1, 0.12), 0.95, CRIM, hair=HAIR); CNT = chunky("15x", 0.85, CRIM, ZB, (0, -0.75, 0.16))
# C: heart = empathy, crossed out
ZC = Z("c"); cyl("cs", 1.7, 0.12, (0, 0, 0.06), WSLAB, ZC, verts=72); HRT = heart(ZC, 0.75, (0, 0.2, 1.35)); emis(HEART, 0.25)
chunky("EMPATI?", 0.36, CRIM, ZC, (0, -0.5, 0.14)); XC = root("xc", (0, -0.45, 1.35)); XC.parent = ZC
for a in (0.785, -0.785): box("xb", (1.9, 0.12, 0.2), (0, 0, 0), BLACKM, XC, rot=(0, a, 0), bevel=0.03)
# D: young yawns wide, old hardly
ZDz = Z("d"); cyl("ds", 1.9, 0.12, (0, 0, 0.06), WSLAB, ZDz, verts=72)
TY = Toy(ZDz, (-0.62, 0.1, 0.12), 0.85, YEL, hair=HAIR, rz=0.1); TO = Toy(ZDz, (0.62, 0.1, 0.12), 0.85, ORG, rz=-0.1, old=True)
chunky("MUDA", 0.27, YEL, ZDz, (-0.52, -0.75, 0.13)); chunky("TUA", 0.3, PORC, ZDz, (0.62, -0.75, 0.13))
# E: the mystery
ZE = Z("e"); cyl("es", 1.5, 0.12, (0, 0, 0.06), WSLAB, ZE, verts=72); QM = root("qm", (0, 0.1, 0.2)); QM.parent = ZE; chunky("?", 2.3, YEL, QM, (0, 0.15, 0.1), ext=0.16)

def hero_path(t): return zw(T0.H2, (0, 0, 0)), 0.0
def zc(Zr, x, y, z): return tuple(zw(Zr, (x, y, z)))
bpy.context.view_layer.update()
def W(w, n=0, d=0.35): return max(0.0, wt(w, n) - d)
A1 = W("328"); A2 = W("222"); A3 = W("ada"); A4 = W("karena"); A5 = W("tapi", d=0.05); A5o = W("tapi"); A6 = W("sisanya"); A7 = W("kamu")
SHOTS = [
 (0.0, (0.0, -2.55, 1.85), (0.0, 0, 2.0), (0.0, -2.4, 1.85), (0.0, 0, 2.0), 33, 34, 3.2),                              # wide-open yawn (claim)
 (1.45, (0.0, -4.6, 2.0), (0.0, 0.3, 1.85), (0.0, -4.9, 2.0), (0.0, 0.3, 1.85), 33, 32, 3.6),                           # three toys: 2 yawn, 1 holds
 (A1, zc(ZA, 0.0, -4.2, 3.6), zc(ZA, 0, 0.9, 0.35), zc(ZA, 0.0, -3.9, 3.3), zc(ZA, 0, 0.9, 0.35), 30, 31, 5.0),          # 328 people
 (A2, zc(ZA, 0.9, -3.0, 1.9), zc(ZA, 0.1, 0.9, 0.4), zc(ZA, 0.2, -3.3, 2.4), zc(ZA, 0, 0.9, 0.5), 31, 31, 5.0),           # 222 light up
 (A3, zc(ZB, 0.5, -3.7, 1.7), zc(ZB, 0, 0, 1.45), zc(ZB, 0.0, -3.4, 1.65), zc(ZB, 0, 0, 1.45), 32, 33, 3.0),              # 15x counter
 (A4, zc(ZC, -0.6, -3.7, 1.6), zc(ZC, 0, 0, 1.4), zc(ZC, 0.0, -3.4, 1.6), zc(ZC, 0, 0, 1.4), 32, 33, 3.0),                # empathy X
 (A5, zc(ZDz, 0.0, -4.4, 1.8), zc(ZDz, 0, 0, 1.5), zc(ZDz, 0.25, -4.0, 1.75), zc(ZDz, 0.1, 0, 1.5), 32, 33, 3.2),          # young vs old
 (A6, zc(ZE, -1.2, -3.6, 1.3), zc(ZE, 0, 0, 1.35), zc(ZE, 0.3, -3.5, 1.5), zc(ZE, 0, 0, 1.35), 32, 33, 3.0),              # ?
 (A7, (0.7, -3.3, 1.7), (0.0, 0, 1.95), (0.0, -2.55, 1.85), (0.0, 0, 2.0), 33, 33, 3.2),                                  # "kamu sudah menguap?" into frame 0
]
WORLDS = [(0.0, ORANGE), (A1, REDW), (A3, YELW), (A4, WHT), (A5, TEALW), (A6, REDW), (A7, ORANGE)]
def yc(t, per, ph, hold=0.35):   # periodic yawn: opens, holds, closes
    u = ((t - ph) % per) / per; return ease(u / 0.35) if u < 0.35 else (1.0 if u < 0.35 + hold else 1 - ease((u - 0.35 - hold) / 0.2))
def pose(t):
    ANCH.clear(); w = 2 * math.pi / TOTAL; world(t)
    only(t, {CEN: [(0, A1), (A7, TOTAL + 1)], ZA: [(A1, A3)], ZB: [(A3, A4)], ZC: [(A4, A5)], ZDz: [(A5, A6)], ZE: [(A6, A7)]})
    # centre: wide open at t = 0 (loop), trembling; the final yawn opens on "menguap belum"
    y = 1.0 - ease((t - 2.3) / 0.6) if t < 6 else ease((t - (TOTAL - 1.9)) / 1.3); T0.yawn(y * (1 - 0.05 * (0.5 + 0.5 * math.sin(w * 60 * t))), 0.05 * math.sin(w * 3 * t))
    g = back((t - 0.95) / 0.45) if t < 6 else 0.0
    for T, base in ((T1_, 0.95), (T2_, 0.95)): popscale(T.R, g, (base,) * 3)
    if g > 0.01: T1_.yawn(ease((t - 1.4) / 0.6), 0.06); T2_.yawn(0.0, 0.07 * math.sin(9 * t))
    # crowd
    for o, h, m, d, n in PPL:
        s = back((t - A1 - 0.1 - 0.018 * d) / 0.35) if t < A3 + 1 else 0.0; s = max(s, 0.001)
        u = clamp((t - A2 - 0.35 - 1.5 * n / 222) / 0.25) if n is not None else 0.0
        o.data = PBY.data if u > 0.3 else PB.data; k = 1 + 0.5 * math.sin(math.pi * u)
        o.scale = (s, s, s * k); h.scale = (0.075 * s,) * 3; h.location.z = 0.1 + 0.26 * k
        if m: m.location.z = h.location.z; m.scale = (0.03 * max(u, 0.001), 0.02 * max(u, 0.001), 0.04 * max(u, 0.001)); m.hide_render = u < 0.02
    popscale(N328, back((t - A1 - 0.4) / 0.4) if t < A2 + 0.3 else 0.0); popscale(N222, back((t - A2 - 0.35) / 0.4))
    # counter
    n = int(clamp((t - A3 - 0.3) / 1.7) * 14.999) + 1; CNT.data.body = f"{n}x"; TB.yawn(abs(math.sin(math.pi * (t - A3) * 2.2)) ** 0.7)
    b = 1 + 0.12 * math.exp(-10 * ((t - A3) * 8.8 % 1.0) / 8.8 * 3); CNT.scale = (b, b, b)
    hb = 1 + 0.06 * math.sin(2 * math.pi * 1.3 * t); HRT.scale = (hb,) * 3; popscale(XC, back((t - wt("tidak") + 0.1) / 0.3))
    TY.yawn(yc(t, 1.5, A5o + 0.1), 0.05); TO.yawn(0.18 * yc(t, 1.7, A5o + 1.0), 0.03 * math.sin(3 * t))
    QM.rotation_euler = (0, 0, 0.55 * math.sin(1.6 * (t - A6) - 0.6))
    ANCH["hold"] = tuple(zw(T2_.H2, (0, -0.2, 0.55))); ANCH["yn"] = tuple(zw(T1_.H2, (0, -0.2, 0.55)))
    ANCH["old"] = tuple(zw(TO.H2, (0, -0.2, 0.5))); ANCH["young"] = tuple(zw(TY.H2, (0, -0.2, 0.5)))
    shot_cam(t)
