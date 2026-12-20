random.seed(12)
TOTAL = 32.8
bpy.ops.mesh.primitive_plane_add(size=120, location=(0, 0, 0)); link(bpy.context.object, None, FLOOR)
RING = 5.6
def zone_at(deg, r=RING): a = math.radians(deg); return Vector((r * math.cos(a), r * math.sin(a), 0))
bpy.ops.object.light_add(type="SUN"); SUNL = bpy.context.object; SUNL.data.energy = 1.0; SUNL.data.angle = math.radians(10)
SUNL.data.color = (0.75, 0.82, 1.0); SUNL.rotation_euler = (math.radians(50), 0, math.radians(-35))
for deg, col, en in ((-60, (0.9, 0.86, 1.0), 520), (60, (0.8, 0.88, 1.0), 380), (180, (1, 0.82, 0.7), 380), (-120, (0.9, 0.92, 1.0), 300)):
    bpy.ops.object.light_add(type="AREA"); L = bpy.context.object; L.data.size = 9; L.data.energy = en; L.data.color = col
    p = zone_at(deg, 14); L.location = (p.x, p.y, 9); d = Vector((0, 0, 1.0)) - L.location; L.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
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
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, location=loc, rotation=rot, major_segments=64, minor_segments=8)
    o = bpy.context.object; o.name = name; bpy.ops.object.shade_smooth(); return link(o, parent, mat)
def zw(Zr, local): return Zr.matrix_world @ Vector(local)
def hide(o, h):
    o.hide_render = h
    for ch in o.children_recursive: ch.hide_render = h
def popscale(o, g, base=(1, 1, 1)):
    g = max(g, 0.0); o.scale = (base[0] * max(g, 0.001), base[1] * max(g, 0.001), base[2] * max(g, 0.001)); hide(o, g < 0.01)
def emis(mat, v): mat.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = v
def ecol(mat, c): mat.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (*c, 1)
SPM = None
def ico(name, r, loc, mat, parent=None):
    global SPM
    if SPM is None:
        bpy.ops.mesh.primitive_ico_sphere_add(radius=1, subdivisions=2); o = bpy.context.object; SPM = o.data; bpy.data.objects.remove(o)
    o = bpy.data.objects.new(name, SPM); bpy.context.collection.objects.link(o); o.location = loc; o.scale = (r, r, r)
    if not o.data.materials: o.data.materials.append(mat)
    o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = mat
    if parent: o.parent = parent
    return o
ANCH = {}

# ---------------- materials (fireworks palette: strontium red, barium green, sodium yellow, copper blue, white) ----------------
COLS = {"red": (1.0, 0.07, 0.05), "green": (0.15, 1.0, 0.25), "yellow": (1.0, 0.72, 0.08), "blue": (0.12, 0.3, 1.0), "white": (1.0, 0.95, 0.9)}
FW = {k: M("fw_" + k, (0, 0, 0), 0.5, 0.0, c, 14.0) for k, c in COLS.items()}
STARM = {k: M("st_" + k, tuple(0.35 * x + 0.05 for x in c), 0.7, 0.0, c, 0.0) for k, c in COLS.items()}   # pellets: emission animated
FLAME = {k: M("fl_" + k, (0, 0, 0), 0.5, 0.0, c, 10.0, alpha=0.75) for k, c in COLS.items()}
SALT = {k: M("sa_" + k, tuple(0.5 * x + 0.25 for x in c), 0.8) for k, c in COLS.items()}
PAPER = M("paper", (0.45, 0.28, 0.14), 0.85)
PAPERI = M("paperi", (0.30, 0.18, 0.09), 0.9)
POWD = M("powd", (0.04, 0.04, 0.045), 0.9)
FUSE = M("fuse", (0.55, 0.45, 0.3), 0.8)
BLDG = M("bldg", (0.09, 0.09, 0.11), 0.6)
BLDG2 = M("bldg2", (0.13, 0.12, 0.15), 0.6)
WINL = M("winl", (1.0, 0.8, 0.5), 0.4, 0.0, (1.0, 0.7, 0.35), 4.0)
ELEC = M("elec", (0.2, 0.8, 1.0), 0.3, 0.0, (0.3, 0.85, 1.0), 12.0)
ORB = M("orb", (0.8, 0.85, 1.0), 0.4, 0.0, (0.7, 0.8, 1.0), 1.4, alpha=0.5)
PHOT = M("phot", (1.0, 0.3, 0.2), 0.3, 0.0, (1.0, 0.2, 0.1), 20.0)
BENCH = M("bench", (0.16, 0.16, 0.18), 0.5, 0.6)

# ================= CENTRE: night city with fireworks above it =================
CEN = root("cen"); cyl("cenbase", 2.6, 0.14, (0, 0, 0.07), ZSLAB, CEN, verts=96); torus("cenrim", 2.6, 0.016, (0, 0, 0.14), REDG, CEN)
for k in range(30):
    a = random.uniform(0, 2 * math.pi); r = random.uniform(0.9, 2.3)
    if -2.1 < a - 3 * math.pi / 2 < 2.1 and r < 1.5: r += 0.9   # keep a plaza free at the front
    x, y = r * math.cos(a), r * math.sin(a); w = random.uniform(0.22, 0.4); h = random.uniform(0.3, 1.1) * (1.25 if y > 0 else 0.8)
    box("b", (w, w, h), (x, y, 0.14 + h / 2), (BLDG, BLDG2)[k % 2], CEN, 0.01)
    for j in range(int(h / 0.16)):
        if random.random() < 0.55: box("w", (w * 0.6, 0.01, 0.04), (x, y - w / 2 - 0.005, 0.24 + j * 0.16), WINL, CEN)
for k in range(9): person((-0.7 + k * 0.17, -1.55 + 0.05 * (k % 2), 0.14), CEN, WHITE, math.pi / 2 + random.uniform(-0.3, 0.3))
for k in range(3): cyl("mortar", 0.05, 0.22, (-0.4 + k * 0.4, 0.2, 0.25), DSTEEL, CEN, verts=16)
# bursts: (centre, colour, period divisor, phase); periodic in TOTAL -> seamless loop
BURST_DEF = [((-1.2, 0.6, 3.6), "red", 4, 0.40), ((1.1, 0.9, 4.0), "green", 4, 0.30), ((0.1, 1.3, 4.5), "blue", 3, 0.36),
             ((-0.2, 0.2, 3.2), "yellow", 5, 0.33), ((1.6, -0.1, 3.0), "white", 5, 0.75), ((-1.7, -0.2, 2.9), "green", 6, 0.6)]
NP = 56; DIRS = []
for i in range(NP):   # fibonacci sphere directions
    z = 1 - 2 * (i + 0.5) / NP; rr = math.sqrt(1 - z * z); ph = i * 2.39996; DIRS.append(Vector((rr * math.cos(ph), rr * math.sin(ph), z)))
BURSTS = []
for (c, col, dv, ph) in BURST_DEF:
    R = root("burst"); R.parent = CEN; R.location = c
    stars = [ico("s", 0.03, (0, 0, 0), FW[col], R) for _ in range(NP)]
    trails = [ico("tr", 0.012, (0, 0, 0), FW[col], R) for _ in range(NP)]
    trails2 = [ico("tr2", 0.008, (0, 0, 0), FW[col], R) for _ in range(NP)]
    shell = ico("sh", 0.03, (0, 0, 0), FW["white"], CEN)
    BURSTS.append((R, stars, (trails, trails2), shell, Vector(c), dv, ph, col))
def burst_u(dv, ph, t): return ((t / (TOTAL / dv)) + ph) % 1.0

ZD = {"shell": -48, "atom": 48, "lab": 140}
def Z(k): return root("z_" + k, zone_at(ZD[k]), math.radians(ZD[k] + 90))
# ================= Z1: aerial shell cut open: paper casing, coloured "stars" (pellets of metal salts), black-powder core, fuse =================
Z1 = Z("shell"); slab("z1s", Z1)
SH = root("shell"); SH.parent = Z1; SH.location = (0, 0.15, 1.05)
bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=24, radius=0.8)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y < -0.02], context="VERTS")
me = bpy.data.meshes.new("hemi"); bm.to_mesh(me); bm.free()
for p in me.polygons: p.use_smooth = True
o = bpy.data.objects.new("hemi", me); bpy.context.collection.objects.link(o); o.parent = SH; me.materials.append(PAPER)
sol = o.modifiers.new("s", "SOLIDIFY"); sol.thickness = 0.06
torus("cutrim", 0.77, 0.03, (0, -0.01, 0), PAPERI, SH, (math.pi / 2, 0, 0))
cyl("fusec", 0.05, 0.5, (0, 0.2, 0.95), FUSE, SH, verts=12)
for k in range(60):
    a = random.uniform(0, 2 * math.pi); r = random.uniform(0, 0.28); ico("pw", 0.035, (r * math.cos(a), random.uniform(0.0, 0.3), r * math.sin(a)), POWD, SH)
PELLETS = []
cols4 = ["red", "green", "yellow", "blue"]
for ring_r, n in ((0.62, 22), (0.46, 15)):
    for k in range(n):
        a = 2 * math.pi * k / n + ring_r; col = cols4[k % 4]
        p = ico("pel", 0.085, (ring_r * math.cos(a), random.uniform(0.0, 0.25), ring_r * math.sin(a)), STARM[col], SH); PELLETS.append(p)
SPARK = [ico("spk", 0.02, (0, 0, 0), FW["yellow"], SH) for _ in range(16)]
# ================= Z2: the atom: nucleus, orbits, electron jumps up and falls back, a photon flies out =================
Z2 = Z("atom"); slab("z2s", Z2)
AT = root("atom"); AT.parent = Z2; AT.location = (0, 0.1, 1.15)
for k in range(14):
    d = DIRS[(k * 5) % NP] * 0.11; ico("nuc", 0.075, tuple(d), (PROT, NEUT)[k % 2], AT)
ORBR = (0.42, 0.68, 0.94)
for r in ORBR: torus("orb", r, 0.006, (0, 0, 0), ORB, AT, (math.radians(72), 0, 0))
EL = ico("el", 0.055, (0, 0, 0), ELEC, AT)
ELT = [ico("elt", 0.03, (0, 0, 0), ELEC, AT) for _ in range(5)]
PH = root("ph"); PH.parent = AT
for k in range(18): ico("pw", 0.025 * (1 - abs(k - 9) / 11), (k * 0.045, 0, 0.05 * math.sin(k * 0.9)), PHOT, PH)
# ================= Z3: flame-test bench: four burners, four metal salts, four colours =================
Z3 = Z("lab"); slab("z3s", Z3, 4.6, 3.0)
box("bench", (3.6, 0.9, 0.08), (0, 0.1, 0.58), BENCH, Z3, 0.01)
for x in (-1.6, 1.6): box("bl", (0.08, 0.8, 0.46), (x, 0.1, 0.35), BENCH, Z3)
FLAMES = []
for k, col in enumerate(["red", "green", "yellow", "blue"]):
    x = -1.2 + k * 0.8
    cyl("bbase", 0.12, 0.04, (x, 0.1, 0.64), DSTEEL, Z3, verts=24); cyl("btube", 0.035, 0.36, (x, 0.1, 0.82), STEEL, Z3, verts=16)
    cyl("dish", 0.13, 0.03, (x + 0.0, -0.25, 0.64), WHITE, Z3, verts=24); ico("salt", 0.08, (x, -0.25, 0.66), SALT[col], Z3).scale = (0.09, 0.09, 0.035)
    F = root("flame"); F.parent = Z3; F.location = (x, 0.1, 1.0)
    outer = sph("fo", 1, (0, 0, 0.22), FLAME[col], F); outer.scale = (0.09, 0.09, 0.26)
    inner = sph("fi", 1, (0, 0, 0.12), FW["white"], F); inner.scale = (0.035, 0.035, 0.1)
    FLAMES.append((F, col))

def hero_path(t): return zw(CEN, (0, 1, 3.5)), 0.0
def zc(Zr, x, y, z): return tuple(zw(Zr, (x, y, z)))
SHOTS = [
 (0.0, (0.35, -3.7, 0.75), (-0.25, 0.6, 2.9), (0.25, -3.5, 0.8), (-0.25, 0.6, 3.0), 22, 23, 4.0),                       # bursts over the city
 (2.5, (0.6, -2.4, 2.2), (0.1, 1.3, 4.3), (0.4, -2.0, 2.4), (0.1, 1.3, 4.4), 30, 32, 4.0),                           # the blue burst
 (5.0, zc(Z1, 0.6, -2.6, 1.7), zc(Z1, 0, 0.1, 1.05), zc(Z1, 0.4, -2.3, 1.55), zc(Z1, 0, 0.1, 1.05), 34, 36, 2.4),      # shell cut open
 (7.05, zc(Z1, 0.45, -1.55, 1.45), zc(Z1, 0.3, 0.15, 1.15), zc(Z1, 0.3, -1.3, 1.35), zc(Z1, 0.3, 0.15, 1.15), 32, 35, 2.2),   # stars burn hot
 (9.0, zc(Z2, -0.6, -2.4, 1.6), zc(Z2, 0, 0.1, 1.15), zc(Z2, -0.4, -2.1, 1.5), zc(Z2, 0, 0.1, 1.15), 34, 36, 2.4),   # atom
 (10.8, zc(Z2, 0.9, -1.8, 1.9), zc(Z2, 0, 0.1, 1.15), zc(Z2, 1.05, -1.5, 1.6), zc(Z2, 0, 0.1, 1.15), 38, 40, 2.2),    # electron jumps (orbit)
 (12.6, zc(Z2, 1.5, -1.6, 1.3), zc(Z2, 0.6, 0.1, 1.2), zc(Z2, 1.7, -1.3, 1.25), zc(Z2, 0.9, 0.1, 1.2), 34, 36, 2.2),  # photon leaves
 (14.6, zc(Z3, 0.3, -3.3, 1.7), zc(Z3, 0, 0.1, 0.95), zc(Z3, 0.15, -3.0, 1.6), zc(Z3, 0, 0.1, 0.98), 30, 32, 2.6),    # four burners
 (17.2, zc(Z3, -1.1, -1.55, 1.35), zc(Z3, -0.8, 0.1, 1.1), zc(Z3, -0.6, -1.5, 1.33), zc(Z3, -0.4, 0.1, 1.1), 38, 40, 2.2),   # red, green
 (19.55, zc(Z3, 0.4, -1.55, 1.35), zc(Z3, 0.4, 0.1, 1.1), zc(Z3, 0.85, -1.5, 1.33), zc(Z3, 0.8, 0.1, 1.1), 38, 40, 2.2),     # yellow, blue
 (22.4, zc(Z3, 1.35, -0.95, 1.4), zc(Z3, 1.2, 0.1, 1.22), zc(Z3, 1.3, -0.8, 1.38), zc(Z3, 1.2, 0.1, 1.25), 44, 48, 1.8),    # blue flame macro
 (24.4, zc(Z3, 1.05, -0.9, 1.55), zc(Z3, 1.2, 0.1, 1.32), zc(Z3, 1.15, -0.7, 1.5), zc(Z3, 1.2, 0.1, 1.35), 40, 44, 1.8),    # overheats -> white
 (27.8, (-1.3, -3.4, 0.9), (0.0, 0.5, 2.4), (-1.0, -3.2, 1.0), (0.0, 0.5, 2.6), 24, 25, 4.0),                             # city watching, new year
 (30.3, (0.7, -3.9, 0.65), (-0.25, 0.6, 2.8), (0.35, -3.7, 0.75), (-0.25, 0.6, 2.9), 22, 22, 4.0),                            # rise into frame 0
]
def pose(t):
    ANCH.clear()
    for k, (R, stars, trails, shell, c, dv, ph, col) in enumerate(BURSTS):
        u = burst_u(dv, ph, t)
        ul = clamp(u / 0.14)   # launch
        up = Vector((c.x, c.y, 0.3)).lerp(c, eout(ul)); shell.location = up; popscale(shell, 0.03 if u < 0.14 else 0.0)
        ue = clamp((u - 0.14) / 0.7); on = 0.14 <= u < 0.86
        rad = (1.35 if col == "blue" else 1.05) * eout(ue * 1.4); fall = 0.35 * ue * ue; fade = 1 - ease((ue - 0.55) / 0.45)
        for i, (s, tr, tr2) in enumerate(zip(stars, trails[0], trails[1])):
            p = DIRS[i] * rad + Vector((0, 0, -fall)); s.location = p; tr.location = DIRS[i] * rad * 0.8 + Vector((0, 0, -fall * 0.85)); tr2.location = DIRS[i] * rad * 0.6 + Vector((0, 0, -fall * 0.7))
            popscale(s, 0.045 * fade * (1.6 if ue < 0.08 else 1.0) if on else 0.0); popscale(tr, 0.026 * fade if on else 0.0); popscale(tr2, 0.015 * fade if on else 0.0)
        if k == 2: ANCH["blue"] = tuple(zw(CEN, tuple(c + Vector((0, 0, -0.95)))))
    # Z1: pellets heat up on "terbakar" (and fade before the camera comes back on the loop)
    th = wt("terbakar") - 0.2; h = ease((t - th) / 0.9) * (1 - ease((t - 15.0) / 1.0))
    for col in cols4: emis(STARM[col], 2.6 * h)
    for k, s in enumerate(SPARK):
        u = ((t * 0.9) + k / 16) % 1.0; a = k * 2.4; s.location = (0.5 * math.cos(a) * (0.6 + u), -0.15 - u * 0.4, 0.5 * math.sin(a) * (0.6 + u)); popscale(s, 0.02 * h * (1 - u))
    # Z2: electron orbits; jumps to the outer ring on "melompat", falls back on "jatuh", photon on "cahaya"
    tj = wt("melompat") - 0.2; tf = wt("jatuh") - 0.1
    lvl = ORBR[0] + (ORBR[2] - ORBR[0]) * (ease((t - tj) / 0.45) - ease((t - tf) / 0.35))
    rot = Euler((math.radians(72), 0, 0)).to_matrix()
    for j, o in enumerate([EL] + ELT):
        a = 2 * math.pi * (t - j * 0.035) / 1.64
        o.location = rot @ Vector((lvl * math.cos(a), lvl * math.sin(a), 0))
        if j: popscale(o, 0.03 * (1 - j / 6))
    tp = tf + 0.25; up_ = clamp((t - tp) / 2.2)
    PH.location = (0.3 + 1.5 * up_, -0.15, 0.05); popscale(PH, 1.0 if 0 < up_ < 1 else 0.0)
    # Z3: flames pop on their word; blue overheats to white on "terlalu"
    words = {"red": wt("stronsium"), "green": wt("barium"), "yellow": wt("natrium"), "blue": wt("tembaga")}
    for F, col in FLAMES:
        g = back((t - words[col] + 0.1) / 0.35) if t < 26.9 else 1.0
        g *= 1 - ease((t - 27.6) / 0.5)   # off when the camera has left (loop reset)
        if col == "blue": g *= 1 + 0.55 * ease((t - wt("terlalu")) / 1.4)
        F.scale = (max(g, 0.001), max(g, 0.001), max(g, 0.001)) if col != "blue" else (max(g, 0.001) ** 0.7, max(g, 0.001) ** 0.7, max(g, 0.001))
        hide(F, g < 0.01); F.location.z = 1.0 + 0.01 * math.sin(t * 30 + words[col])
    hb = ease((t - wt("pudar") + 0.3) / 1.0); ecol(FLAME["blue"], tuple(COLS["blue"][i] * (1 - hb) + 1.0 * hb for i in range(3))); emis(FLAME["blue"], 10 + 14 * hb)
    ANCH["shell"] = tuple(zw(SH, (-0.55, -0.1, 0.65))); ANCH["pellet"] = tuple(zw(SH, (0.45, -0.05, 0.2))); ANCH["powder"] = tuple(zw(SH, (0, -0.05, 0.05)))
    ANCH["nuc"] = tuple(zw(AT, (0, 0, 0.12))); ANCH["el"] = tuple(zw(AT, tuple(EL.location + Vector((0, 0, 0.08))))); ANCH["ph"] = tuple(zw(AT, (0.3 + 1.5 * up_ + 0.4, -0.15, 0.12)))
    for k, (F, col) in enumerate(FLAMES): ANCH["f_" + col] = tuple(zw(Z3, (-1.2 + k * 0.8, 0.1, 1.55)))
    ANCH["city"] = tuple(zw(CEN, (0.0, -1.55, 0.45)))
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
    os.makedirs("/home/claude/warna/test", exist_ok=True)
    for tt in A[1:]:
        t = float(tt); pose(t); sc.render.filepath = f"/home/claude/warna/test/t_{t:05.2f}.png"
        t0 = time.time(); bpy.ops.render.render(write_still=True); print("T", t, round(time.time() - t0, 2))
elif MODE == "render":
    os.makedirs(OUT, exist_ok=True); os.makedirs("/home/claude/warna/anch", exist_ok=True)
    for fi in range(int(A[1]), int(A[2]), int(A[3]) if len(A) > 3 else 1):
        path = f"{OUT}/f_{fi:05d}.png"
        if os.path.exists(path): continue
        pose(fi / FPS); json.dump(anchors_px(), open(f"/home/claude/warna/anch/a_{fi:05d}.json", "w"))
        sc.render.filepath = path; bpy.ops.render.render(write_still=True)
