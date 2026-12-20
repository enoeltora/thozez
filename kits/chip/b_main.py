
# ================= helpers =================
def spline_set(curve_obj, pts):
    sp = curve_obj.data.splines[0]
    for k, p in enumerate(pts): sp.points[k].co = (p[0], p[1], p[2], 1)
def bar_row(name, parent, n, x0, x1, y, z, mat, w=0.035, d=0.05):
    bars = []
    for k in range(n):
        x = x0 + (x1 - x0) * k / (n - 1)
        b = box(f"{name}{k}", (w, d, 1.0), (x, y, z), mat, parent, 0.006); bars.append(b)
    return bars
def set_bars(bars, hs, base):
    for b, h in zip(bars, hs):
        a = max(abs(h), 0.004); b.scale = (1, 1, a); b.location.z = base + (h / 2 if abs(h) > 0.004 else 0)
def cone_mesh(name, r0, r1, depth, mat, parent, seg=48):
    vs = [(0, 0, 0)]; fs = []
    for j in range(seg):
        a = 2 * math.pi * j / seg; vs.append((r0 * math.cos(a), r0 * math.sin(a), 0.0)); vs.append((r1 * math.cos(a), r1 * math.sin(a), depth))
    for j in range(seg):
        a, b = 1 + 2 * j, 1 + 2 * ((j + 1) % seg)
        fs.append((a, b, b + 1, a + 1)); fs.append((0, b, a))
    return mesh_obj(name, vs, fs, mat, parent)
def ring(name, R, r, loc, mat, parent, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=64, minor_segments=10, location=loc)
    o = link(bpy.context.object, parent, mat); o.rotation_euler = rot; return o
def arrow(name, parent, length, loc, mat, rot=(0, 0, 0)):
    r = root(name); r.parent = parent; r.location = loc; r.rotation_euler = rot
    cyl("ash", 0.018, length * 0.75, (length * 0.375 - length / 2, 0, 0), mat, r, (0, math.pi / 2, 0), 12)
    cone = cone_mesh("ahd", 0.05, 0.0, length * 0.25, mat, r, 16); cone.location = (length * 0.25, 0, 0); cone.rotation_euler = (0, math.pi / 2, 0)
    return r
def magnetron(name, parent, loc, s=1.0):
    r = root(name); r.parent = parent; r.location = loc; r.scale = (s, s, s)
    cyl("mcore", 0.1, 0.32, (0, 0, 0), ALU, r, verts=32)
    cyl("mglow", 0.105, 0.05, (0, 0, 0), REDG, r, verts=32)
    for z in (-0.13, 0.13): cyl("mmag", 0.16, 0.06, (0, 0, z), DSTEEL, r, verts=40)
    for k in range(5): box("mfin", (0.36, 0.36, 0.01), (0, 0, -0.08 + 0.04 * k), ALU, r)
    cyl("mant", 0.035, 0.12, (0, 0, 0.21), ALU, r, verts=16); sph("mdome", 0.04, (0, 0, 0.27), REDG, r)
    return r
def wguide(name, parent, loc, size):
    """cut-away waveguide: glass box with steel edge rails"""
    g = box(name, size, loc, DGLASS, parent); sx, sy, sz = [v / 2 for v in size]; x, y, z = loc
    for a in (-1, 1):
        for b in (-1, 1):
            if size[0] >= max(size[1], size[2]): box("wr", (size[0], 0.012, 0.012), (x, y + a * sy, z + b * sz), STEEL, parent)
            else: box("wr", (0.012, 0.012, size[2]), (x + a * sx, y + b * sy, z), STEEL, parent)
    return g

def phone(name, parent, loc, s=1.0, rot=(0, 0, 0)):
    r = root(name); r.parent = parent; r.location = loc; r.rotation_euler = rot; r.scale = (s, s, s)
    rrect_prism("pbody", 0.5, 1.0, 0.06, 0.08, GRAPH, r)
    scr = rrect_prism("pscr", 0.44, 0.92, 0.01, 0.06, SCREEN, r); scr.location = (0, -0.031, 0)
    bf = root("bicon"); bf.parent = r; bf.location = (0, -0.04, 0.05)
    for (sx, sz, x, z) in ((0.22, 0.012, 0, 0.055), (0.22, 0.012, 0, -0.055), (0.012, 0.12, -0.11, 0), (0.012, 0.12, 0.11, 0)):
        box("bfr", (sx, 0.01, sz), (x, 0, z), BLACKM, bf)
    box("btip", (0.02, 0.01, 0.05), (0.125, 0, 0), BLACKM, bf)
    bar = box("bbar", (0.2, 0.012, 0.09), (0, -0.002, 0), REDG, bf)
    return r, scr, bar, bf
def set_bar(bar, frac, full=0.2):
    f = max(frac, 0.005); bar.scale = (f, 1, 1); bar.location.x = -full / 2 + full * f / 2
def frost_bits(parent, n, cx, cy, rx, ry, z, seed):
    random.seed(seed); out = []
    for k in range(n):
        o = sph(f"fr{k}", random.uniform(0.012, 0.03), (cx + random.uniform(-rx, rx), cy + random.uniform(-ry, ry), z), FROST, parent); o.scale = (1, 1, 0.4); out.append(o)
    return out




# ================= palette for the chip video =================
SI = M("si", (0.08, 0.09, 0.11), 0.25, 0.6)
PCB = M("pcb", (0.02, 0.12, 0.07), 0.5)
GLOWON = M("glowon", (1.0, 0.15, 0.15), 0.3, 0.0, (1.0, 0.12, 0.12), 9.0)
GLOWOFF = M("glowoff", (0.06, 0.06, 0.07), 0.4)
ELEC = M("elec", (0.3, 0.8, 1.0), 0.2, 0.0, (0.3, 0.8, 1.0), 8.0)
UV = M("uv", (0.6, 0.3, 1.0), 0.2, 0.0, (0.55, 0.3, 1.0), 6.0, alpha=0.35)
SKIN = M("skin", (0.75, 0.55, 0.45), 0.5)
HAIR = M("hair", (0.12, 0.08, 0.05), 0.45)
def sw_grid(name, parent, nx, ny, pitch, z, s, seed):
    random.seed(seed); caps = []
    for i in range(nx):
        for j in range(ny):
            x = (i - (nx - 1) / 2) * pitch; y = (j - (ny - 1) / 2) * pitch
            box(f"{name}b", (s, s, s * 0.5), (x, y, z + s * 0.25), SI, parent, s * 0.08)
            c = box(f"{name}c{i}_{j}", (s * 0.55, s * 0.55, s * 0.12), (x, y, z + s * 0.56), GLOWON if random.random() < 0.5 else GLOWOFF, parent, s * 0.05)
            caps.append((c, random.random()))
    return caps

# ================= centre hero: a field of glowing switches; tiny people standing among them =================
CEN = root("centre")
cyl("ped", 1.6, 0.16, (0, 0, 0.08), GRAPH, CEN, verts=72)
ring("pedr", 1.6, 0.016, (0, 0, 0.16), REDG, CEN)
box("die0", (2.2, 2.2, 0.04), (0, 0, 0.18), SI, CEN, 0.01)
CAPS0 = sw_grid("s0", CEN, 18, 18, 0.115, 0.2, 0.07, 1)
PEOPLE0 = []
for k in range(14):
    p = person((-0.9 + 0.13 * k, -0.95 + 0.02 * (k % 3), 0.2), CEN, WHITE, math.radians(random.uniform(-40, 40))); p.scale = (0.55, 0.55, 0.55); PEOPLE0.append(p)

ZD = {"chip": -90, "gate": -18, "light": 54, "flip": 126}
def Z(k): return root("z_" + k, zone_at(ZD[k]), math.radians(ZD[k] + 90))

# ================= Z1: a phone board with the chip; a fingertip next to it for scale =================
Z1 = Z("chip"); slab("z1s", Z1)
B1 = root("b1"); B1.parent = Z1; B1.location = (0, 0.1, 0.12)
box("pcb1", (2.0, 1.2, 0.05), (0, 0, 0.025), PCB, B1, 0.01)
for k in range(10): box("cmp", (0.08 + 0.04 * (k % 3), 0.05, 0.03), (-0.85 + 0.18 * k, -0.45 + 0.9 * (k % 2), 0.065), DSTEEL, B1, 0.004)
CHIP1 = root("chip1"); CHIP1.parent = B1; CHIP1.location = (-0.15, 0.0, 0.05)
box("pkg", (0.5, 0.5, 0.05), (0, 0, 0.025), SILVER, CHIP1, 0.02)
box("diet", (0.36, 0.36, 0.01), (0, 0, 0.055), SI, CHIP1, 0.004)
CAPS1 = sw_grid("s1", CHIP1, 12, 12, 0.028, 0.06, 0.018, 2)
FINGER = root("finger"); FINGER.parent = B1; FINGER.location = (0.55, -0.05, 0.05)
f1 = cyl("fg", 0.17, 0.9, (0.45, 0, 0.17), SKIN, FINGER, (0, math.pi / 2, 0), 32); sph("ft", 0.17, (0.0, 0, 0.17), SKIN, FINGER)
box("nail", (0.2, 0.22, 0.02), (0.06, 0, 0.335), M("nailm", (0.85, 0.7, 0.68), 0.3), FINGER, 0.05)
for k in range(2): person((1.55 + k * 0.2, -1.1, 0.12), Z1, WHITE, math.pi / 2)

# ================= Z2: one transistor: a gate lifts, electrons flow = 1; gate down = 0 =================
Z2 = Z("gate"); slab("z2s", Z2)
T2 = root("t2"); T2.parent = Z2; T2.location = (0, 0.1, 0.12)
box("sub", (1.8, 0.8, 0.2), (0, 0, 0.1), SI, T2, 0.02)
box("src", (0.4, 0.6, 0.1), (-0.65, 0, 0.25), COPPER, T2, 0.02)
box("drn", (0.4, 0.6, 0.1), (0.65, 0, 0.25), COPPER, T2, 0.02)
box("chan", (0.9, 0.5, 0.04), (0, 0, 0.22), DSTEEL, T2, 0.01)
GATE = box("gate", (0.3, 0.62, 0.32), (0, 0, 0.4), REDP, T2, 0.03)
LAMP = sph("lamp", 0.07, (0.65, -0.35, 0.42), GLOWOFF, T2)
ELECS = [sph(f"e{k}", 0.035, (0, 0, 0), ELEC, T2) for k in range(12)]
for k in range(2): person((-1.6 + k * 0.2, -1.1, 0.12), Z2, WHITE, math.pi / 2)

# ================= Z3: a hair lying across the transistors (scale), then UV light carves the pattern =================
Z3 = Z("light"); slab("z3s", Z3)
W3 = root("w3"); W3.parent = Z3; W3.location = (0, 0.1, 0.12)
cyl("wafer", 0.95, 0.03, (0, 0, 0.015), SI, W3, verts=96)
CAPS3 = sw_grid("s3", W3, 22, 22, 0.05, 0.03, 0.03, 3)
HAIRO = cyl("hairo", 0.12, 2.4, (0.0, 0.0, 0.2), HAIR, W3, (0, math.pi / 2, math.radians(20)), 32)
MASK = root("mask"); MASK.parent = W3; MASK.location = (0, 0, 1.25)
box("mk", (1.2, 1.2, 0.02), (0, 0, 0), GLASS, MASK, 0.01)
for k in range(6): box("ml", (1.1, 0.05, 0.022), (0, -0.5 + 0.2 * k, 0), BLACKM, MASK)
BEAM = cone_mesh("beam", 0.25, 0.7, 1.2, UV, W3, 48); BEAM.location = (0, 0, 0.05); BEAM.rotation_euler = (0, 0, 0)
LIGHTSRC = sph("ls", 0.12, (0, 0, 1.9), UV, W3)
for k in range(2): person((1.55 + k * 0.2, -1.1, 0.12), Z3, WHITE, math.pi / 2)

# ================= Z4: the grid flips like crazy; then a phone whose screen shows "this sentence" =================
Z4 = Z("flip"); slab("z4s", Z4)
F4 = root("f4"); F4.parent = Z4; F4.location = (-0.4, 0.1, 0.12)
box("die4", (1.3, 1.3, 0.04), (0, 0, 0.02), SI, F4, 0.01)
CAPS4 = sw_grid("s4", F4, 16, 16, 0.075, 0.04, 0.045, 4)
PH4, PHSCR4, PHBAR4, BF4 = phone("p4", Z4, (0.8, 0.25, 0.75), 1.0)
box("p4st", (0.3, 0.3, 0.2), (0.8, 0.33, 0.22), GRAPH, Z4, 0.02)
for k in range(2): person((-1.6 + k * 0.2, -1.1, 0.12), Z4, WHITE, math.pi / 2)
