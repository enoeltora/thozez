random.seed(11)
TOTAL = 24.2
bpy.ops.mesh.primitive_plane_add(size=120, location=(0, 0, 0)); link(bpy.context.object, None, FLOOR)
RING = 5.2
def zone_at(deg, r=RING): a = math.radians(deg); return Vector((r * math.cos(a), r * math.sin(a), 0))
bpy.ops.object.light_add(type="SUN"); SUNL = bpy.context.object; SUNL.data.energy = 2.2; SUNL.data.angle = math.radians(10)
SUNL.data.color = (1.0, 0.93, 0.84); SUNL.rotation_euler = (math.radians(48), 0, math.radians(-30))
for deg, col, en in ((-60, (1, 0.86, 0.74), 780), (60, (0.88, 0.92, 1.0), 560), (180, (1, 0.82, 0.7), 560), (-120, (0.9, 0.92, 1.0), 480)):
    bpy.ops.object.light_add(type="AREA"); L = bpy.context.object; L.data.size = 9; L.data.energy = en; L.data.color = col
    p = zone_at(deg, 14); L.location = (p.x, p.y, 9); d = Vector((0, 0, 1.0)) - L.location; L.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
# small warm key light inside the tub so the egg macro reads on frame 0
bpy.ops.object.light_add(type="POINT", location=(0.1, -0.1, 1.25)); KEY = bpy.context.object; KEY.data.energy = 28; KEY.data.color = (1.0, 0.9, 0.8); KEY.data.shadow_soft_size = 0.4
def slab(name, parent, w=4.0, d=3.0, h=0.12, r=0.3):
    o = rrect_prism(name, w, d, h, r, ZSLAB, parent); o.rotation_euler = (math.pi / 2, 0, 0); o.location = (0, 0, h / 2)
    box(name + "rim", (w - 0.2, 0.04, 0.02), (0, -d / 2 + 0.02, h), REDG, parent)
def piv(name, parent, loc):
    p = root(name); p.parent = parent; p.location = loc; return p
def tube_path(name, pts, rad, mat, parent=None, res=6):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = rad; cu.bevel_resolution = res; cu.use_fill_caps = True
    sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts): sp.points[i].co = (*p, 1)
    o = bpy.data.objects.new(name, cu); bpy.context.collection.objects.link(o); cu.materials.append(mat)
    if parent: o.parent = parent
    return o
def torus(name, R, r, loc, mat, parent=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, location=loc, rotation=rot, major_segments=48, minor_segments=10)
    o = bpy.context.object; o.name = name; bpy.ops.object.shade_smooth(); return link(o, parent, mat)
def zw(Zr, local): return Zr.matrix_world @ Vector(local)
def hide(o, h):
    o.hide_render = h
    for ch in o.children_recursive: ch.hide_render = h
def popscale(o, g, base=(1, 1, 1)):
    g = max(g, 0.0); o.scale = (base[0] * max(g, 0.001), base[1] * max(g, 0.001), base[2] * max(g, 0.001)); hide(o, g < 0.01)
def emis(mat, v): mat.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = v
ANCH = {}

# ---------------- materials (bathroom palette: white tile, teal water, black eggs, nectar gold, blood red) ----------------
SKIN = M("skin", (0.62, 0.38, 0.27), 0.55)
MBLK = M("mblk", (0.015, 0.015, 0.018), 0.35, 0.1)
MWHT = M("mwht", (0.85, 0.85, 0.85), 0.4)
WING = M("wing", (0.8, 0.85, 0.9), 0.05, 0.0, (0.6, 0.7, 0.8), 0.2, alpha=0.25)
PALE = M("pale", (0.16, 0.15, 0.14), 0.4)
TILE = M("tile", (0.62, 0.68, 0.70), 0.18)
GROUT = M("grout", (0.35, 0.37, 0.38), 0.8)
TUBW = M("tubw", (0.2, 0.55, 0.62), 0.05, 0.0, (0.05, 0.25, 0.3), 0.5, alpha=0.5)
TUBTOP = M("tubtop", (0.25, 0.62, 0.7), 0.3, 0.0, (0.1, 0.4, 0.5), 0.6, alpha=0.6)
EGG = M("egg", (0.01, 0.01, 0.012), 0.12, 0.2)
NECT = M("nect", (1.0, 0.7, 0.15), 0.3, 0.0, (1.0, 0.6, 0.1), 7.0)
PETAL = M("petal", (0.95, 0.35, 0.45), 0.5)
PETAL2 = M("petal2", (0.98, 0.85, 0.3), 0.5)
STEM = M("stem", (0.12, 0.35, 0.12), 0.7)
BLOOD = M("blood", (0.7, 0.02, 0.03), 0.3, 0.0, (1.0, 0.04, 0.05), 3.5)
PICK = M("pick", (0.9, 0.05, 0.06), 0.4, 0.0, (1.0, 0.06, 0.08), 6.0)
CALP = M("calp", (0.92, 0.92, 0.9), 0.6)
STAND = M("stand", (0.12, 0.12, 0.13), 0.4, 0.9)

# ---------------- mosquito model (Aedes-style) ----------------
def mosquito(name, parent=None, s=1.0, male=False, mat=None):
    MB = mat or MBLK
    R = root(name); R.parent = parent; B = root(name + "b"); B.parent = R; B.scale = (s, s, s)
    th = sph("th", 0.09, (0, 0, 0), MB, B); th.scale = (1.1, 0.9, 0.9)
    for k in range(3): box("ts", (0.012, 0.05, 0.004), (-0.02 + 0.02 * k, 0, 0.083), MWHT, B)
    sph("hd", 0.05, (0.13, 0, 0.0), MB, B)
    sph("eye", 0.032, (0.15, 0.025, 0.01), M("meye", (0.08, 0.02, 0.02), 0.2), B); sph("eye2", 0.032, (0.15, -0.025, 0.01), M("meye2", (0.08, 0.02, 0.02), 0.2), B)
    PR = tube_path("prob", [(0.17, 0, -0.01), (0.33, 0, -0.08)], 0.006, MB, B, 3)
    for sy in (-1, 1):
        tube_path("ant", [(0.16, sy * 0.02, 0.02), (0.24, sy * 0.06, 0.07), (0.3, sy * 0.08, 0.06)], 0.005, MB, B, 3)
        if male:   # bushy (plumose) antennae = male
            for j in range(7):
                u = 0.15 + j * 0.12; base = Vector((0.16, sy * 0.02, 0.02)).lerp(Vector((0.3, sy * 0.08, 0.06)), u)
                for a in (-1, 1): tube_path("hair", [tuple(base), tuple(base + Vector((0.0, sy * 0.03 + a * 0.02, 0.04 * a)))], 0.0025, MB, B, 1)
    BEL = None
    for k in range(6):
        x = -0.1 - k * 0.05; r_ = 0.06 - k * 0.006
        a = sph("ab", r_, (x, 0, -0.02 - k * 0.012), MB, B); a.scale = (0.9, 1, 0.9)
        torus("band", r_ * 0.92, 0.008, (x + 0.02, 0, -0.02 - k * 0.012), MWHT, B, (0, math.pi / 2, 0))
    BEL = sph("belly", 0.07, (-0.2, 0, -0.04), BLOOD, B); BEL.scale = (1.9, 1, 1); hide(BEL, True)
    for side in (-1, 1):
        for k, ang in enumerate((-35, 5, 45)):
            a = math.radians(ang); bx = 0.03 - 0.03 * k
            p1 = (bx, side * 0.06, -0.04); p2 = (bx + 0.12 * math.cos(a), side * 0.2, 0.06); p3 = (bx + 0.22 * math.cos(a), side * 0.32, -0.2)
            tube_path("leg", [p1, p2, p3], 0.006, MB, B, 2)
            for u in (0.55, 0.75, 0.9):
                q = Vector(p2).lerp(Vector(p3), u); sph("lb", 0.009, tuple(q), MWHT, B)
    WG = []
    for side in (-1, 1):
        P = piv("wp", B, (0.0, side * 0.04, 0.07)); w = sph("wing", 0.1, (-0.1, side * 0.09, 0), WING, P); w.scale = (1.6, 0.6, 0.06); WG.append((P, side))
    return R, B, WG, BEL
def flap(WG, t, sp=1.0, fold=False):
    for P, side in WG: P.rotation_euler = (side * (0.05 if fold else 0.35 + 0.45 * math.sin(t * 47 * sp)), 0, 0)

# ================= CENTRE: bathroom tub (bak mandi) cut open at the front (glass); eggs on the back wall above the waterline =================
CEN = root("cen"); cyl("cenbase", 2.3, 0.14, (0, 0, 0.07), ZSLAB, CEN, verts=96); torus("cenrim", 2.3, 0.016, (0, 0, 0.14), REDG, CEN)
X0, X1, Y0, Y1, ZF, ZT = -1.1, 1.1, -0.55, 0.75, 0.24, 1.42   # inner box of the tub
TW = 0.1
box("tfloor", (X1 - X0 + 2 * TW, Y1 - Y0 + 2 * TW, ZF - 0.14), ((X0 + X1) / 2, (Y0 + Y1) / 2, (ZF + 0.14) / 2), TILE, CEN, 0.01)
box("tback", (X1 - X0 + 2 * TW, TW, ZT - 0.14), ((X0 + X1) / 2, Y1 + TW / 2, (ZT + 0.14) / 2), TILE, CEN, 0.01)
for sx in (X0 - TW / 2, X1 + TW / 2): box("tside", (TW, Y1 - Y0 + 2 * TW, ZT - 0.14), (sx, (Y0 + Y1) / 2, (ZT + 0.14) / 2), TILE, CEN, 0.01)
box("tfront", (X1 - X0 + 2 * TW, 0.02, ZT - 0.14), ((X0 + X1) / 2, Y0 - 0.01, (ZT + 0.14) / 2), DGLASS, CEN)
for k in range(1, 6): box("gh", (X1 - X0, 0.006, 0.008), ((X0 + X1) / 2, Y1 - 0.002, ZF + k * 0.2), GROUT, CEN)   # grout lines on the inner back wall
for k in range(1, 8): box("gv", (0.008, 0.006, ZT - ZF), (X0 + k * 0.275, Y1 - 0.002, (ZF + ZT) / 2), GROUT, CEN)
box("rim", (X1 - X0 + 2 * TW + 0.06, 0.05, 0.04), ((X0 + X1) / 2, Y0 - 0.02, ZT + 0.02), TILE, CEN, 0.01)
box("rimb", (X1 - X0 + 2 * TW + 0.06, TW + 0.06, 0.04), ((X0 + X1) / 2, Y1 + TW / 2, ZT + 0.02), TILE, CEN, 0.01)
# tap + dipper (gayung)
cyl("tapp", 0.03, 0.3, (0.75, Y1 + 0.05, ZT + 0.32), STEEL, CEN, (math.pi / 2, 0, 0), 16); cyl("tapv", 0.03, 0.3, (0.75, Y1 + 0.17, ZT + 0.2), STEEL, CEN, verts=16)
GAY = root("gay"); GAY.parent = CEN; GAY.location = (-1.55, -0.35, 0.14)
cyl("gcup", 0.16, 0.18, (0, 0, 0.09), M("gayc", (0.1, 0.45, 0.85), 0.35), GAY, verts=32); box("ghand", (0.42, 0.05, 0.04), (0.3, 0, 0.16), M("gayh", (0.1, 0.45, 0.85), 0.35), GAY, 0.01)
WATER_O = box("water", (X1 - X0 - 0.01, Y1 - Y0 - 0.01, 1.0), ((X0 + X1) / 2, (Y0 + Y1) / 2, 0.5), TUBW, CEN)
WTOP = box("wtop", (X1 - X0 - 0.01, Y1 - Y0 - 0.01, 0.006), ((X0 + X1) / 2, (Y0 + Y1) / 2, 0.5), TUBTOP, CEN)
WL_LO, WL_HI = 0.52, 0.98
WLINE = box("wline", (X1 - X0, 0.012, 0.01), ((X0 + X1) / 2, Y1 - 0.01, WL_LO + 0.005), M("wl", (0.3, 0.8, 1.0), 0.3, 0.0, (0.3, 0.85, 1.0), 5.0), CEN)
# eggs: tiny black ovals glued to the wall just above the low waterline; appear one by one when the female lays
EGGS = []; EGG0 = []
for k in range(44):
    x = random.uniform(-0.55, 0.45); z = WL_LO + 0.05 + random.uniform(0.0, 0.13)
    e = sph(f"egg{k}", 0.016, (x, Y1 - 0.012, z), EGG, CEN); e.scale = (0.75, 0.55, 1.9); e.rotation_euler = (0, random.uniform(-0.5, 0.5), 0); EGGS.append(e); EGG0.append((x, z))
# larvae (jentik): head down, hanging from the surface
LARV = []
for k in range(9):
    R = root(f"lv{k}"); R.parent = CEN
    for j in range(5): s_ = sph("lvs", 0.025 - j * 0.003, (0, 0, -j * 0.045), MBLK, R)
    tube_path("siph", [(0, 0, 0), (0.0, 0, 0.05)], 0.006, MBLK, R, 2)
    LARV.append((R, random.uniform(-0.85, 0.85), random.uniform(-0.3, 0.55), random.uniform(0, 6)))
# calendar on the floor slab beside the tub: pages flip (8 months)
CALR = root("calr"); CALR.parent = CEN; CALR.location = (1.62, -0.55, 0.14); CALR.rotation_euler = (0, 0, math.radians(-20))
box("calb", (0.5, 0.06, 0.62), (0, 0.04, 0.33), STAND, CALR, 0.01)
CALPG = []
for k in range(3):
    P = piv(f"cpg{k}", CALR, (0, -0.01 - 0.008 * k, 0.6)); box("pg", (0.44, 0.006, 0.52), (0, 0, -0.27), CALP, P); box("pgh", (0.44, 0.008, 0.1), (0, -0.002, -0.06), PICK, P)
    for r_ in range(3):
        for c_ in range(4): box("d", (0.06, 0.004, 0.05), (-0.15 + c_ * 0.1, -0.005, -0.2 - r_ * 0.1), GRAPH, P)
    CALPG.append(P)
FEM, FEMB, FEMW, FEMBEL = mosquito("fem", CEN, 1.0)
NEWM, NEWB, NEWW, NEWBEL = mosquito("newm", CEN, 0.8, mat=PALE)

ZD = {"flow": -42, "arm": 42}
def Z(k): return root("z_" + k, zone_at(ZD[k]), math.radians(ZD[k] + 90))
# ================= Z1: flower with a MALE mosquito drinking nectar =================
Z1 = Z("flow"); slab("z1s", Z1)
FL = root("fl"); FL.parent = Z1; FL.location = (0, 0.1, 0.12)
tube_path("stemc", [(0, 0, 0), (0.05, 0, 0.5), (0, 0, 1.0)], 0.03, STEM, FL, 4)
for k in range(8):
    a = k * math.pi / 4; p = sph("pet", 0.22, (0.24 * math.cos(a), 0.24 * math.sin(a), 1.02), PETAL, FL); p.scale = (1.2, 0.55, 0.18); p.rotation_euler = (0, 0, a)
sph("ctr", 0.13, (0, 0, 1.06), PETAL2, FL).scale = (1, 1, 0.5)
NDROP = sph("nd", 0.035, (0.05, -0.04, 1.13), NECT, FL)
for k in range(3):
    lf = sph("leaf", 0.18, (0.12 * (1 if k % 2 else -1), 0, 0.3 + k * 0.18), STEM, FL); lf.scale = (1.4, 0.35, 0.12); lf.rotation_euler = (0, 0.5 * (1 if k % 2 else -1), 0)
MAL, MALB, MALW, _ = mosquito("mal", FL, 1.0, male=True)
# ================= Z2: forearm, the FEMALE bites; her belly fills with blood =================
Z2 = Z("arm"); slab("z2s", Z2)
ARM = root("arm"); ARM.parent = Z2; ARM.location = (0, 0.1, 0.75)
cyl("fore", 0.32, 2.6, (0, 0, 0), SKIN, ARM, (0, math.pi / 2, 0), 48)
HAND = sph("hand", 0.3, (1.4, 0, -0.02), SKIN, ARM); HAND.scale = (1.15, 1.25, 0.55)
for x in (-0.8, 0.8): cyl("post", 0.05, 0.5, (x, 0.1, 0.37), STAND, Z2, verts=20)
BITE, BITEB, BITEW, BITEBEL = mosquito("bite", ARM, 1.0)
BITE.location = (0.1, -0.05, 0.42); BITE.rotation_euler = (0, math.radians(28), math.radians(-90))
SPOT = sph("spot", 0.03, (0.1 + 0.0, -0.2, 0.3), BLOOD, ARM)

def hero_path(t): return FEM.location.copy() if not FEM.hide_render else zw(CEN, (0.2, 0.15, 1.65)), 0.0
def zc(Zr, x, y, z): return tuple(zw(Zr, (x, y, z)))
E_ = (0.0, Y1, WL_LO + 0.11)   # egg cluster centre
SHOTS = [
 (0.0, (0.12, Y1 - 0.62, WL_LO + 0.2), E_, (0.08, Y1 - 0.5, WL_LO + 0.17), E_, 46, 50, 1.4),                          # macro eggs on the dry wall
 (1.9, (0.3, -2.2, 1.95), (0.0, 0.25, 0.75), (0.25, -2.6, 2.1), (0.0, 0.25, 0.8), 32, 31, 2.4),                        # pull out: dry tub + calendar
 (3.3, (1.0, -1.3, 2.05), "hero", (0.75, -1.1, 1.95), "hero", 40, 44, 1.6),                      # female hovering over the tub
 (6.0, zc(Z1, 0.6, -1.9, 1.5), zc(Z1, 0, 0.1, 1.0), zc(Z1, 0.45, -1.6, 1.4), zc(Z1, 0, 0.1, 1.05), 36, 38, 2.0),      # flower + male
 (7.55, zc(Z1, 0.75, -0.95, 1.45), zc(Z1, 0.22, 0.0, 1.22), zc(Z1, 0.62, -0.8, 1.4), zc(Z1, 0.2, 0.0, 1.22), 44, 48, 1.4),   # male macro
 (9.0, zc(Z2, 0.9, -2.0, 1.75), zc(Z2, 0.1, 0.1, 1.05), zc(Z2, 0.7, -1.7, 1.6), zc(Z2, 0.1, 0.1, 1.1), 36, 38, 2.0),   # arm + female biting
 (10.55, zc(Z2, 0.55, -1.0, 1.4), zc(Z2, 0.0, 0.05, 1.15), zc(Z2, 0.45, -0.88, 1.35), zc(Z2, 0.0, 0.05, 1.15), 42, 46, 1.6),  # belly fills
 (12.05, (0.2, -0.6, 1.25), "hero", (0.3, -0.45, 1.15), "hero", 40, 44, 1.8),           # female on the wall, laying
 (13.8, (-0.15, Y1 - 0.75, WL_LO + 0.3), E_, (-0.1, Y1 - 0.6, WL_LO + 0.24), E_, 44, 48, 1.4),                        # eggs above the waterline
 (15.8, (-1.0, -2.0, 1.45), (0.0, 0.2, 0.75), (-0.8, -1.8, 1.35), (0.0, 0.2, 0.8), 34, 36, 2.0),                        # water rises, larvae
 (17.6, (0.85, -1.25, 1.45), (0.2, 0.2, 0.98), (0.75, -1.1, 1.4), (0.25, 0.2, 1.05), 34, 36, 3.2),                        # larvae + new adult
 (19.95, (0.6, -2.5, 2.2), (0.0, 0.25, 0.7), (0.4, -2.3, 2.0), (0.0, 0.25, 0.68), 30, 31, 2.4),                          # water drains: dry wall
 (22.2, (-0.15, Y1 - 1.0, WL_LO + 0.42), E_, (0.12, Y1 - 0.62, WL_LO + 0.2), E_, 40, 46, 1.4),                           # push into the eggs = frame 0
]
def wl(t):   # water level: low (eggs dry) -> rises on "Dari telur" -> drains on "Jadi"
    tu = wt("dari") - 0.1; td = wt("jadi", 1) + 0.1
    return WL_LO + (WL_HI - WL_LO) * (ease((t - tu) / 1.3) - ease((t - td) / 1.6))
def pose(t):
    ANCH.clear(); L_ = wl(t)
    WATER_O.scale = (1, 1, L_ - ZF); WATER_O.location.z = ZF + (L_ - ZF) / 2; WTOP.location.z = L_ + 0.003
    WLINE.location.z = WL_LO + 0.005
    # eggs: visible on frame 0 / loop; hidden while the camera is away (3.4-12.0), then laid one by one from "telurnya"
    tl = wt("telurnya") - 0.3
    for k, e in enumerate(EGGS):
        if t < 3.4 or t > 19.0: vis = True
        elif t < 12.0: vis = False
        else: vis = t > tl + k * 0.045
        hide(e, not vis)
    # larvae: appear after the water rises, wiggle under the surface, dive and vanish as it drains
    tu = wt("dari") + 1.0; td = wt("jadi", 1) + 0.2
    for k, (R, x, y, ph) in enumerate(LARV):
        g = ease((t - tu - k * 0.08) / 0.5) * (1 - ease((t - td - 0.5) / 0.8))
        R.location = (x + 0.02 * math.sin(t * 3 + ph), y, L_ - 0.03 - 0.25 * ease((t - td) / 0.8)); R.rotation_euler = (0.35 * math.sin(t * 9 + ph), 0.25 * math.sin(t * 7 + ph), ph)
        popscale(R, g * 2.2)
    # calendar: a page flips every TOTAL/8 s (periodic)
    for k, P in enumerate(CALPG):
        ph_ = ((t / (TOTAL / 8)) + k / 3) % 1.0; P.rotation_euler = (-math.pi * ease((ph_ - 0.7) / 0.3) * 0.95, 0, 0) if k == 0 else (0, 0, 0)
    # female in the tub: flies in at 3.0, hovers, gone off-frame; lands on the wall to lay at 12.0, flies off at ~15
    if 2.9 < t < 6.5:
        a = 2 * math.pi * (t - 2.9) / 2.6; u = ease((t - 2.9) / 0.6)
        p = Vector((0.2 + 0.25 * math.cos(a), 0.15 + 0.18 * math.sin(a), 1.65 + 0.06 * math.sin(2 * a)))
        p = Vector((1.6, -0.8, 2.2)).lerp(p, u); FEM.location = p; FEM.rotation_euler = (0, 0.1 * math.sin(a), a + math.pi / 2); flap(FEMW, t); hide(FEM, False)
        hide(FEMBEL, True)
    elif 11.6 < t < 16.0:
        land = Vector((0.68, Y1 - 0.1, WL_LO + 0.3)); away = Vector((-1.6, -0.6, 2.2))
        uo = ease((t - 14.9) / 0.9); FEM.location = land.lerp(away, uo) + Vector((0, 0, 0.01 * math.sin(t * 14) * (1 - uo)))
        FEM.rotation_euler = (math.radians(-80) * (1 - uo), 0, math.radians(180)); flap(FEMW, t, 1.0, fold=uo < 0.02); hide(FEM, False)
        hide(FEMBEL, False); FEMBEL.scale = (1.9, 1, 1)
    else: hide(FEM, True)
    # new adult rises from the water surface (pupa -> adult), then flies off
    ta = wt("nyamuk", 1) + 0.2
    if ta - 0.2 < t < ta + 2.8:
        u = ease((t - ta) / 1.0); uf = ease((t - ta - 1.4) / 1.2)
        p = Vector((0.25, 0.2, L_ + 0.02 + 0.06 * u)).lerp(Vector((1.5, -0.6, 2.2)), uf); NEWM.location = p; NEWM.rotation_euler = (0, -0.2, 0.6)
        flap(NEWW, t, 1.0, fold=u < 0.9); popscale(NEWM, ease((t - ta + 0.2) / 0.4)); hide(NEWBEL, True)
    else: hide(NEWM, True)
    # male at the flower (periodic hover + sip)
    a = 2 * math.pi * t / (TOTAL / 4); MAL.location = (0.32 + 0.02 * math.sin(a), -0.02, 1.26 + 0.015 * math.sin(a * 2)); MAL.rotation_euler = (0, math.radians(25), math.radians(180)); flap(MALW, t)
    emis(NECT, 3.0 + 1.0 * math.sin(t * 5))
    # female biting the arm: belly fills from "darahmu"
    tb = wt("darahmu") - 0.4; ub = ease((t - tb) / 1.6)
    hide(BITEBEL, ub < 0.02); BITEBEL.scale = (1.3 + 0.6 * ub, 0.6 + 0.6 * ub, 0.6 + 0.6 * ub); flap(BITEW, t, 1.0, fold=True)
    popscale(SPOT, ease((t - tb - 0.3) / 0.5) * 1.0)
    ANCH["eggs"] = tuple(zw(CEN, (0.0, Y1, WL_LO + 0.2))); ANCH["wline"] = tuple(zw(CEN, (-0.55, Y1, WL_LO)))
    ANCH["fem"] = tuple(FEM.location + Vector((0, 0, 0.18))); ANCH["male"] = tuple(zw(FL, (0.32, -0.02, 1.48)))
    ANCH["nectar"] = tuple(zw(FL, (0.05, -0.04, 1.15))); ANCH["blood"] = tuple(zw(ARM, (-0.1, -0.05, 0.62))); ANCH["arm"] = tuple(zw(ARM, (-0.7, -0.3, 0.1)))
    ANCH["larva"] = tuple(zw(CEN, (LARV[2][1], LARV[2][2], L_ - 0.05))); ANCH["adult"] = tuple(NEWM.location + Vector((0, 0, 0.15)))
    ANCH["cal"] = tuple(zw(CALR, (0, 0, 0.72))); ANCH["tub"] = tuple(zw(CEN, (-0.6, Y0, ZT)))
    shot_cam(t)
# ---------------- camera: SHOTS joined by CAMERA MOVES (person, Dec 20: no hard cuts, use motion camera control) ----------------
# Each shot = a slow drift from (cam_from, tgt_from) to (cam_to, tgt_to). In the last MOVE seconds of a shot the camera flies
# (smooth ease-in-out, slight arc up and a lens breathe) from that shot's end pose into the next shot's start pose.
# Never jump. The last shot flies back into shot 0's start pose, so the loop is seamless.
MOVE = 0.7          # seconds of camera move between shots (0.5-0.9 s; long gaps: up to 1.2 s)
ARC = 0.35          # metres the camera rises mid-move (0 for a straight push / pull)
bpy.ops.object.camera_add(); CAM = bpy.context.object; sc.camera = CAM
CAM.data.lens = 32; CAM.data.clip_end = 300; CAM.data.dof.use_dof = True; CAM.data.dof.aperture_fstop = 2.4
sc.eevee.use_motion_blur = True; sc.eevee.motion_blur_shutter = 0.5   # the fast moves read as camera motion, not as jumps
def look(cl, tg):
    CAM.location = cl; d = Vector(tg) - Vector(cl); CAM.rotation_euler = d.to_track_quat("-Z", "Y").to_euler(); CAM.data.dof.focus_distance = d.length
def _V(x, t): return hero_path(t)[0] + Vector((0, 0, 0.02)) if x == "hero" else Vector(x)
def _pose(s, e, t):   # pose inside one shot at eased progress e
    return _V(s[1], t).lerp(_V(s[3], t), e), _V(s[2], t).lerp(_V(s[4], t), e), s[5] + (s[6] - s[5]) * e
def shot_cam(t):
    n = len(SHOTS); i = max(j for j in range(n) if SHOTS[j][0] <= t) if t >= SHOTS[0][0] else 0
    t0 = SHOTS[i][0]; t1 = SHOTS[i + 1][0] if i + 1 < n else TOTAL
    s = SHOTS[i]; nxt = SHOTS[(i + 1) % n]; mv = min(MOVE, 0.45 * (t1 - t0))
    hold_end = t1 - mv
    if t < hold_end:   # drift inside the shot
        u = clamp((t - t0) / max(hold_end - t0, 0.01)); e = u * u * (3 - 2 * u) * 0.6 + u * 0.4
        cl, tg, lens = _pose(s, e, t)
    else:              # camera move into the next shot's start pose
        a_cl, a_tg, a_lens = _pose(s, 1.0, t); b_cl, b_tg, b_lens = _pose(nxt, 0.0, t)
        u = clamp((t - hold_end) / mv); e = u * u * u * (u * (u * 6 - 15) + 10)   # smootherstep
        arc = ARC * math.sin(math.pi * e) * min(1.0, (a_cl - b_cl).length / 1.5)
        cl = a_cl.lerp(b_cl, e) + Vector((0, 0, arc)); tg = a_tg.lerp(b_tg, e)
        lens = a_lens + (b_lens - a_lens) * e - 4.0 * math.sin(math.pi * e)   # slight widen mid-move
    look(cl, tg); CAM.data.lens = lens; CAM.data.dof.aperture_fstop = s[7]

def anchors_px():
    from bpy_extras.object_utils import world_to_camera_view
    bpy.context.view_layer.update(); out = {}
    for k, v in ANCH.items():
        c = world_to_camera_view(sc, CAM, Vector(v))
        if c.z > 0: out[k] = [round(c.x * 1080, 1), round((1 - c.y) * 1920, 1)]
    return out
if MODE == "test":
    import time
    os.makedirs("/home/claude/telur/test", exist_ok=True)
    for tt in A[1:]:
        t = float(tt); pose(t); sc.render.filepath = f"/home/claude/telur/test/t_{t:05.2f}.png"
        t0 = time.time(); bpy.ops.render.render(write_still=True); print("T", t, round(time.time() - t0, 2))
elif MODE == "render":
    os.makedirs(OUT, exist_ok=True); os.makedirs("/home/claude/telur/anch", exist_ok=True)
    for fi in range(int(A[1]), int(A[2]), int(A[3]) if len(A) > 3 else 1):
        path = f"{OUT}/f_{fi:05d}.png"
        if os.path.exists(path): continue
        pose(fi / FPS); json.dump(anchors_px(), open(f"/home/claude/telur/anch/a_{fi:05d}.json", "w"))
        sc.render.filepath = path; bpy.ops.render.render(write_still=True)
