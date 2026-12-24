# ---------------- #27 "Matamu punya titik buta" (MATAMU PART 2): giant eye + ball swallowed by a hole, phone-size blind-spot test (static camera), eye cutaway with nerve exit, rods/cones carpet with a hole, brain patching the hole ----------------
YELW = (0.95, 0.46, 0.02); WHT = (0.80, 0.78, 0.75); REDW = (0.42, 0.008, 0.015); TEALW = (0.01, 0.26, 0.28); ORANGE = (0.85, 0.20, 0.015)
EYEW = M("eyew", (0.95, 0.94, 0.92), 0.12); IRIS = M("iris", (0.02, 0.28, 0.5), 0.25, 0.0, (0.01, 0.2, 0.4), 0.35); IRISR = M("irisr", (0.005, 0.05, 0.12), 0.3); PUP = M("pup", (0.004, 0.004, 0.005), 0.05); HL = M("hl", (1, 1, 1), 0.1, 0.0, (1, 1, 1), 6.0)
LID = M("lid", (0.72, 0.42, 0.28), 0.5); RBALL = gm("rball", (0.9, 0.01, 0.015), 0.15, 0.25); HOLE = M("hole", (0.002, 0.002, 0.003), 0.9); NERVE = gm("nerve", (1.0, 0.62, 0.08), 0.35, 0.25)
RETI = M("reti", (0.85, 0.2, 0.12), 0.45, 0.0, (0.6, 0.1, 0.05), 0.2); ROD = gm("rod", (0.95, 0.75, 0.6), 0.3, 0.05); CONE = gm("cone", (0.05, 0.35, 0.9), 0.3, 0.1)
BRAING = M("braing", (0.9, 0.4, 0.46), 0.3, 0.0, (1.0, 0.3, 0.4), 0.15)
def eye(parent, loc, r, look=(0, 0)):
    E = root("eye"); E.parent = parent; E.location = loc; B = piv("eb", E, (0, 0, 0)); sph("ew", r, (0, 0, 0), EYEW, B).data.polygons
    for nm, rad, y, sy, mt in (("ir", 0.47, -0.83, 0.34, IRISR), ("ii", 0.42, -0.86, 0.36, IRIS), ("ip", 0.2, -0.93, 0.42, PUP)):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=rad * r, location=(0, y * r, 0), segments=64, ring_count=32, rotation=(0, 0, 0)); o = bpy.context.object; bpy.ops.object.shade_smooth(); link(o, B, mt); o.scale = (1, sy, 1)
    for k in range(18):
        a = 2 * math.pi * k / 18; tube_path("is", [(0.23 * r * math.cos(a), -1.0 * r, 0.23 * r * math.sin(a)), (0.37 * r * math.cos(a), -0.945 * r, 0.38 * r * math.sin(a))], 0.012 * r, CONE, B, 2)
    sph("eh", 0.07 * r, (0.14 * r, -1.03 * r, 0.16 * r), HL, B)
    lids = []; prof = [(1.06 * r * math.cos(a), 1.06 * r * math.sin(a)) for a in [math.pi / 2 * k / 12 for k in range(12)]] + [(0.01, 1.06 * r)]
    for k in range(2):
        pv = piv("lp", E, (0, 0, 0)); lathe("ld", prof, LID, pv, 64); lids.append(pv)
        if k == 0:
            for j in range(9):
                ph = math.radians(-60 + 15 * j); q = Vector((1.06 * r * math.sin(ph), -1.06 * r * math.cos(ph), 0)); tube_path("lash", [tuple(q), tuple(q * 1.14 + Vector((0, 0, -0.05 * r)))], 0.018 * r, HAIR, pv, 3)
    return E, B, lids
def set_lids(l, c): l[0].rotation_euler = (math.radians(-38 + 80 * c), 0, 0); l[1].rotation_euler = (math.radians(217 - 12 * c), 0, 0)
CEN = root("cen"); cyl("cb", 2.6, 0.14, (0, 0, 0.07), WSLAB, CEN, verts=96)
BIG, BB, BL = eye(CEN, (0, 0, 1.12), 0.86)
HO = root("ho"); HO.parent = CEN; HO.location = (0.40, -1.35, 0.62); torus("hr", 0.25, 0.05, (0, 0, 0), BLACKM, HO, (math.pi / 2, 0, 0)); c_ = cyl("hc", 0.25, 0.02, (0, 0.01, 0), HOLE, HO, (math.pi / 2, 0, 0)); BA = sph("ba", 0.2, (0, 0, 0), RBALL, CEN)
ZD = {"t": 0, "a": 90, "b": 180, "c": 270}
def Z(k): return root("z_" + k, zone_at(ZD[k]), math.radians(ZD[k] + 90))
# T: the test. flat white wall, plus on the left, red ball on the right (77% of the frame width apart; ball < 1 cm on a phone)
ZT = Z("t"); TW = plane("tw", 9, 9, (0, 0.3, 1.5), WSLAB, ZT)
PLS = root("pls", (-0.62, 0, 1.0)); PLS.parent = ZT; box("p1", (0.2, 0.04, 0.05), (0, 0, 0), BLACKM, PLS); box("p2", (0.05, 0.04, 0.2), (0, 0, 0), BLACKM, PLS)
TBL_ = sph("tb", 0.105, (0.62, 0, 0.95), RBALL, ZT)
FNG = None
# A: eye cutaway from the side: shell halves, retina lining, nerve fibres bundle out through one hole
ZA = Z("a"); cyl("as", 1.9, 0.12, (0, 0, 0.06), WSLAB, ZA, verts=72); EC = root("ec", (0, 0, 1.3)); EC.parent = ZA
def halfshell(name, r, mat, parent, a0=-90, a1=90):   # half sphere, open towards the camera (-y)
    vs = []; fs = []; n = 40; m = 24
    for i in range(m + 1):
        ph = math.pi * i / m
        for k in range(n + 1): th = math.pi * k / n; vs.append((r * math.cos(ph), r * math.sin(ph) * math.sin(th), r * math.sin(ph) * math.cos(th)))
    for i in range(m):
        for k in range(n): a = i * (n + 1) + k; fs.append((a, a + 1, a + n + 2, a + n + 1))
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    for p in me.polygons: p.use_smooth = True
    md = o.modifiers.new("s", "SOLIDIFY"); md.thickness = 0.05; return link(o, parent, mat)
halfshell("sh1", 1.0, EYEW, EC); halfshell("sh2", 0.93, RETI, EC)
cn = sph("cornea", 0.42, (-0.82, 0, 0), GLASSW if "GLASSW" in globals() else GLASS, EC); ln = sph("lens", 0.3, (-0.62, 0, 0), TEAR, EC); ln.scale = (0.45, 1, 1); 
HX = Vector((0.90, 0.10, -0.16)); FIB = []
for k in range(26):
    a = math.radians(-115 + 230 * k / 25)
    st = Vector((0.86 * math.cos(a), 0.22 + 0.2 * ((k * 7) % 5) / 5, 0.86 * math.sin(a))); 
    if st.x < -0.45: continue
    mid = (st + HX).normalized() * 0.84; mid.y = 0.25
    P = smooth([tuple(st), tuple(mid), tuple(HX), tuple(HX + Vector((0.35, 0.02 + 0.03 * math.sin(k), -0.06 + 0.05 * math.cos(k * 2.4)))), tuple(HX + Vector((0.95, 0.02 + 0.03 * math.sin(k), -0.2 + 0.05 * math.cos(k * 2.4))))], 8)
    tube_path(f"fb{k}", P, 0.016, NERVE, EC, 3); FIB.append(P)
HR = torus("hr2", 0.15, 0.03, tuple(HX + Vector((0.02, 0, 0))), BLACKM, EC, (0, math.pi / 2, 0))
SG = [ico(f"sg{k}", 0.038, HL, EC) for k in range(24)]
# B: carpet of light cells with a bare round hole
ZB = Z("b"); box("bs", (3.4, 3.4, 0.14), (0, 0, 0.07), RETI, ZB, bevel=0.04); CLS = []
rr = random.Random(3)
for i in range(17):
    for j in range(17):
        x = -1.6 + 0.2 * i + (0.1 if j % 2 else 0); y = -1.6 + 0.2 * j; d = math.hypot(x, y - 0.05)
        if d < 0.62 or x > 1.62: continue
        isc = rr.random() < 0.14; o = cyl("cl", 0.075 if not isc else 0.085, 0.42 if not isc else 0.34, (x, y, 0.35), ROD if not isc else CONE, ZB, verts=14); CLS.append((o, d))
        md = None
HOB = cyl("hob", 0.56, 0.02, (0, 0.05, 0.145), HOLE, ZB, verts=64); torus("hobr", 0.57, 0.03, (0, 0.05, 0.15), BLACKM, ZB)
PH = [ico(f"ph{k}", 0.05, YEL, ZB) for k in range(16)]
# C: the brain patches the hole in a picture wall
ZC = Z("c"); cyl("cs", 2.0, 0.12, (0, 0, 0.06), WSLAB, ZC, verts=72); TL = []
for i in range(9):
    for j in range(9):
        mt = (YEL, ORG, CRIM, TEAL)[(i + j) % 4]; o = box("tl", (0.2, 0.06, 0.2), (-0.88 + 0.22 * i, 0.45, 0.35 + 0.22 * j), mt, ZC, bevel=0.015); h = math.hypot(i - 4, j - 4)
        TL.append((o, h, (i, j)))
def hemi_mesh(sx):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=110, v_segments=72, radius=1.0)
    for v in bm.verts:
        p = v.co.copy(); q = Vector((p.x * 0.6 + sx * 7, p.y, p.z)); q += 0.35 * noise.noise_vector(q * 1.6)
        g = min(1.0, abs(noise.noise(q * 3.3)) * 6.5); r = 0.90 + 0.10 * math.sqrt(g); v.co = Vector((p.x * 0.33 * r + sx * 0.255, p.y * 0.74 * r, (p.z * 0.54 if p.z > 0 else p.z * 0.40) * r))
    me = bpy.data.meshes.new("hemi"); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(BRAING); return me
BR = root("br"); BR.parent = ZC; BR.scale = (0.62,) * 3
for sx in (-1, 1): o = bpy.data.objects.new("hemi", hemi_mesh(sx)); bpy.context.collection.objects.link(o); o.parent = BR
face(piv("bf", BR, (0, -0.33, 0.02)), 0.5)
def hero_path(t): return zw(BIG, (0, 0, 0)), 0.0
def zc(Zr, x, y, z): return tuple(zw(Zr, (x, y, z)))
bpy.context.view_layer.update()
def W(w, n=0, d=0.35): return max(0.0, wt(w, n) - d)
B0 = W("tutup"); B1 = W("satu"); B2 = W("dua"); B3 = W("tiga"); B4 = W("coba"); BH = wt("bola")
TC = zc(ZT, 0.0, -2.62, 1.08); TT_ = zc(ZT, 0.0, 0, 1.08)
SHOTS = [
 (0.0, (0.0, -3.9, 1.45), (0.0, 0, 1.42), (0.0, -3.6, 1.42), (0.0, 0, 1.4), 33, 34, 3.0),                             # giant eye, ball drops into the hole (claim)
 (1.75, (0.95, -3.2, 1.2), (0.3, -0.5, 1.1), (0.75, -2.9, 1.15), (0.35, -0.6, 1.05), 33, 34, 3.0),                   # push to the hole: "buktikan"
 (B0, TC, TT_, TC, TT_, 33, 33, 8.0),                                                                                   # THE TEST: camera locked
 (B1, zc(ZA, -0.5, -3.6, 1.7), zc(ZA, 0.1, 0, 1.45), zc(ZA, 0.9, -2.7, 1.5), zc(ZA, 0.55, 0, 1.35), 32, 34, 3.0),       # nerve exit
 (B2, zc(ZB, 0.0, -3.0, 3.0), zc(ZB, 0, 0.2, 0.3), zc(ZB, 0.35, -2.2, 2.1), zc(ZB, 0, 0.1, 0.2), 32, 34, 3.0),            # cells + bare hole
 (B3, zc(ZC, -0.5, -3.7, 1.6), zc(ZC, 0, 0, 1.45), zc(ZC, 0.2, -3.4, 1.6), zc(ZC, 0, 0, 1.45), 32, 33, 3.0),              # brain patches
 (B4, (0.6, -4.1, 1.5), (0.0, 0, 1.42), (0.0, -3.9, 1.45), (0.0, 0, 1.42), 33, 33, 3.0),
]
WORLDS = [(0.0, YELW), (B0, WHT), (B1, TEALW), (B2, REDW), (B3, ORANGE), (B4, YELW)]
def pose(t):
    ANCH.clear(); w = 2 * math.pi / TOTAL; world(t)
    only(t, {CEN: [(0, B0), (B4, TOTAL + 1)], ZT: [(B0, B1)], ZA: [(B1, B2)], ZB: [(B2, B3)], ZC: [(B3, B4)]})
    # ball falls into the hole (period = TOTAL / 14, phase so frame 0 = half swallowed)
    per = TOTAL / 14; u = ((t / per) + 0.62) % 1.0
    if u < 0.55: q = ease(u / 0.55); BA.location = Vector((0.95 - 0.55 * q, -1.75, 1.3 + 0.35 * math.sin(math.pi * q) - 0.68 * q)); s = min(1.0, u / 0.12)
    else: q = (u - 0.55) / 0.3; BA.location = Vector((0.40, -1.75 + 0.36 * clamp(q), 0.62)); s = 1 - ease(q)
    BA.scale = (max(s, 0.001),) * 3; BA.hide_render = s < 0.02
    bl = max(0.0, 1 - abs(((t - 1.2) % (TOTAL / 7)) - 0.12) / 0.12); set_lids(BL, bl)
    BB.rotation_euler = (math.radians(6), 0, math.radians(8) + 0.05 * math.sin(w * 6 * t))
    pu = 1 + 0.12 * math.sin(2 * math.pi * 1.2 * t) if t < BH - 0.3 else 1.0; PLS.scale = (pu,) * 3
    for k, o in enumerate(SG): o.location = along(FIB[k % len(FIB)], (t * 0.55 + k * 0.37) % 0.999)
    HR.scale = (1 + 0.12 * math.sin(5 * t),) * 3
    for o, d in CLS: s = back((t - B2 + 0.35 - 0.16 * (2.2 - d)) / 0.35) if B2 - 0.8 <= t < B3 + 1 else 0.0; o.scale.z = max(s, 0.01)
    for k, o in enumerate(PH):
        u = ((t * 0.9 + k * 0.137) % 1.0); a = k * 2.4; rad = 0.42 * math.sqrt((k % 8 + 0.5) / 8) if k < 8 else 0.8 + 0.5 * ((k * 5) % 8) / 8
        z0 = 0.18 if k < 8 else 0.6; o.location = (rad * math.cos(a), 0.05 + rad * math.sin(a), z0 + 2.2 * (1 - u)); o.scale = (0.05,) * 3
    g = clamp((t - wt("diam-diam") + 0.2) / 1.1); n = 0
    for o, h, ij in TL:
        if h > 1.9: continue
        s = back(clamp(g * 13 - n) / 1.0) if g > 0 else 0.0; n += 1; popscale(o, s)
    BR.location = (0.95 * math.cos(3.2 * t) * (0.4 if g < 1 else 0.6) + 0.1, -0.55, 0.75 + 0.1 * math.sin(6 * t)); BR.rotation_euler = (0.1, 0.12 * math.sin(6 * t), 0.2 * math.sin(3.2 * t))
    ANCH["exit"] = tuple(zw(EC, tuple(HX + Vector((0.02, 0, 0.12))))); ANCH["nerve"] = tuple(zw(EC, (1.55, 0, -0.2))); ANCH["light"] = tuple(zw(EC, (-0.8, 0, 0.3)))
    ANCH["hole"] = tuple(zw(ZB, (0, 0.05, 0.2))); ANCH["cells"] = tuple(zw(ZB, (-1.0, 0.8, 0.6))); ANCH["brain"] = tuple(zw(BR, (0, 0, 0.5)))
    shot_cam(t)
