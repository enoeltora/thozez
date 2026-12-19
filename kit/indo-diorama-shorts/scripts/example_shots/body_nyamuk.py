random.seed(7)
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
def polar(a, r, z): a = math.radians(a); return Vector((r * math.cos(a), r * math.sin(a), z))
def zw(Zr, local): return Zr.matrix_world @ Vector(local)
def hide(o, h):
    o.hide_render = h
    for ch in o.children_recursive: ch.hide_render = h
def popscale(o, g, base=(1, 1, 1)):
    g = max(g, 0.0); o.scale = (base[0] * max(g, 0.001), base[1] * max(g, 0.001), base[2] * max(g, 0.001)); hide(o, g < 0.01)
def emis(mat, v): mat.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = v
ANCH = {}

# ---------------- materials (mosquito palette: skin, nylon, scent amber, acid red-white) ----------------
SKIN = M("skin", (0.62, 0.38, 0.27), 0.55)
SKIND = M("skind", (0.55, 0.22, 0.2), 0.6)
NYLON = M("nylon", (0.05, 0.045, 0.045), 0.55, 0.15, alpha=0.62)
SCENT = M("scent", (1.0, 0.6, 0.2), 0.4, 0.0, (1.0, 0.55, 0.15), 6.0, alpha=0.8)
MBLK = M("mblk", (0.015, 0.015, 0.018), 0.35, 0.1)
MWHT = M("mwht", (0.85, 0.85, 0.85), 0.4)
WING = M("wing", (0.8, 0.85, 0.9), 0.05, 0.0, (0.6, 0.7, 0.8), 0.2, alpha=0.25)
OXY = M("oxy", (0.85, 0.05, 0.07), 0.3, 0.0, (1.0, 0.06, 0.08), 2.5)
CARB = M("carb", (0.12, 0.12, 0.13), 0.35, 0.4)
HYD = M("hyd", (0.9, 0.9, 0.9), 0.35)
BAR_A = M("bara", (0.9, 0.05, 0.06), 0.4, 0.0, (1.0, 0.06, 0.08), 4.0)
BAR_B = M("barb", (0.7, 0.7, 0.72), 0.4, 0.0, (0.9, 0.9, 0.95), 1.0)
SOAP = M("soap", (0.55, 0.8, 0.85), 0.25)
BUBM = M("bubm", (0.9, 0.95, 1.0), 0.02, 0.0, (0.6, 0.8, 1.0), 0.4, alpha=0.25)
PICK = M("pick", (0.9, 0.05, 0.06), 0.4, 0.0, (1.0, 0.06, 0.08), 6.0)
STAND = M("stand", (0.12, 0.12, 0.13), 0.4, 0.9)

# ---------------- mosquito model (Aedes-style: black body, white bands, striped legs) ----------------
def mosquito(name, parent=None, s=1.0, mutant=False):
    R = root(name); R.parent = parent; B = root(name + "b"); B.parent = R; B.scale = (s, s, s)
    th = sph("th", 0.09, (0, 0, 0), MBLK, B); th.scale = (1.1, 0.9, 0.9)
    for k in range(3): box("ts", (0.012, 0.05, 0.004), (-0.02 + 0.02 * k, 0, 0.083), MWHT, B)
    hd = sph("hd", 0.05, (0.13, 0, 0.0), MBLK, B)
    sph("eye", 0.032, (0.15, 0.025, 0.01), M("meye", (0.08, 0.02, 0.02), 0.2), B); sph("eye2", 0.032, (0.15, -0.025, 0.01), M("meye2", (0.08, 0.02, 0.02), 0.2), B)
    tube_path("prob", [(0.17, 0, -0.01), (0.33, 0, -0.08)], 0.006, MBLK, B, 3)
    ANT = []
    for sy in (-1, 1):
        ANT.append(tube_path("ant", [(0.16, sy * 0.02, 0.02), (0.24, sy * 0.06, 0.07), (0.3, sy * 0.08, 0.06)], 0.005, PICK if mutant else MBLK, B, 3))
    for k in range(6):   # abdomen segments, white bands
        x = -0.1 - k * 0.05; r_ = 0.06 - k * 0.006
        a = sph("ab", r_, (x, 0, -0.02 - k * 0.012), MBLK, B); a.scale = (0.9, 1, 0.9)
        torus("band", r_ * 0.92, 0.008, (x + 0.02, 0, -0.02 - k * 0.012), MWHT, B, (0, math.pi / 2, 0))
    for side in (-1, 1):   # legs: three per side, long, banded
        for k, ang in enumerate((-35, 5, 45)):
            a = math.radians(ang); bx = 0.03 - 0.03 * k
            p1 = (bx, side * 0.06, -0.04); p2 = (bx + 0.12 * math.cos(a), side * 0.2, 0.06); p3 = (bx + 0.22 * math.cos(a), side * 0.32, -0.2)
            tube_path("leg", [p1, p2, p3], 0.006, MBLK, B, 2)
            for u in (0.55, 0.75, 0.9):
                q = Vector(p2).lerp(Vector(p3), u); sph("lb", 0.009, tuple(q), MWHT, B)
    WG = []
    for side in (-1, 1):
        P = piv("wp", B, (0.0, side * 0.04, 0.07)); w = sph("wing", 0.1, (-0.1, side * 0.09, 0), WING, P); w.scale = (1.6, 0.6, 0.06); WG.append((P, side))
    return R, B, WG, ANT
def flap(WG, t, sp=1.0):
    for P, side in WG: P.rotation_euler = (side * (0.35 + 0.45 * math.sin(t * 47 * sp)), 0, 0)

# ================= CENTRE: hero forearm on a stand; mosquitoes circle it =================
CEN = root("cen"); cyl("cenbase", 2.4, 0.14, (0, 0, 0.07), ZSLAB, CEN, verts=96); torus("cenrim", 2.4, 0.016, (0, 0, 0.14), REDG, CEN)
ARM = root("arm"); ARM.parent = CEN; ARM.location = (0, 0, 1.0)
cyl("fore", 0.26, 2.2, (0, 0, 0), SKIN, ARM, (0, math.pi / 2, 0), 48)
s_ = sph("elb", 0.27, (-1.1, 0, 0), SKIN, ARM); s_.scale = (0.9, 1, 1)
HAND = sph("hand", 0.25, (1.2, 0, -0.02), SKIN, ARM); HAND.scale = (1.15, 1.25, 0.55)
for k in range(4): cyl("fing", 0.05, 0.32, (1.48, -0.18 + k * 0.12, -0.02), SKIN, ARM, (0, math.pi / 2, 0), 16)
for x in (-0.7, 0.7):
    cyl("post", 0.05, 0.86, (x, 0, 0.57), STAND, CEN, verts=20); box("cradle", (0.12, 0.5, 0.05), (x, 0, 0.73), STAND, CEN, 0.01)
STK = cyl("stocking", 0.275, 1.5, (-0.25, 0, 0), NYLON, ARM, (0, math.pi / 2, 0), 48)
SC = [sph(f"sc{k}", 0.028, (0, 0, 0), SCENT, CEN) for k in range(14)]
HERO, HEROB, HEROW, _ = mosquito("hero", CEN, 1.0)
SW = [mosquito(f"sw{k}", CEN, 0.55) for k in range(4)]
MUT, MUTB, MUTW, MUTA = mosquito("mut", CEN, 0.9, True)
XM = root("xm"); XM.parent = CEN
for s2 in (-1, 1): box("xb", (0.2, 0.03, 0.04), (0, 0, 0), REDG, XM, 0.005, (0, s2 * math.radians(45), 0))
SOAPR = root("soapr"); SOAPR.parent = CEN; SOAPR.location = (0.9, -1.25, 0.14)
box("soapb", (0.42, 0.26, 0.13), (0, 0, 0.07), SOAP, SOAPR, 0.04); box("dish", (0.55, 0.38, 0.03), (0, 0, 0.015), WHITE, SOAPR, 0.01)
BUBS = [sph(f"bb{k}", 0.05, (0, 0, 0), BUBM, SOAPR) for k in range(8)]
for k in range(3): person((-1.6 + k * 0.22, -1.2, 0.14), CEN, WHITE, math.pi / 2)

ZD = {"ppl": -40, "olf": 40, "skin": 140}
def Z(k): return root("z_" + k, zone_at(ZD[k]), math.radians(ZD[k] + 90))

# ================= Z1: 64 people on a grid (3-year study), subject 33 rises on a red pedestal =================
Z1 = Z("ppl"); slab("z1s", Z1)
GRID = []
for r_ in range(8):
    for c_ in range(8):
        p = person((-1.05 + c_ * 0.3, -0.85 + r_ * 0.26, 0.12), Z1, WHITE, math.pi / 2); GRID.append(p)
STAR = GRID[8 * 3 + 4]
PED = cyl("ped", 0.09, 1.0, (STAR.location.x, STAR.location.y, 0.12), PICK, Z1, verts=24)
CAL = root("cal"); CAL.parent = Z1; CAL.location = (1.75, 0.3, 0.12)
for k in range(3):
    box("calp", (0.38, 0.04, 0.46), (0, 0.06 * k, 0.4 + 0.02 * k), (WHITE, GREYP, GRAPH)[k], CAL, 0.01)
    box("calt", (0.38, 0.045, 0.08), (0, 0.06 * k - 0.002, 0.6 + 0.02 * k), REDP, CAL, 0.005)
box("calst", (0.05, 0.05, 0.4), (0, 0.15, 0.2), GRAPH, CAL)

# ================= Z2: two-choice olfactometer (glass), two stocking boxes, bar meters =================
Z2 = Z("olf"); slab("z2s", Z2, 5.0, 3.2)
OL = root("olf"); OL.parent = Z2; OL.location = (0, 0, 0.12)
box("start", (0.6, 0.6, 0.6), (0, -0.55, 0.42), GLASS, OL, 0.01)
for sx in (-1, 1):
    cyl("tube", 0.16, 1.1, (sx * 0.85, -0.55, 0.42), GLASS, OL, (0, math.pi / 2, 0), 32)
    box("cbox", (0.55, 0.55, 0.55), (sx * 1.65, -0.55, 0.42), GLASS, OL, 0.01)
    for e in (-1, 1):
        for f in (-1, 1): box("edge", (0.02, 0.02, 0.55), (sx * 1.65 + e * 0.275, -0.55 + f * 0.275, 0.42), STEEL, OL)
    cyl("piece", 0.12, 0.35, (sx * 1.65, -0.55, 0.36), NYLON, OL, (math.pi / 2, 0, 0), 24)
box("legs", (4.0, 0.1, 0.12), (0, -0.55, 0.08), STEEL, OL)
BARS = []
for sx, mat in ((-1, BAR_A), (1, BAR_B)):
    box("bbase", (0.4, 0.3, 0.04), (sx * 1.65, 0.45, 0.02), GRAPH, OL, 0.01)
    b = box("bar", (0.3, 0.2, 1.0), (sx * 1.65, 0.45, 0.04), mat, OL, 0.01); BARS.append(b)
    for k in range(5): box("tick", (0.06, 0.01, 0.01), (sx * 1.65 - 0.25, 0.34, 0.3 + k * 0.4), GREYP, OL)
OM = [mosquito(f"om{k}", OL, 0.35) for k in range(6)]
for k in range(2): person((-0.4 + k * 0.22, -1.25, 0.12), Z2, WHITE, math.pi / 2)

# ================= Z3: skin cutaway (X-ray block) with carboxylic-acid molecules rising =================
Z3 = Z("skin"); slab("z3s", Z3)
SK = root("skinblk"); SK.parent = Z3; SK.location = (0, 0.1, 0.12)
box("derm", (2.6, 1.6, 0.5), (0, 0, 0.25), SKIND, SK, 0.02)
box("epi", (2.6, 1.6, 0.14), (0, 0, 0.57), SKIN, SK, 0.02)
for k in range(5):   # sebaceous glands + hair shafts in the cut face
    x = -1.0 + k * 0.5; sph("gland", 0.09, (x, -0.79, 0.3), M(f"gl{k}", (0.95, 0.75, 0.3), 0.4, 0.0, (1.0, 0.6, 0.15), 1.5), SK)
    tube_path("hair", [(x + 0.08, -0.6, 0.2), (x + 0.12, -0.6, 0.64), (x + 0.2, -0.6, 0.95)], 0.012, MBLK, SK, 3)
def acid(name, parent):
    R = root(name); R.parent = parent
    xs = [-0.24, -0.12, 0.0, 0.12]
    for i, x in enumerate(xs):
        sph("c", 0.05, (x, 0, 0.03 * (i % 2)), CARB, R)
        if i: cyl("bd", 0.012, 0.12, (x - 0.06, 0, 0.015), HYD, R, (0, math.pi / 2, 0), 8)
        sph("h", 0.028, (x, 0.07, 0.03 * (i % 2) + 0.03), HYD, R)
    sph("o1", 0.05, (0.22, 0.0, 0.08), OXY, R); sph("o2", 0.05, (0.22, 0.0, -0.06), OXY, R); sph("ho", 0.028, (0.29, 0.0, -0.09), HYD, R)
    return R
ACIDS = [acid(f"ac{k}", Z3) for k in range(9)]

# ---------------- camera: SHOTS with hard cuts (reference playbook #4: a new hero shot every 2-4 s) ----------------
# each shot: (t_start, cam_from, tgt_from, cam_to, tgt_to, lens_from, lens_to, fstop); camera eases inside a shot and CUTS between shots.
bpy.ops.object.camera_add(); CAM = bpy.context.object; sc.camera = CAM
CAM.data.lens = 32; CAM.data.clip_end = 300; CAM.data.dof.use_dof = True; CAM.data.dof.aperture_fstop = 2.4
def look(cl, tg):
    CAM.location = cl; d = Vector(tg) - Vector(cl); CAM.rotation_euler = d.to_track_quat("-Z", "Y").to_euler(); CAM.data.dof.focus_distance = d.length
def zc(Zr, x, y, z): return tuple(zw(Zr, (x, y, z)))
def shot_cam(t):
    i = max(j for j in range(len(SHOTS)) if SHOTS[j][0] <= t) if t >= SHOTS[0][0] else 0
    t0 = SHOTS[i][0]; t1 = SHOTS[i + 1][0] if i + 1 < len(SHOTS) else TOTAL
    s = SHOTS[i]; u = clamp((t - t0) / max(t1 - t0, 0.01)); e = u * u * (3 - 2 * u) * 0.6 + u * 0.4
    def V(x): return hero_path(t)[0] + Vector((0, 0, 0.02)) if x == "hero" else Vector(x)
    cl = V(s[1]).lerp(V(s[3]), e); tg = V(s[2]).lerp(V(s[4]), e)
    look(cl, tg); CAM.data.lens = s[5] + (s[6] - s[5]) * e; CAM.data.dof.aperture_fstop = s[7]

def hero_path(t):   # hero mosquito circles the forearm; period divides TOTAL -> seamless loop
    a = 2 * math.pi * t / (TOTAL / 3) ; return Vector((0.55 * math.cos(a) + 0.2, 0.62 * math.sin(a), 1.42 + 0.12 * math.sin(2 * a))), a

SHOTS = [
 (0.0, (1.9, -1.6, 1.9), "hero", (1.5, -1.3, 1.75), "hero", 50, 54, 1.6),
 (3.5, (0.4, -4.6, 2.6), (0.2, 0, 1.1), (0.3, -3.6, 2.1), (0.2, 0, 1.2), 30, 34, 2.4),
 (5.4, zc(Z1, 0.2, -3.2, 2.4), zc(Z1, 0.2, 0, 0.3), zc(Z1, 0.4, -2.5, 1.8), zc(Z1, 0.6, 0, 0.35), 32, 36, 2.2),
 (9.6, (-0.9, -1.9, 1.6), (-0.4, 0, 1.15), (-0.5, -1.6, 1.5), (-0.3, 0, 1.3), 40, 46, 1.8),
 (13.2, zc(Z2, 0, -3.6, 1.9), zc(Z2, 0, -0.4, 0.5), zc(Z2, -0.4, -3.0, 1.5), zc(Z2, -0.6, -0.4, 0.5), 30, 34, 2.2),
 (16.9, zc(Z2, -1.0, -2.6, 1.2), zc(Z2, -1.3, 0.2, 0.8), zc(Z2, -1.2, -2.2, 1.4), zc(Z2, -1.4, 0.3, 1.2), 36, 38, 2.0),
 (18.6, zc(Z1, 0.3, -1.9, 1.3), zc(Z1, 0.15, -0.07, 0.5), zc(Z1, 0.25, -1.6, 1.2), zc(Z1, 0.15, -0.07, 0.7), 44, 48, 1.8),
 (19.95, zc(Z3, 0.6, -3.0, 2.0), zc(Z3, 0, 0, 0.9), zc(Z3, 0.2, -2.4, 1.7), zc(Z3, 0, 0, 1.1), 32, 36, 2.2),
 (21.5, zc(Z3, -0.3, -1.6, 1.5), zc(Z3, 0, -0.2, 1.3), zc(Z3, -0.2, -1.3, 1.6), zc(Z3, 0, -0.2, 1.4), 48, 52, 1.6),
 (23.6, (1.8, -2.6, 1.9), (0.8, -0.2, 1.4), (1.4, -2.1, 1.6), (0.75, -0.05, 1.35), 40, 48, 1.8),
 (27.7, (1.3, -2.6, 0.9), (0.9, -1.25, 0.4), (1.15, -2.3, 0.8), (0.9, -1.25, 0.45), 40, 42, 1.8),
 (31.0, (-0.6, -4.6, 2.8), (0.2, 0, 1.1), (0.2, -3.8, 2.2), (0.2, 0, 1.2), 30, 33, 2.4),
 (32.6, (2.3, -2.0, 2.1), "hero", (1.9, -1.6, 1.9), "hero", 46, 50, 1.6),
]
def pose(t):
    ANCH.clear()
    # hero mosquito
    p, a = hero_path(t); HERO.location = p; HERO.rotation_euler = (0, 0.15 * math.sin(a * 2), a + math.pi / 2); flap(HEROW, t)
    for k, (R, B, WG, _) in enumerate(SW):
        aa = 2 * math.pi * t / (TOTAL / 2) + k * math.pi / 2; r = 1.25 + 0.1 * math.sin(aa * 3)
        R.location = (r * math.cos(aa), r * math.sin(aa), 1.6 + 0.25 * math.sin(aa * 2 + k)); R.rotation_euler = (0, 0, aa + math.pi / 2); flap(WG, t + k)
    # stocking appears on "stoking" and goes at "rahasianya"; scent rises while it is on (and always faintly)
    tst = wt("stoking") - 0.2; toff = wt("rahasianya")
    g = ease((t - tst) / 0.5) * (1 - ease((t - toff) / 0.5)); STK.scale = (1, 1, max(g, 0.001)); hide(STK, g < 0.02)
    for k, s in enumerate(SC):
        u = ((t / (TOTAL / 12)) + k / 14) % 1.0; x = -1.0 + (k % 7) * 0.3
        s.location = (x, 0.12 * math.sin(k * 2.1 + u * 6), 1.25 + u * 1.3); sc_ = (0.5 + 0.8 * g) * (1 - u) ** 0.5; s.scale = (sc_, sc_, sc_)
    # mutant mosquito (red antennae) flies in on "dirusak" and lands near the wrist, leaves before the end
    tm = wt("dirusak") - 0.6; um = ease((t - tm) / 1.6); ul = ease((t - tm - 4.0) / 1.2)
    start = Vector((1.8, -1.6, 2.4)); land = Vector((0.7, -0.05, 1.33)); away = Vector((-1.8, -1.8, 2.6))
    pm = start.lerp(land, um).lerp(away, ul); MUT.location = pm; MUT.rotation_euler = (0, 0, math.radians(150) - ul * 1.2); flap(MUTW, t, 1.2 if 0.02 < um < 0.98 or ul > 0 else 0.15)
    hide(MUT, not (tm < t < tm + 5.4)); XM.location = pm + Vector((0.05, -0.05, 0.32)); popscale(XM, min(back((t - tm - 0.3) / 0.35), 1.1) * (1 - ease((t - tm - 3.8) / 0.3)))
    # soap: bubbles rise on "sabun"
    tsb = wt("sabun") - 0.3
    for k, b in enumerate(BUBS):
        u = ((t - tsb) * 0.5 + k / 8) % 1.0; on = t > tsb and t < tsb + 3.5
        b.location = (-0.15 + 0.05 * k, 0.05 * math.sin(k), 0.2 + u * 0.8); s2 = 0.6 + 0.6 * u; b.scale = (s2, s2, s2); hide(b, not on)
    # Z1: grid people bob; subject 33 rises on "menang"
    tw_ = wt("menang") - 0.6; up = back((t - tw_) / 0.6) * (1 - ease((t - tw_ - 5.5) / 0.5))
    for k, pp in enumerate(GRID):
        if pp is STAR: continue
        pp.location.z = 0.12 + 0.006 * abs(math.sin(t * 5 + k))
    STAR.location.z = 0.12 + 0.55 * up; PED.scale = (1, 1, max(0.55 * up, 0.001)); PED.location.z = 0.12 + 0.55 * up / 2; hide(PED, up < 0.02)
    STAR.material_slots[0].material = PICK if up > 0.05 else WHITE
    # Z2: mosquitoes leave the start chamber, most go left (bars count: 100 vs 1)
    for k, (R, B, WG, _) in enumerate(OM):
        u = ((t / (TOTAL / 6)) + k / 6) % 1.0; side = 1 if k == 5 else -1
        x = side * (0.1 + 1.6 * u); R.location = (x, -0.55 + 0.08 * math.sin(u * 9 + k), 0.42 + 0.1 * math.sin(u * 7 + k)); R.rotation_euler = (0, 0, 0 if side > 0 else math.pi); flap(WG, t + k)
    tb = wt("tiga") + 0.2; ub = ease((t - tb) / 1.2)
    BARS[0].scale = (1, 1, max(0.02 + 1.9 * ub, 0.02)); BARS[1].scale = (1, 1, 0.02 + 0.019 * ub)
    # Z3: acid molecules rise from the glands and spin; a burst on "karboksilat"
    tk = wt("karboksilat") - 0.3; boost = ease((t - tk) / 0.6)
    for k, R in enumerate(ACIDS):
        u = ((t / (TOTAL / 7)) + k / 9) % 1.0; x = -1.0 + (k % 5) * 0.5
        R.location = (x + 0.1 * math.sin(u * 5 + k), -0.2 + 0.25 * (k % 3), 0.75 + u * 1.5); R.rotation_euler = (u * 2, k, u * 4 + k)
        s3 = (0.7 + 0.6 * boost) * min(1, u * 6) * (1 - ease((u - 0.85) / 0.15)); R.scale = (s3, s3, s3); hide(R, s3 < 0.02)
    ANCH["hero"] = tuple(HERO.location + Vector((0, 0, 0.22))); ANCH["arm"] = tuple(zw(ARM, (-0.6, -0.27, 0.15))); ANCH["stk"] = tuple(zw(ARM, (-0.25, -0.28, 0.2)))
    ANCH["mut"] = tuple(pm + Vector((0, 0, 0.3))); ANCH["soap"] = tuple(zw(SOAPR, (0, 0, 0.25)))
    ANCH["star"] = tuple(zw(Z1, (STAR.location.x, STAR.location.y, STAR.location.z + 0.3))); ANCH["grid"] = tuple(zw(Z1, (0, 0.2, 0.45))); ANCH["cal"] = tuple(zw(CAL, (0, 0, 0.75)))
    ANCH["barA"] = tuple(zw(OL, (-1.65, 0.45, 0.1 + 1.9 * ub))); ANCH["barB"] = tuple(zw(OL, (1.65, 0.45, 0.2))); ANCH["olf"] = tuple(zw(OL, (0, -0.55, 0.85)))
    ANCH["acid"] = tuple(zw(SK, (0, -0.2, 1.55))); ANCH["gland"] = tuple(zw(SK, (0, -0.8, 0.45)))
    shot_cam(t)

def anchors_px():
    from bpy_extras.object_utils import world_to_camera_view
    bpy.context.view_layer.update(); out = {}
    for k, v in ANCH.items():
        c = world_to_camera_view(sc, CAM, Vector(v))
        if c.z > 0: out[k] = [round(c.x * 1080, 1), round((1 - c.y) * 1920, 1)]
    return out
if MODE == "test":
    import time
    os.makedirs("/home/claude/nyamuk/test", exist_ok=True)
    for tt in A[1:]:
        t = float(tt); pose(t); sc.render.filepath = f"/home/claude/nyamuk/test/t_{t:05.2f}.png"
        t0 = time.time(); bpy.ops.render.render(write_still=True); print("T", t, round(time.time() - t0, 2))
elif MODE == "render":
    os.makedirs(OUT, exist_ok=True); os.makedirs("/home/claude/nyamuk/anch", exist_ok=True)
    for fi in range(int(A[1]), int(A[2]), int(A[3]) if len(A) > 3 else 1):
        path = f"{OUT}/f_{fi:05d}.png"
        if os.path.exists(path): continue
        pose(fi / FPS); json.dump(anchors_px(), open(f"/home/claude/nyamuk/anch/a_{fi:05d}.json", "w"))
        sc.render.filepath = path; bpy.ops.render.render(write_still=True)
