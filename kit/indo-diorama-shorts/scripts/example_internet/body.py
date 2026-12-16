random.seed(5)
bpy.ops.mesh.primitive_plane_add(size=120, location=(0, 0, 0)); link(bpy.context.object, None, FLOOR)
RING = 7.0
def zone_at(deg, r=RING): a = math.radians(deg); return Vector((r * math.cos(a), r * math.sin(a), 0))
bpy.ops.object.light_add(type="SUN"); SUNL = bpy.context.object; SUNL.data.energy = 2.0; SUNL.data.angle = math.radians(10)
SUNL.data.color = (1.0, 0.93, 0.84); SUNL.rotation_euler = (math.radians(50), 0, math.radians(-35))
for deg, col, en in ((-60, (1, 0.86, 0.74), 780), (60, (0.88, 0.92, 1.0), 560), (180, (1, 0.82, 0.7), 560)):
    bpy.ops.object.light_add(type="AREA"); L = bpy.context.object; L.data.size = 9; L.data.energy = en; L.data.color = col
    p = zone_at(deg, 15); L.location = (p.x, p.y, 9); d = Vector((0, 0, 1.0)) - L.location; L.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
def slab(name, parent, w=4.8, d=3.2, h=0.12, r=0.3):
    o = rrect_prism(name, w, d, h, r, ZSLAB, parent); o.rotation_euler = (math.pi / 2, 0, 0); o.location = (0, 0, h / 2)
    box(name + "rim", (w - 0.2, 0.04, 0.02), (0, -d / 2 + 0.02, h), REDG, parent)
def piv(name, parent, loc):
    p = root(name); p.parent = parent; p.location = loc; return p
def mesh_obj(name, vs, fs, mat, parent=None, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.update()
    for p in me.polygons: p.use_smooth = smooth
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return link(o, parent, mat)
def tube_path(name, pts, rad, mat, parent=None, res=6):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = rad; cu.bevel_resolution = res; cu.use_fill_caps = True
    sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts): sp.points[i].co = (*p, 1)
    o = bpy.data.objects.new(name, cu); bpy.context.collection.objects.link(o); cu.materials.append(mat)
    if parent: o.parent = parent
    return o
def torus(name, R, r, loc, mat, parent=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, location=loc, rotation=rot, major_segments=64, minor_segments=12)
    o = bpy.context.object; o.name = name; bpy.ops.object.shade_smooth(); return link(o, parent, mat)
def screen(name, w, h, loc, tex, parent, es=1.2):
    return plane(name, w, h, loc, TM(name + "m", TEX + tex, es), parent)
def phone(name, parent, loc, w, h, tex, es=1.2, rz=0.0, tilt=0.0):
    P = piv(name, parent, loc); P.rotation_euler = (tilt, 0, rz)
    rrect_prism(name + "b", w, h, 0.06 * w / 0.5, w * 0.12, BLACKM, P).location = (0, 0, h / 2)
    s = screen(name + "s", w * 0.9, h * 0.92, (0, -0.033 * w / 0.5 - 0.002, h / 2), tex, P, es)
    return P, s
def interp(pts, u):
    seg = [(Vector(pts[i + 1]) - Vector(pts[i])).length for i in range(len(pts) - 1)]; tot = sum(seg); d = u * tot
    for i, L in enumerate(seg):
        if d <= L: return Vector(pts[i]).lerp(Vector(pts[i + 1]), d / L)
        d -= L
    return Vector(pts[-1])

# ================= CENTRE: a little city around a telecom tower that sends out signal rings =================
CEN = root("cen"); cyl("cenbase", 2.4, 0.14, (0, 0, 0.07), ZSLAB, CEN, verts=96); torus("cenrim", 2.4, 0.016, (0, 0, 0.14), REDG, CEN)
TW = root("tower"); TW.parent = CEN
TH = 3.3
for sx in (-1, 1):
    for sy in (-1, 1):
        tube_path("leg", [(sx * 0.34, sy * 0.34, 0.14), (sx * 0.08, sy * 0.08, TH)], 0.022, STEEL, TW)
for k in range(9):
    z0 = 0.14 + k * (TH - 0.2) / 9; z1 = z0 + (TH - 0.2) / 9
    w0 = 0.34 - 0.26 * (z0 - 0.14) / (TH - 0.14); w1 = 0.34 - 0.26 * (z1 - 0.14) / (TH - 0.14)
    for (ax, ay), (bx, by) in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
        tube_path("br", [(ax * w0, ay * w0, z0), (bx * w1, by * w1, z1)], 0.008, STEEL, TW, 3)
        tube_path("hr", [(ax * w1, ay * w1, z1), (bx * w1, by * w1, z1)], 0.008, REDP if k % 2 else WHITE, TW, 3)
cyl("mast", 0.025, 0.6, (0, 0, TH + 0.3), STEEL, TW, verts=12)
BEACON = sph("beacon", 0.06, (0, 0, TH + 0.62), REDG, TW)
for k, a in enumerate((0, 120, 240)):   # antenna panels + dishes
    r = math.radians(a); box("ant", (0.08, 0.03, 0.34), (0.13 * math.cos(r), 0.13 * math.sin(r), TH - 0.15), WHITE, TW, 0.01, (0, 0, r + math.pi / 2))
    d_ = cyl("dish", 0.09, 0.03, (0.16 * math.cos(r + 1), 0.16 * math.sin(r + 1), TH - 0.6), GREYP, TW, (math.pi / 2, 0, r + 1 + math.pi / 2), 24)
RINGS = [torus(f"ring{k}", 1.0, 0.012, (0, 0, TH + 0.25), SIG[k], CEN) for k in range(4)]
BLD = []
for k in range(16):
    a = k / 16 * 2 * math.pi + 0.2; r = 1.15 + 0.55 * (k % 2) + random.uniform(-0.08, 0.08)
    hgt = random.choice((0.35, 0.5, 0.65, 0.85, 1.1)) * (0.8 if k % 2 else 1.0); wd = random.uniform(0.28, 0.38)
    b = root(f"b{k}"); b.parent = CEN; b.location = (r * math.cos(a), r * math.sin(a), 0.14); b.rotation_euler = (0, 0, a)
    box("bb", (wd, wd, hgt), (0, 0, hgt / 2), (WHITE, GREYP, GRAPH)[k % 3], b, 0.012)
    wins = []
    for rr in range(max(1, int(hgt / 0.17))):
        for cc in (-0.07, 0.07):
            for face in range(4):
                fa = face * math.pi / 2; o = box("w", (0.05, 0.006, 0.06), (0, 0, 0), WINOFF, b)
                lx, ly = cc, -wd / 2 - 0.003; o.location = (lx * math.cos(fa) - ly * math.sin(fa), lx * math.sin(fa) + ly * math.cos(fa), 0.1 + rr * 0.17); o.rotation_euler = (0, 0, fa)
                wins.append(o)
    # rooftop antenna with a small signal light
    cyl("ra", 0.008, 0.16, (0, 0, hgt + 0.08), STEEL, b, verts=8); led = sph("rl", 0.022, (0, 0, hgt + 0.17), PKT, b)
    BLD.append((b, wins, led, a, hgt))
CABLES = []
for k in range(0, 16, 2):
    b, _, _, a, hgt = BLD[k]; p = b.location
    pts = [(0.25 * math.cos(a), 0.25 * math.sin(a), 0.16), (p.x * 0.6, p.y * 0.6, 0.16), (p.x, p.y, 0.16)]
    tube_path("cc", pts, 0.012, CABLE, CEN, 3); CABLES.append(pts)
PKTS = [sph(f"pk{k}", 0.028, (0, 0, 0), PKT, CEN) for k in range(16)]
WALK = [(person((0, 0, 0)), k / 10 * 2 * math.pi, 2.05 + 0.12 * (k % 2), 0.06 * (1 if k % 3 else -1)) for k in range(10)]
for o in [p for p, *_ in WALK]: o.parent = CEN
TREES = []
for k in range(7):
    a = (k + 0.5) / 7 * 2 * math.pi; t_ = root("tree"); t_.parent = CEN; t_.location = (2.2 * math.cos(a), 2.2 * math.sin(a), 0.14)
    cyl("tt", 0.015, 0.12, (0, 0, 0.06), WOOD, t_, verts=8); sph("tl", 0.075, (0, 0, 0.17), LEAF, t_)

ZD = {"ojek": -38, "qris": 18, "chat": 72, "sea": 135, "dc": 205}
def Z(k): return root("z_" + k, zone_at(ZD[k]), math.radians(ZD[k] + 90))

# ================= Z1: ojek road loop + map phone; a satellite beams GPS down to the phone =================
Z1 = Z("ojek"); slab("z1s", Z1)
TRK = []
for k in range(64):
    a = k / 64 * 2 * math.pi; TRK.append((0.25 + 1.05 * math.cos(a), -0.35 + 0.62 * math.sin(a), 0.125))
vs = []; fs = []
for k in range(64):
    a = k / 64 * 2 * math.pi
    for rr in (-0.11, 0.11): vs.append((0.25 + (1.05 + rr) * math.cos(a), -0.35 + (0.62 + rr) * math.sin(a), 0.128))
for k in range(64):
    i, j = 2 * k, 2 * ((k + 1) % 64); fs.append((i, j, j + 1, i + 1))
mesh_obj("road", vs, fs, ASPH, Z1, False)
for k in range(0, 64, 4):
    p, q = Vector(TRK[k]), Vector(TRK[k + 1]); m_ = (p + q) / 2; ang = math.atan2(q.y - p.y, q.x - p.x)
    box("dash", (0.05, 0.012, 0.004), (m_.x, m_.y, 0.131), WHITE, Z1, 0, (0, 0, ang))
box("isl", (1.5, 0.75, 0.04), (0.25, -0.35, 0.14), M("grass", (0.08, 0.14, 0.08), 0.85), Z1, 0.02)
for k, (x, y) in enumerate(((-0.1, -0.4), (0.25, -0.25), (0.6, -0.42))):
    cyl("it", 0.012, 0.1, (x, y, 0.21), WOOD, Z1, verts=8); sph("il", 0.06, (x, y, 0.29), LEAF, Z1)
def scooter(name, col):
    S = root(name); S.parent = Z1
    box("sb", (0.16, 0.05, 0.05), (0, 0, 0.06), col, S, 0.015); box("ss", (0.07, 0.05, 0.03), (-0.03, 0, 0.1), BLACKM, S, 0.01)
    box("sf", (0.02, 0.04, 0.08), (0.07, 0, 0.1), col, S, 0.008); cyl("sh", 0.006, 0.09, (0.075, 0, 0.14), STEEL, S, (math.pi / 2, 0, 0), 8)
    for x in (-0.06, 0.07): torus("wh", 0.025, 0.01, (x, 0, 0.028), TIRE, S, (math.pi / 2, 0, 0))
    rp = bpy.data.objects.new("rider", PM); bpy.context.collection.objects.link(rp); rp.parent = S; rp.location = (-0.02, 0, 0.06); rp.scale = (0.8, 0.8, 0.8)
    rp.material_slots[0].link = "OBJECT"; rp.material_slots[0].material = M(name + "jk", (0.1, 0.45, 0.2), 0.6)   # green ojek jacket (generic)
    sph("helm", 0.03, (-0.02, 0, 0.215), col, S)
    return S
SCOOT = [scooter(f"sc{k}", (REDP, WHITE, REDP, GREYP)[k]) for k in range(4)]
MAPP, MAPS = phone("mapph", Z1, (-1.15, 0.45, 0.12), 0.62, 1.18, "map_on.png", 1.4, math.radians(12))
MAP_ON, MAP_OFF = MAPS.data.materials[0], TM("mapoff", TEX + "map_off.png", 1.0)
SPIN = torus("spin", 0.09, 0.012, (0, -0.045, 0.62), REDG, MAPP, (math.pi / 2, 0, 0))
GDOT = sph("gdot", 0.035, (0.08, -0.05, 0.5), PKT, MAPP); GHALO = torus("ghalo", 0.06, 0.006, (0.08, -0.05, 0.5), PKT, MAPP, (math.pi / 2, 0, 0))
# satellite on a thin curved stand (behind, high)
SAT = root("sat"); SAT.parent = Z1; SAT.location = (0.55, 1.0, 2.35)
box("satb", (0.22, 0.22, 0.28), (0, 0, 0), GOLD, SAT, 0.02)
for sx in (-1, 1):
    box("panel", (0.5, 0.01, 0.2), (sx * 0.38, 0, 0), M("solar", (0.03, 0.05, 0.12), 0.25, 0.6), SAT, 0.005)
    for k in range(4): box("pl", (0.004, 0.012, 0.2), (sx * (0.16 + k * 0.12), 0, 0), STEEL, SAT)
cyl("satd", 0.08, 0.03, (0, 0, -0.16), WHITE, SAT, verts=24)
tube_path("stand", [(0.55, 1.2, 0.12), (0.55, 1.25, 1.2), (0.55, 1.1, 2.2)], 0.012, STEEL, Z1, 3)
GBEAM = cyl("gbeam", 0.018, 1.0, (0, 0, 0), CYB, Z1, verts=12)
for k in range(2): person((-1.7 + k * 0.2, -0.9, 0.12), Z1, WHITE, math.pi / 2)

# ================= Z2: warung with a QR stand; payments fly from a phone; then a column of 200 juta stacks up =================
Z2 = Z("qris"); slab("z2s", Z2)
WR = root("warung"); WR.parent = Z2; WR.location = (-0.35, 0.35, 0.12)
box("counter", (1.3, 0.45, 0.5), (0, 0, 0.25), WOOD, WR, 0.015); box("ctop", (1.36, 0.5, 0.03), (0, 0, 0.515), M("ctopm", (0.75, 0.73, 0.68), 0.5), WR, 0.01)
for x in (-0.64, 0.64):
    for y in (-0.22, 0.42): cyl("post", 0.018, 1.15, (x, y, 0.575), WOOD, WR, verts=10)
for k in range(10):   # striped awning
    box("aw", (0.135, 0.8, 0.015), (-0.61 + k * 0.135, 0.1, 1.16), REDP if k % 2 == 0 else AWNW, WR, 0, (math.radians(-12), 0, 0))
box("shelf", (1.2, 0.2, 0.02), (0, 0.38, 0.8), WOOD, WR)
for k in range(9):
    col = (REDP, WHITE, GOLD, GREYP, CARD)[k % 5]; box("good", (0.09, 0.08, random.uniform(0.1, 0.17)), (-0.52 + k * 0.13, 0.38, 0.88), col, WR, 0.008)
for k in range(5): cyl("jar", 0.045, 0.14, (-0.45 + k * 0.2, 0.1, 0.6), GLASS, WR, verts=16);
QRS = root("qrs"); QRS.parent = WR; QRS.location = (0.35, -0.1, 0.53); QRS.rotation_euler = (0, 0, math.radians(-12))
box("qrb", (0.26, 0.05, 0.03), (0, 0, 0.015), PLAST, QRS); box("qrp", (0.22, 0.012, 0.3), (0, 0, 0.18), PLAST, QRS, 0.004)
screen("qrf", 0.2, 0.28, (0, -0.0075, 0.18), "qr.png", QRS, 0.5)
seller = person((0.0, 0.25, 0.12), WR, WHITE, math.pi / 2)
CUST = person((0.55, -0.75, 0.12), Z2, WHITE, math.radians(110))
CPH, CPS = phone("cph", Z2, (0.47, -0.62, 0.26), 0.07, 0.13, "pay_on.png", 1.6, math.radians(130), math.radians(-20))
PAY_ON, PAY_OFF = CPS.data.materials[0], TM("payoff", TEX + "pay_off.png", 1.6)
TOK = [cyl(f"tok{k}", 0.035, 0.012, (0, 0, 0), PKT, Z2, (math.pi / 2, 0, 0), 20) for k in range(5)]
XM = root("xmark"); XM.parent = Z2; XM.location = (-0.0, 0.25, 1.05)
for s_ in (-1, 1): box("xb", (0.32, 0.05, 0.06), (0, 0, 0), REDG, XM, 0.01, (0, s_ * math.radians(45), 0))
COL = root("col"); COL.parent = Z2; COL.location = (1.25, 0.1, 0.12)
cyl("colb", 0.2, 0.05, (0, 0, 0.025), GRAPH, COL, verts=40); cyl("colg", 0.17, 1.7, (0, 0, 0.9), GLASS, COL, verts=40)
torus("colr", 0.2, 0.01, (0, 0, 0.05), REDG, COL)
DISCS = [cyl(f"dsc{k}", 0.15, 0.022, (0, 0, 0.065 + k * 0.026), (PKT if k % 6 == 0 else SILVER), COL, verts=32) for k in range(62)]
for k in range(2): person((-1.75 + k * 0.22, -1.0, 0.12), Z2, WHITE, math.pi / 2)

# ================= Z3: chat phone whose bubbles get stuck vs a keypad phone that still gets an SMS =================
Z3 = Z("chat"); slab("z3s", Z3)
CHP, CHS = phone("chph", Z3, (-0.6, 0.25, 0.12), 0.75, 1.42, "chat_on.png", 1.2, math.radians(10))
CHAT_ON, CHAT_OFF = CHS.data.materials[0], TM("chatoff", TEX + "chat_off.png", 1.2)
BUBS = []
for k in range(3):
    b = root(f"bub{k}"); b.parent = Z3
    rrect_prism("bb", 0.34, 0.16, 0.05, 0.07, WHITE, b); box("bt", (0.05, 0.04, 0.05), (0.15, 0, -0.08), WHITE, b, 0, (0, math.radians(45), 0))
    for j in range(3): sph("dt", 0.018, (-0.08 + j * 0.08, -0.03, 0), GRAPH, b)
    bang = root("bang"); bang.parent = b; bang.location = (0.2, -0.04, 0.09)
    sph("bg", 0.05, (0, 0, 0), REDG, bang); box("bx", (0.012, 0.01, 0.04), (0, -0.05, 0.008), WHITE, bang); box("bx2", (0.012, 0.01, 0.012), (0, -0.05, -0.024), WHITE, bang)
    BUBS.append((b, bang))
MINI = root("minitower"); MINI.parent = Z3; MINI.location = (0.95, 0.75, 0.12)
for sx in (-1, 1):
    for sy in (-1, 1): tube_path("ml", [(sx * 0.12, sy * 0.12, 0), (sx * 0.03, sy * 0.03, 1.25)], 0.01, STEEL, MINI, 3)
for k in range(6):
    z = 0.1 + k * 0.2; w_ = 0.12 - 0.09 * z / 1.25
    for (ax, ay), (bx, by) in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
        tube_path("mh", [(ax * w_, ay * w_, z), (bx * w_, by * w_, z)], 0.005, REDP if k % 2 else WHITE, MINI, 2)
sph("mbeac", 0.035, (0, 0, 1.3), REDG, MINI)
MSIG = [M(f"msig{k}", (0.1, 0.6, 0.8), 0.3, 0.0, (0.2, 0.8, 1.0), 5.0, alpha=0.5) for k in range(3)]
MRINGS = [torus(f"mr{k}", 0.4, 0.008, (0, 0, 1.2), MSIG[k], MINI) for k in range(3)]
KP = root("keypad"); KP.parent = Z3; KP.location = (0.55, -0.35, 0.12); KP.rotation_euler = (math.radians(-8), 0, math.radians(-15))
rrect_prism("kb", 0.24, 0.5, 0.05, 0.05, GRAPH, KP).location = (0, 0, 0.25)
KPS = screen("kps", 0.18, 0.15, (0, -0.027, 0.4), "sms_off.png", KP, 1.4)
SMS_OFF, SMS_ON = KPS.data.materials[0], TM("smson", TEX + "sms_on.png", 1.8)
for r_ in range(4):
    for c_ in range(3): box("key", (0.045, 0.012, 0.03), (-0.06 + c_ * 0.06, -0.027, 0.08 + r_ * 0.05), WHITE, KP, 0.004)
ENV = root("env"); ENV.parent = Z3
box("eb", (0.16, 0.012, 0.11), (0, 0, 0), WHITE, ENV, 0.005)
for s_ in (-1, 1): box("ev", (0.1, 0.014, 0.008), (s_ * 0.04, -0.002, 0.02), REDP, ENV, 0, (0, s_ * math.radians(-30), 0))
for k in range(2): person((-1.7 + k * 0.22, -1.0, 0.12), Z3, WHITE, math.pi / 2)

# ================= Z4: CUTAWAY of the sea floor: a cable with glowing fibres, light pulses, a ship, and a big red button =================
Z4 = Z("sea"); slab("z4s", Z4, 5.2, 3.4)
SB = root("seablock"); SB.parent = Z4; SB.location = (-0.15, 0.25, 0.12)
SW, SD, SH = 3.0, 1.5, 1.25
box("bed", (SW, SD, 0.2), (0, 0, 0.1), SAND, SB, 0.01)
for k in range(26):
    sph("rock", random.uniform(0.03, 0.07), (random.uniform(-1.4, 1.4), random.uniform(-0.6, 0.6), 0.2), (GREYP, GRAPH, SAND)[k % 3], SB).scale = (1.3, 1, 0.6)
box("water", (SW, SD, SH - 0.2), (0, 0, 0.2 + (SH - 0.2) / 2), SEA, SB)
WAVES = [box(f"wv{k}", (SW - 0.02, 0.12, 0.02), (0, -SD / 2 + 0.08 + k * 0.135, SH + 0.005), SEATOP, SB, 0.01) for k in range(11)]
for x in (-SW / 2, SW / 2):
    for y in (-SD / 2, SD / 2): box("frame", (0.03, 0.03, SH), (x, y, SH / 2), STEEL, SB)
for y in (-SD / 2, SD / 2): box("frt", (SW, 0.03, 0.03), (0, y, SH), STEEL, SB)
# land on both sides with cable landing stations
for sx in (-1, 1):
    box("land", (0.45, SD, SH - 0.05), (sx * (SW / 2 + 0.24), 0, (SH - 0.05) / 2), CONC, SB, 0.02)
    box("lst", (0.3, 0.3, 0.22), (sx * (SW / 2 + 0.24), 0.2, SH + 0.06), WHITE, SB, 0.015); box("lsd", (0.08, 0.01, 0.12), (sx * (SW / 2 + 0.24), 0.05 - 0.002, SH + 0.01), GRAPH, SB)
CPTS = [(-SW / 2 - 0.24, 0.0, SH + 0.0), (-SW / 2 - 0.05, 0.0, 0.3), (-0.9, 0.0, 0.27), (0.0, 0.0, 0.27), (0.9, 0.0, 0.27), (SW / 2 + 0.05, 0.0, 0.3), (SW / 2 + 0.24, 0.0, SH + 0.0)]
for a_, b_ in ((0, 3), (4, 7)):
    tube_path("cab", CPTS[a_:b_], 0.06, CABLE, SB, 6)
# the opened section: armour ring halves + inner fibres glowing
for x in (-0.45, 0.45): torus("cring", 0.06, 0.012, (x * 0.9 + 0.45 * (1 if x < 0 else -1) * 0.0, 0, 0.27), STEEL, SB, (0, math.pi / 2, 0))
FIBS = []
for k in range(7):
    a = k / 7 * 2 * math.pi; r_ = 0.032 if k else 0.0
    FIBS.append(tube_path("fib", [(-0.02, r_ * math.cos(a), 0.27 + r_ * math.sin(a)), (0.9, r_ * math.cos(a), 0.27 + r_ * math.sin(a))], 0.008, FIBER, SB, 2))
cyl("core", 0.012, 0.95, (0.45, 0, 0.27), STEEL, SB, (0, math.pi / 2, 0), 12)
PULSE = [sph(f"pl{k}", 0.05, (0, 0, 0), PKT, SB) for k in range(7)]
SHIP = root("ship"); SHIP.parent = SB; SHIP.location = (0.3, -0.2, SH + 0.02)
box("hull", (0.5, 0.14, 0.08), (0, 0, 0.04), REDP, SHIP, 0.02); box("deck", (0.48, 0.12, 0.01), (0, 0, 0.085), WHITE, SHIP)
box("cab_", (0.12, 0.1, 0.1), (-0.12, 0, 0.14), WHITE, SHIP, 0.01); box("spool", (0.1, 0.08, 0.08), (0.1, 0, 0.13), GRAPH, SHIP, 0.02)
tube_path("lay", [(0.24, 0, 0.06), (0.35, 0, -0.3), (0.4, 0, -(SH - 0.3))], 0.008, CABLE, SHIP, 3)
BTN = root("button"); BTN.parent = Z4; BTN.location = (1.55, -0.95, 0.12)
box("ped", (0.42, 0.42, 0.5), (0, 0, 0.25), GRAPH, BTN, 0.03); box("pedtop", (0.46, 0.46, 0.04), (0, 0, 0.52), STEEL, BTN, 0.01)
screen("plab", 0.38, 0.095, (0, -0.212, 0.38), "btn_label.png", BTN, 0.4)
torus("bring", 0.13, 0.025, (0, 0, 0.56), GOLD, BTN)
BCAP = root("bcap"); BCAP.parent = BTN; BCAP.location = (0, 0, 0.56)
cyl("bc", 0.12, 0.07, (0, 0, 0.035), REDP, BCAP, verts=40); sph("bdome", 0.12, (0, 0, 0.07), REDP, BCAP).scale = (1, 1, 0.45)
PRESSER = person((1.55, -1.35, 0.12), Z4, WHITE, math.pi / 2)
for k in range(2): person((-2.0 + k * 0.22, -1.15, 0.12), Z4, WHITE, math.pi / 2)

# ================= Z5: data centre (cutaway roof, racks) wired to app tiles; a failure spreads; a clock spins 15 hours =================
Z5 = Z("dc"); slab("z5s", Z5)
DC = root("dc"); DC.parent = Z5; DC.location = (-0.5, 0.4, 0.12)
box("dcf", (1.5, 1.0, 0.04), (0, 0, 0.02), CONC, DC)
for (x, y, w_, d_) in ((0, 0.5, 1.5, 0.05), (-0.75, 0, 0.05, 1.0), (0.75, 0, 0.05, 1.0)): box("dcw", (w_, d_, 0.62), (x, y, 0.33), WHITE, DC, 0.01)
box("dcwl", (1.5, 0.05, 0.2), (0, -0.5, 0.12), WHITE, DC, 0.01)
screen("dcs", 0.6, 0.11, (0, -0.53, 0.14), "dc_sign.png", DC, 0.8)
RACK_OK = TM("rackok", TEX + "rack_ok.png", 2.0); RACK_BAD = TM("rackbad", TEX + "rack_bad.png", 2.2)
RACKS = []
for r_ in range(2):
    for c_ in range(5):
        x = -0.56 + c_ * 0.28; y = -0.18 + r_ * 0.42
        box("rk", (0.2, 0.18, 0.55), (x, y, 0.315), RACKF, DC, 0.008)
        RACKS.append(plane("rf", 0.18, 0.5, (x, y - 0.091, 0.315), RACK_OK, DC))
for k in range(3): box("cool", (0.3, 0.2, 0.12), (-0.5 + k * 0.5, 0.62, 0.7), GREYP, DC, 0.02)
APPS = []; ACABS = []
for k in range(6):
    x = 0.78 + (k % 2) * 0.38; y = -0.75 + (k // 2) * 0.5
    AP = root(f"app{k}"); AP.parent = Z5; AP.location = (x, y, 0.12)
    rrect_prism("ab", 0.3, 0.3, 0.12, 0.06, GRAPH, AP).location = (0, 0, 0.21)
    s = plane("as", 0.24, 0.24, (0, -0.062, 0.21), TM(f"appm{k}", TEX + f"app{k}.png", 1.5), AP)
    APPS.append((AP, s, s.data.materials[0]))
    pts = [(0.25, 0.4 - 0.1 * k, 0.14), (0.52, 0.4 - 0.1 * k, 0.14), (x - 0.15, y + 0.05, 0.14)]
    tube_path("ac", pts, 0.012, CABLE, Z5, 3); ACABS.append(pts)
APP_BAD = TM("appbad", TEX + "app_bad.png", 1.8)
RPK = [sph(f"rp{k}", 0.03, (0, 0, 0), PKT, Z5) for k in range(6)]
CLK = root("clock"); CLK.parent = Z5; CLK.location = (-1.6, -0.55, 0.12)
box("cst", (0.06, 0.06, 0.55), (0, 0.06, 0.275), GRAPH, CLK)
cyl("cface", 0.3, 0.04, (0, 0, 0.85), M("crim", (0.04, 0.04, 0.045), 0.4), CLK, (math.pi / 2, 0, 0), 48)
plane("cfx", 0.585, 0.585, (0, -0.022, 0.85), TM("clockm", TEX + "clock.png", 0.6), CLK)
torus("crr", 0.3, 0.018, (0, -0.0, 0.85), REDG, CLK, (math.pi / 2, 0, 0))
HH = piv("hh", CLK, (0, -0.03, 0.85)); box("hhb", (0.025, 0.008, 0.15), (0, 0, 0.06), GRAPH, HH)
MH = piv("mh", CLK, (0, -0.035, 0.85)); box("mhb", (0.016, 0.008, 0.22), (0, 0, 0.1), REDP, MH)
for k in range(2): person((-1.0 + k * 0.22, -1.1, 0.12), Z5, WHITE, math.pi / 2)

# ---------------- camera (lens + aperture per key): t, cam_ang, cam_r, cam_z, tgt_ang, tgt_r, tgt_z, lens, fstop ----------------
bpy.ops.object.camera_add(); CAM = bpy.context.object; sc.camera = CAM
CAM.data.lens = 32; CAM.data.clip_end = 300; CAM.data.dof.use_dof = True; CAM.data.dof.aperture_fstop = 2.4
K = [
 (0.0, -84, 6.6, 2.5, -84, 0, 1.75, 36, 2.0), (2.2, -78, 7.6, 2.8, -78, 0, 1.7, 34, 2.2),
 (3.6, -40, 11.7, 2.8, -38, 7.0, 0.7, 32, 2.4), (5.6, -40, 11.2, 2.2, -40, 7.0, 0.65, 40, 1.8),
 (7.2, -36, 11.6, 2.0, -40, 7.2, 1.55, 36, 2.0), (9.8, -34, 11.6, 2.5, -37, 7.0, 1.1, 33, 2.2),
 (11.4, 18, 11.7, 2.8, 18, 7.0, 0.75, 32, 2.4), (13.2, 21, 10.8, 1.75, 20, 7.0, 0.7, 50, 1.5),
 (15.6, 25, 11.2, 2.1, 27, 7.0, 0.95, 40, 1.8), (17.9, 28, 11.6, 2.5, 27, 7.0, 1.05, 36, 2.0),
 (19.2, 72, 11.7, 2.8, 72, 7.0, 0.85, 32, 2.4), (21.0, 70, 11.0, 2.0, 71, 7.0, 0.75, 46, 1.6), (23.6, 76, 12.0, 2.6, 75, 7.0, 0.85, 34, 2.2),
 (25.4, 125, 13.6, 3.4, 131, 6.6, 0.8, 30, 2.4), (27.6, 134, 12.6, 2.4, 134, 6.6, 0.7, 30, 2.4), (30.2, 133, 11.0, 1.2, 133, 6.8, 0.55, 46, 1.5),
 (32.6, 148, 10.6, 1.5, 149.5, 6.1, 0.62, 40, 1.8), (34.4, 140, 12.4, 2.6, 139, 6.6, 0.8, 32, 2.4),
 (35.8, 202, 11.7, 2.8, 205, 7.0, 0.75, 32, 2.4), (37.8, 207, 11.6, 2.4, 207, 7.0, 0.65, 34, 2.0), (40.2, 194, 10.9, 1.7, 193, 7.4, 0.85, 44, 1.6),
 (43.0, 236, 8.2, 3.2, 240, 0, 1.3, 32, 2.4), (46.0, 258, 7.0, 2.7, 262, 0, 1.6, 34, 2.2), (49.6, 276, 6.6, 2.5, 276, 0, 1.75, 36, 2.0),
]
def herm(t, idx):
    ts = [k[0] for k in K]; ps = [k[idx] for k in K]; n = len(K)
    if t <= ts[0]: return ps[0]
    if t >= ts[-1]: return ps[-1]
    i = max(j for j in range(n - 1) if ts[j] <= t)
    def tan(j):
        if j == 0 or j == n - 1: return 0.0
        h0, h1 = ts[j] - ts[j - 1], ts[j + 1] - ts[j]; d0, d1 = (ps[j] - ps[j - 1]) / h0, (ps[j + 1] - ps[j]) / h1
        if d0 * d1 <= 0: return 0.0
        w1, w2 = 2 * h1 + h0, h1 + 2 * h0; return (w1 + w2) / (w1 / d0 + w2 / d1)
    h = ts[i + 1] - ts[i]; u = (t - ts[i]) / h
    return ps[i] * (2 * u ** 3 - 3 * u ** 2 + 1) + tan(i) * h * (u ** 3 - 2 * u ** 2 + u) + ps[i + 1] * (-2 * u ** 3 + 3 * u ** 2) + tan(i + 1) * h * (u ** 3 - u ** 2)
def polar(a, r, z): a = math.radians(a); return Vector((r * math.cos(a), r * math.sin(a), z))
def zw(Zr, local): return Zr.matrix_world @ Vector(local)
def look(cl, tg):
    CAM.location = cl; d = Vector(tg) - Vector(cl); CAM.rotation_euler = d.to_track_quat("-Z", "Y").to_euler(); CAM.data.dof.focus_distance = d.length
def hide(o, h):
    o.hide_render = h
    for ch in o.children_recursive: ch.hide_render = h
def popscale(o, g, base=(1, 1, 1)):
    g = max(g, 0.0); o.scale = (base[0] * max(g, 0.001), base[1] * max(g, 0.001), base[2] * max(g, 0.001)); hide(o, g < 0.01)
def setmat(o, m):
    if o.data.materials[0] != m: o.data.materials[0] = m
def emis(mat, v): mat.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = v
ANCH = {}

def pose(t):
    ANCH.clear()
    # ---- centre: signal rings + data packets run while the internet is ON (off at "mati", back on at "online"); loops seamlessly
    toff = wt("mati") + 0.05; ton = wt("online") - 0.2
    on = 1.0 - ease((t - toff) / 0.35) + ease((t - ton) / 0.6)
    on = clamp(on)
    LOOP = TOTAL / 18.0   # ring period that divides the video length -> identical first/last frame
    for k, r in enumerate(RINGS):
        u = ((t / LOOP) + k / 4) % 1.0; s_ = 0.15 + 2.3 * u; r.scale = (s_, s_, s_)
        emis(SIG[k], 5.0 * (1 - u) ** 1.5 * on); hide(r, on < 0.02)
    blink = 0.5 + 0.5 * math.sin(2 * math.pi * t / (TOTAL / 30))
    emis(REDG, 7.0 + (1 - on) * 6.0 * blink)
    for k, p in enumerate(PKTS):
        pts = CABLES[k % len(CABLES)]; u = ((t / (TOTAL / 24)) + k * 0.37) % 1.0
        p.location = interp(pts, u) + Vector((0, 0, 0.02)); hide(p, on < 0.5)
    emis(PKT, 9.0)
    for b, wins, led, a, hgt in BLD:
        setmat(led, PKT if on > 0.5 else PKTR)
    for p, a0, r, sp in WALK:
        aa = a0 + 2 * math.pi * t / TOTAL * (1 if sp > 0 else -1); p.location = (r * math.cos(aa), r * math.sin(aa), 0.145 + 0.01 * abs(math.sin(t * 9 + a0 * 5)))
        p.rotation_euler = (0, 0, aa + (math.pi if sp > 0 else 0))
    # city windows light in a wave on "Indonesia ... online" (229 juta) and stay; before that a steady pattern
    t229 = wt("229") - 0.2
    for i, (b, wins, led, a, hgt) in enumerate(BLD):
        for j, w in enumerate(wins):
            base_on = (j * 7 + i * 3) % 5 == 0
            wave = t > t229 + (a / (2 * math.pi)) * 1.6 + (j % 3) * 0.05 and t < TOTAL - 1.4 - (a / (2 * math.pi)) * 0.8
            setmat(w, WINON if (base_on or wave) else WINOFF)
    ANCH["tower"] = tuple(zw(TW, (0, 0, TH + 0.62))); ANCH["city"] = tuple(zw(CEN, (1.4, -1.3, 0.9)))
    # ---- Z1: scooters ride the loop, slow and stop on "berhenti"; map greys out with a spinner; GPS beam + dot on "GPS"
    tst = wt("berhenti") - 0.1
    def ride(tt):   # distance travelled (fraction of loop) with deceleration after tst
        v = 0.12
        if tt <= tst: return v * tt
        d = min(tt - tst, 1.2); return v * tst + v * (d - d * d / 2.4)
    for k, S in enumerate(SCOOT):
        u = (ride(t) + k / 4) % 1.0; a = u * 2 * math.pi
        S.location = (0.25 + 1.05 * math.cos(a), -0.35 + 0.62 * math.sin(a), 0.125)
        S.rotation_euler = (0, 0, math.atan2(0.62 * math.cos(a), -1.05 * math.sin(a)))
    setmat(MAPS, MAP_OFF if t > tst + 0.3 else MAP_ON)
    hide(SPIN, not (t > tst + 0.3)); SPIN.rotation_euler = (math.pi / 2, t * 5.0, 0)
    tg = wt("gps") - 0.15; gb = clamp((t - tg) / 0.6)
    sp_, ep_ = zw(Z1, (0.55, 1.0, 2.2)), zw(MAPP, (0.08, -0.05, 0.5)); Zi = Z1.matrix_world.inverted()
    a_, b_ = Zi @ sp_, Zi @ ep_; L = (b_ - a_).length * gb
    if gb <= 0: hide(GBEAM, True)
    else:
        hide(GBEAM, False); dirv = (b_ - a_).normalized(); GBEAM.location = a_ + dirv * L / 2
        GBEAM.rotation_euler = dirv.to_track_quat("Z", "Y").to_euler(); GBEAM.scale = (1, 1, max(L, 0.001))
    emis(CYB, 12.0 * (0.8 + 0.2 * math.sin(t * 12)))
    dg = back((t - tg - 0.5) / 0.4); popscale(GDOT, min(dg, 1.1)); hide(GHALO, dg < 0.5)
    hs = 1 + 0.8 * ((t * 1.2) % 1.0); GHALO.scale = (hs, hs, hs)
    SAT.rotation_euler = (0, 0, 0.15 * math.sin(t * 0.6))
    ANCH["ojek"] = tuple(zw(SCOOT[1], (0, 0, 0.25))); ANCH["map"] = tuple(zw(MAPP, (0, -0.05, 1.05))); ANCH["sat"] = tuple(zw(SAT, (0, 0, 0.2)))
    ANCH["gdot"] = tuple(zw(MAPP, (0.08, -0.05, 0.56)))
    # ---- Z2: payment tokens fly phone -> QR stand until "gagal"; X pops; then a disc column counts up to ~200 juta
    tq = wt("qris") - 0.6; tf = wt("gagal") - 0.05
    sp_ = Vector((0.47, -0.62, 0.36)); ep_ = Z2.matrix_world.inverted() @ zw(QRS, (0, 0, 0.2))
    for k, tk in enumerate(TOK):
        st = 10.2 + k * 0.45; u = (t - st) / 0.9
        if st > tf - 0.2 and not (k == 0): pass
        if t < st or u > 1 or st > tf + 0.1: hide(tk, True); continue
        failed = t > tf and st > tf - 1.0
        hide(tk, False)
        if not failed:
            q = sp_.lerp(ep_, u); q.z += 0.35 * math.sin(math.pi * u); tk.location = q; setmat(tk, PKT)
        else:
            u2 = clamp((t - tf) / 0.6); q = sp_.lerp(ep_, 0.5); q.z += 0.35 - 0.5 * u2 * u2; tk.location = q; setmat(tk, PKTR)
        tk.rotation_euler = (math.pi / 2, 0, t * 6)
    setmat(CPS, PAY_OFF if t > tf else PAY_ON)
    xg = back((t - tf) / 0.35) * (1 - ease((t - 15.2) / 0.4)); popscale(XM, min(xg, 1.1))
    XM.rotation_euler = (0, 0, 0)
    t200 = wt("200") - 0.3
    for k, dsc in enumerate(DISCS):
        g = back((t - t200 - k * 0.035) / 0.18); popscale(dsc, min(g, 1.08))
    ANCH["qr"] = tuple(zw(QRS, (0, 0, 0.42))); ANCH["cph"] = tuple(zw(CPH, (0, 0, 0.18))); ANCH["col"] = tuple(zw(COL, (0, 0, 1.85)))
    ANCH["warung"] = tuple(zw(WR, (-0.4, 0, 1.25)))
    # ---- Z3: bubbles rise from the chat phone, stall on "terkirim" with red "!"; tower rings reach the keypad phone; envelope on "SMS"
    tw_ = wt("whatsapp") - 0.4; tk_ = wt("terkirim") - 0.1
    for k, (b, bang) in enumerate(BUBS):
        st = tw_ - 1.2 + k * 0.45; u = clamp((t - st) / 1.6)
        stall = 0.45 + 0.08 * k
        if t > tk_: u = min(u, stall)
        hide(b, t < st)
        b.location = Vector((-0.6 + 0.12 * k, 0.05, 1.0)).lerp(Vector((-0.1 + 0.15 * k, -0.2, 1.75 + 0.16 * k)), eout(u))
        b.location.z += 0.02 * math.sin(t * 3 + k)
        g = back((t - tk_ - 0.15 * k) / 0.3); popscale(bang, min(g, 1.12))
    setmat(CHS, CHAT_OFF if t > tk_ else CHAT_ON)
    for k, r in enumerate(MRINGS):
        u = ((t * 0.7) + k / 3) % 1.0; s_ = 0.2 + 1.6 * u; r.scale = (s_, s_, s_); emis(MSIG[k], 5.0 * (1 - u) ** 1.5)
    tsms = wt("sms") - 0.5; ue = clamp((t - tsms) / 0.9)
    ps_ = Vector((0.95, 0.75, 1.25)); pe_ = Z3.matrix_world.inverted() @ zw(KP, (0, -0.05, 0.62))
    if 0 < ue < 1:
        hide(ENV, False); q = ps_.lerp(pe_, eout(ue)); q.z += 0.25 * math.sin(math.pi * ue); ENV.location = q; ENV.rotation_euler = (0, 0, math.radians(-15))
    else: hide(ENV, True)
    setmat(KPS, SMS_ON if t > tsms + 0.9 else SMS_OFF)
    ANCH["chat"] = tuple(zw(CHP, (0, 0, 1.5))); ANCH["bub"] = tuple(zw(BUBS[1][0], (0, 0, 0.12))); ANCH["kp"] = tuple(zw(KP, (0, 0, 0.6)))
    ANCH["mtower"] = tuple(zw(MINI, (0, 0, 1.35)))
    # ---- Z4: waves bob; light pulses run through the cable forever; the button is pressed on "tombol" -> nothing stops
    for k, w in enumerate(WAVES): w.location.z = SH + 0.005 + 0.012 * math.sin(t * 2.2 + k * 0.8)
    t99 = wt("99%") - 0.3; boost = 1 + 0.6 * ease((t - t99) / 0.6) * (1 - ease((t - 31.0) / 1.0))
    emis(FIBER, 7.0 * boost)
    for k, p in enumerate(PULSE):
        u = ((t / (TOTAL / 30)) + k / 7) % 1.0; p.location = interp(CPTS, u) + Vector((0, -0.0, 0.0))
        s_ = 0.9 + 0.3 * boost; p.scale = (s_, s_, s_)
    SHIP.location.z = SH + 0.02 + 0.012 * math.sin(t * 1.9); SHIP.rotation_euler = (0.03 * math.sin(t * 1.7), 0, 0)
    tb = wt("tombol") - 0.2; pr = math.sin(math.pi * clamp((t - tb) / 0.5))
    BCAP.location.z = 0.56 - 0.045 * pr
    PRESSER.location = (1.55, -1.35 + 0.18 * ease((t - tb + 1.0) / 0.8) - 0.18 * ease((t - tb - 1.2) / 0.8), 0.12 + 0.03 * pr)
    ANCH["cable"] = tuple(zw(SB, (0.45, 0, 0.45))); ANCH["ship"] = tuple(zw(SHIP, (0, 0, 0.25))); ANCH["btn"] = tuple(zw(BTN, (0, 0, 0.72)))
    ANCH["land"] = tuple(zw(SB, (-SW / 2 - 0.24, 0.2, SH + 0.25)))
    # ---- Z5: packets run DC -> apps; on "gangguan" racks turn red, red pulses travel, app screens flip one by one; clock spins ~15 h
    tgg = wt("gangguan") - 0.1
    bad = t > tgg
    for k, rf in enumerate(RACKS): setmat(rf, RACK_BAD if t > tgg + 0.05 * k else RACK_OK)
    for k, p in enumerate(RPK):
        pts = ACABS[k]; u = ((t * 0.8) + k * 0.17) % 1.0; p.location = interp(pts, u); setmat(p, PKTR if bad else PKT)
    for k, (AP_, s, m0) in enumerate(APPS): setmat(s, APP_BAD if t > tgg + 0.6 + 0.22 * k else m0)
    t15 = wt("hampir", 1) - 0.1; cu = ease((t - t15) / 1.6)
    MH.rotation_euler = (0, 2 * math.pi * 15 * cu, 0); HH.rotation_euler = (0, 2 * math.pi * 15 / 12 * cu, 0)
    ANCH["dc"] = tuple(zw(DC, (0, 0, 0.9))); ANCH["apps"] = tuple(zw(APPS[3][0], (0, 0, 0.45))); ANCH["clock"] = tuple(zw(CLK, (0, 0, 1.2)))
    # ---- camera
    cl = polar(herm(t, 1), herm(t, 2), herm(t, 3)); tg_ = polar(herm(t, 4), herm(t, 5), herm(t, 6)); look(cl, tg_)
    CAM.data.lens = herm(t, 7); CAM.data.dof.aperture_fstop = herm(t, 8)

def anchors_px():
    from bpy_extras.object_utils import world_to_camera_view
    bpy.context.view_layer.update(); out = {}
    for k, v in ANCH.items():
        c = world_to_camera_view(sc, CAM, Vector(v))
        if c.z > 0: out[k] = [round(c.x * 1080, 1), round((1 - c.y) * 1920, 1)]
    return out

if MODE == "test":
    import time
    os.makedirs("/home/claude/net/test", exist_ok=True)
    for tt in A[1:]:
        t = float(tt); pose(t); sc.render.filepath = f"/home/claude/net/test/t_{t:05.2f}.png"
        t0 = time.time(); bpy.ops.render.render(write_still=True); print("T", t, round(time.time() - t0, 2))
elif MODE == "render":
    os.makedirs(OUT, exist_ok=True); os.makedirs("/home/claude/net/anch", exist_ok=True)
    for fi in range(int(A[1]), int(A[2]), int(A[3]) if len(A) > 3 else 1):
        path = f"{OUT}/f_{fi:05d}.png"
        if os.path.exists(path): continue
        pose(fi / FPS); json.dump(anchors_px(), open(f"/home/claude/net/anch/a_{fi:05d}.json", "w"))
        sc.render.filepath = path; bpy.ops.render.render(write_still=True)
