random.seed(10)
TOTAL = 32.8
bpy.ops.mesh.primitive_plane_add(size=120, location=(0, 0, 0)); link(bpy.context.object, None, FLOOR)
RING = 7.0
def zone_at(deg, r=RING): a = math.radians(deg); return Vector((r * math.cos(a), r * math.sin(a), 0))
bpy.ops.object.light_add(type="SUN"); SUNL = bpy.context.object; SUNL.data.energy = 2.0; SUNL.data.angle = math.radians(10)
SUNL.data.color = (1.0, 0.93, 0.84); SUNL.rotation_euler = (math.radians(50), 0, math.radians(-35))
for deg, col, en in ((-60, (1, 0.86, 0.74), 780), (60, (0.88, 0.92, 1.0), 560), (180, (1, 0.82, 0.7), 560), (-100, (0.9, 0.92, 1.0), 420)):
    bpy.ops.object.light_add(type="AREA"); L = bpy.context.object; L.data.size = 9; L.data.energy = en; L.data.color = col
    p = zone_at(deg, 15); L.location = (p.x, p.y, 9); d = Vector((0, 0, 1.0)) - L.location; L.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
def slab(name, parent, w=4.8, d=3.2, h=0.12, r=0.3):
    o = rrect_prism(name, w, d, h, r, ZSLAB, parent); o.rotation_euler = (math.pi / 2, 0, 0); o.location = (0, 0, h / 2)
    box(name + "rim", (w - 0.2, 0.04, 0.02), (0, -d / 2 + 0.02, h), REDG, parent)
def torus(name, R, r, loc, mat, parent=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, location=loc, rotation=rot, major_segments=64, minor_segments=12)
    o = bpy.context.object; o.name = name; bpy.ops.object.shade_smooth(); return link(o, parent, mat)
def zw(Zr, local): return Zr.matrix_world @ Vector(local)
def hide(o, h):
    o.hide_render = h
    for ch in o.children_recursive: ch.hide_render = h
def emis(mat, v): mat.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = v
ANCH = {}

# ---------------- materials (subsidence palette: clay blue-grey, aquifer sand, groundwater cyan, sea teal) ----------------
SOIL1 = M("soil1", (0.22, 0.13, 0.07), 0.9)
SOIL2 = M("soil2", (0.32, 0.22, 0.12), 0.9)
SOIL3 = M("soil3", (0.12, 0.09, 0.07), 0.92)
CLAY = M("clay", (0.30, 0.33, 0.36), 0.75)
AQS = M("aqs", (0.50, 0.40, 0.26), 0.9)
GW = M("gw", (0.15, 0.7, 1.0), 0.2, 0.0, (0.2, 0.75, 1.0), 7.0)
PORE = M("pore", (0.2, 0.6, 0.9), 0.2, 0.0, (0.25, 0.7, 1.0), 3.0)
SPONGE = M("sponge", (0.95, 0.72, 0.12), 0.85)
ROOF = M("roof", (0.55, 0.16, 0.1), 0.7)
BLUE = M("blue", (0.1, 0.3, 0.7), 0.5)
RULE = M("rule", (0.9, 0.05, 0.06), 0.4, 0.0, (1.0, 0.06, 0.08), 4.0)
GLINE = M("gline", (1, 1, 1), 0.4, 0.0, (1, 1, 1), 3.0, alpha=0.7)

# ================= CENTRE: Jakarta ground cut open toward -y; sea + sea wall at +x =================
CEN = root("cen"); cyl("cenbase", 2.7, 0.14, (0, 0, 0.07), ZSLAB, CEN, verts=96); torus("cenrim", 2.7, 0.016, (0, 0, 0.14), REDG, CEN)
X0, X1 = -2.2, 1.05; XW = X1 - X0; XC = (X0 + X1) / 2; Y0, Y1 = -0.55, 0.85; YD = Y1 - Y0; YC = (Y0 + Y1) / 2
Z_BED, Z_AQ, Z_CL = 0.14, 0.42, 0.86; CL_H = 0.62; TOP_H = 0.18; SQ = 0.55
SURF0 = Z_CL + CL_H + TOP_H   # 1.66
SL = 1.50                      # sea level (fixed)
box("bed", (XW, YD, Z_AQ - Z_BED), (XC, YC, (Z_BED + Z_AQ) / 2), SOIL3, CEN, 0.01)
box("aq", (XW, YD, Z_CL - Z_AQ), (XC, YC, (Z_AQ + Z_CL) / 2), AQS, CEN, 0.01)
for k in range(46): sph("grain", random.uniform(0.02, 0.04), (random.uniform(X0 + 0.05, X1 - 0.05), Y0 - 0.005, random.uniform(Z_AQ + 0.04, Z_CL - 0.04)), (SOIL2, GREYP)[k % 2], CEN).scale = (1.2, 0.5, 1)
CLAYO = box("clay", (XW, YD, CL_H), (XC, YC, Z_CL + CL_H / 2), CLAY, CEN, 0.01)
CLAYLN = [box(f"clayln{k}", (XW, 0.01, 0.006), (XC, Y0 - 0.002, Z_CL + 0.1 + k * 0.11), GRAPH, CEN) for k in range(5)]
TOPR = root("top"); TOPR.parent = CEN; TOPR.location = (0, 0, 0)
box("fill", (XW, YD, TOP_H), (XC, YC, Z_CL + CL_H + TOP_H / 2), SOIL2, TOPR, 0.01)
box("street", (XW, 0.34, 0.02), (XC, -0.32, SURF0 + 0.01), ASPH, TOPR, 0.005)
for k in range(6): box("lane", (0.24, 0.03, 0.004), (X0 + 0.25 + k * 0.55, -0.32, SURF0 + 0.022), WHITE, TOPR)
for k in range(9):
    hx = X0 + 0.3 + (k % 5) * 0.62 + random.uniform(-0.05, 0.05); hy = 0.12 if k < 5 else 0.55
    if k >= 5: hx += 0.3
    hw = random.uniform(0.28, 0.36); hh = random.choice((0.2, 0.26, 0.34))
    box("house", (hw, 0.3, hh), (hx, hy, SURF0 + hh / 2), (WHITE, GREYP, WHITE, CONC)[k % 4], TOPR, 0.01)
    box("roof", (hw + 0.06, 0.34, 0.05), (hx, hy, SURF0 + hh + 0.025), ROOF, TOPR, 0.01)
    for j in range(2): box("win", (0.06, 0.01, 0.06), (hx - 0.07 + j * 0.14, hy - 0.155, SURF0 + hh * 0.6), WINON, TOPR)
for k in range(7): person((X0 + 0.3 + k * 0.42, -0.36, SURF0 + 0.02), TOPR, WHITE, random.uniform(0, 6))
for k in range(4):
    tx = X0 + 0.5 + k * 0.8; cyl("trunk", 0.02, 0.18, (tx, -0.1, SURF0 + 0.09), WOOD, TOPR, verts=8); sph("crown", 0.09, (tx, -0.1, SURF0 + 0.22), LEAF, TOPR)
# pump house on the surface (sinks) + the well pipe anchored in the aquifer (static: the casing sticks out as the ground sinks)
PX, PY = -1.25, -0.42
box("pumph", (0.26, 0.22, 0.2), (PX - 0.22, PY + 0.1, SURF0 + 0.1), CONC, TOPR, 0.01); box("pumpr", (0.3, 0.26, 0.04), (PX - 0.22, PY + 0.1, SURF0 + 0.22), ROOF, TOPR, 0.01)
PH_ = SURF0 + 0.25 - 0.5
cyl("pipe", 0.045, PH_, (PX, PY, 0.5 + PH_ / 2), GLASS, CEN, verts=24)
cyl("pipecore", 0.016, PH_, (PX, PY, 0.5 + PH_ / 2), CYAND, CEN, verts=12)
cyl("screen", 0.052, 0.22, (PX, PY, 0.58), DSTEEL, CEN, verts=24)
box("tap", (0.18, 0.05, 0.05), (PX - 0.09, PY, SURF0 + 0.25), STEEL, CEN, 0.01)
cyl("bucket", 0.06, 0.09, (PX - 0.17, PY - 0.03, SURF0 + 0.065), BLUE, TOPR, verts=20)
PIPEB = [sph(f"pb{k}", 0.028, (0, 0, 0), GW, CEN) for k in range(10)]
AQB = [sph(f"ab{k}", 0.03, (0, 0, 0), GW, CEN) for k in range(18)]
AQB0 = [(random.uniform(X0 + 0.15, X1 - 0.15), Y0 - 0.01, random.uniform(Z_AQ + 0.06, Z_CL - 0.06)) for _ in AQB]
PORES = [sph(f"po{k}", 0.022, (0, 0, 0), PORE, CEN) for k in range(26)]
PORE0 = [(random.uniform(X0 + 0.1, X1 - 0.1), Y0 - 0.008, random.uniform(0.08, 0.92)) for _ in PORES]
DRIPS = [sph(f"dr{k}", 0.022, (0, 0, 0), GW, CEN) for k in range(10)]
# ghost line = 1974 surface level, ruler at the front right
GHOST_L = box("ghost", (XW + 0.1, 0.012, 0.012), (XC, Y0 - 0.03, SURF0), GLINE, CEN)
RX = -0.55
cyl("post", 0.018, 1.0, (RX, Y0 - 0.06, SURF0 - 0.25), STEEL, CEN, verts=12)
for k in range(9): box("mk", (0.06, 0.008, 0.006), (RX + 0.03, Y0 - 0.07, SURF0 - 0.6 + k * 0.1), WHITE, CEN)
RBAR = box("rbar", (0.05, 0.02, 1.0), (RX, Y0 - 0.08, SURF0), RULE, CEN)
SEAL = M("seal", (0.2, 0.8, 1.0), 0.3, 0.0, (0.25, 0.85, 1.0), 6.0)
for k in range(16): box("sl", (0.13, 0.012, 0.012), (X0 + 0.08 + k * 0.215, Y0 - 0.045, SL), SEAL, CEN)
# sea wall + sea
box("wall", (0.1, YD + 0.1, SURF0 + 0.02 - 0.14), (X1 + 0.06, YC, (SURF0 + 0.02 + 0.14) / 2), CONC, CEN, 0.01)
box("wallcap", (0.14, YD + 0.14, 0.03), (X1 + 0.06, YC, SURF0 + 0.03), WHITE, CEN, 0.005)
box("sea", (1.15, YD, SL - 0.14), (X1 + 0.11 + 0.575, YC, (SL + 0.14) / 2), SEA, CEN)
WAVES = [box(f"wv{k}", (0.24, YD * 0.9, 0.015), (X1 + 0.35 + k * 0.28, YC, SL), SEATOP, CEN, 0.006) for k in range(3)]
box("seabed", (1.15, YD, 0.06), (X1 + 0.11 + 0.575, YC, 0.17), SAND, CEN)
BOATS = []
for k in range(2):
    bt = root(f"boat{k}"); bt.parent = CEN; bt.location = (X1 + 0.5 + k * 0.45, YC - 0.2 + k * 0.4, SL + 0.03)
    box("hull", (0.22, 0.08, 0.05), (0, 0, 0), WHITE, bt, 0.01); box("cab", (0.07, 0.06, 0.06), (-0.03, 0, 0.05), REDP, bt, 0.005); BOATS.append(bt)

# ================= Z1: sponge press (sponge = clay; water squeezed out drips into a tray) =================
ZD = {"spon": -45}
def Z(k): return root("z_" + k, zone_at(ZD[k]), math.radians(ZD[k] + 90))
Z1 = Z("spon"); slab("z1s", Z1, 4.0, 3.0)
box("tray", (1.6, 1.1, 0.05), (0, 0, 0.145), STEEL, Z1, 0.01)
box("trayw", (1.4, 0.95, 0.02), (0, 0, 0.175), WATER, Z1)
SPG = root("spg"); SPG.parent = Z1; SPG.location = (0, 0, 0.17)
box("spgb", (1.0, 0.7, 0.5), (0, 0, 0.25), SPONGE, SPG, 0.03)
for k in range(40):
    sph("hole", random.uniform(0.015, 0.035), (random.uniform(-0.46, 0.46), -0.351, random.uniform(0.05, 0.47)), (SOIL1 if k % 3 else GRAPH), SPG).scale = (1, 0.3, 1)
PRESS = root("press"); PRESS.parent = Z1
box("plate", (1.2, 0.85, 0.06), (0, 0, 0), STEEL, PRESS, 0.01); cyl("rod", 0.05, 1.4, (0, 0, 0.72), DSTEEL, PRESS, verts=16)
box("frameL", (0.06, 0.06, 1.9), (-0.8, 0, 1.08), GRAPH, Z1, 0.01); box("frameR", (0.06, 0.06, 1.9), (0.8, 0, 1.08), GRAPH, Z1, 0.01); box("frameT", (1.66, 0.08, 0.08), (0, 0, 2.03), GRAPH, Z1, 0.01)
SDR = [sph(f"sd{k}", 0.026, (0, 0, 0), GW, Z1) for k in range(12)]

def hero_path(t): return zw(CEN, (0.62, 0.15, 1.36)), 0.0
def zc(Zr, x, y, z): return tuple(zw(Zr, (x, y, z)))
SHOTS = [
 (0.0, (0.85, -2.05, 1.92), (0.62, 0.15, 1.36), (0.8, -1.86, 1.86), (0.62, 0.15, 1.36), 30, 32, 2.0),
 (2.1, (-0.6, -5.6, 2.5), (-0.4, 0, 1.0), (-0.5, -5.0, 2.25), (-0.4, 0, 1.0), 30, 31, 2.4),
 (3.85, (2.75, -2.5, 2.35), (1.35, 0.1, 1.4), (2.5, -2.2, 2.2), (1.35, 0.1, 1.4), 32, 34, 2.2),
 (6.15, (-1.6, -1.7, 2.15), (-1.25, 0, 1.72), (-1.45, -1.5, 2.05), (-1.25, 0, 1.72), 36, 40, 1.8),
 (7.75, (-0.95, -1.65, 0.78), (-1.25, 0, 0.66), (-1.05, -1.45, 0.75), (-1.25, 0, 0.66), 36, 40, 1.8),
 (9.25, (-0.1, -1.6, 1.15), (-0.35, 0, 1.05), (-0.25, -1.4, 1.1), (-0.35, 0, 1.05), 36, 38, 1.8),
 (12.35, zc(Z1, 0.3, -2.3, 1.0), zc(Z1, 0, 0, 0.5), zc(Z1, 0.1, -1.95, 0.85), zc(Z1, 0, 0, 0.42), 32, 35, 2.0),
 (15.0, (-0.95, -2.3, 1.95), (-0.6, 0.2, 1.4), (-0.8, -2.0, 1.8), (-0.6, 0.2, 1.35), 32, 34, 2.0),
 (17.7, (-0.3, -1.35, 1.6), (-0.55, -0.5, 1.45), (-0.35, -1.2, 1.5), (-0.55, -0.5, 1.38), 38, 42, 1.8),
 (20.45, (2.3, -1.5, 1.6), (0.3, 0.15, 1.38), (2.12, -1.32, 1.58), (0.3, 0.15, 1.38), 30, 32, 2.0),
 (24.85, (0.35, -1.7, 1.0), (0.0, 0, 1.0), (0.2, -1.5, 1.0), (0.0, 0, 1.0), 36, 38, 1.8),
 (26.95, (0.5, -4.9, 3.1), (0.0, 0, 1.15), (0.3, -4.4, 2.8), (0.0, 0, 1.15), 30, 31, 2.4),
 (29.35, (-1.75, -1.45, 1.0), (-1.25, 0, 0.9), (-1.65, -1.35, 1.55), (-1.25, 0, 1.55), 34, 36, 1.8),
 (31.05, (1.2, -2.6, 2.05), (0.62, 0.15, 1.36), (0.85, -2.05, 1.92), (0.62, 0.15, 1.36), 28, 30, 2.0),
]
def sub_s(t):   # 0 = 1974 ground, 1 = sunk (NOTE Dec 20: no cuts any more, so a state reset must happen off-frame during a camera move or be animated on screen)
    if t < 2.1: return 1.0
    return 0.45 * ease((t - 9.6) / 5.0) + 0.55 * ease((t - 15.2) / 4.4)
def pose(t):
    ANCH.clear(); s = sub_s(t)
    ch = CL_H * (1 - SQ * s); drop = CL_H - ch
    CLAYO.scale = (1, 1, ch / CL_H); CLAYO.location.z = Z_CL + ch / 2
    for k, o in enumerate(CLAYLN): o.location.z = Z_CL + (0.1 + k * 0.11) * (ch / CL_H)
    TOPR.location.z = -drop
    surf = SURF0 - drop
    for k, (o, p0) in enumerate(zip(PORES, PORE0)):
        vis = (k / len(PORES)) >= s * 0.97; o.location = (p0[0], p0[1], Z_CL + p0[2] * ch); hide(o, not vis)
    for k, (o, p0) in enumerate(zip(AQB, AQB0)):
        u = ((t / (TOTAL / 11)) + k / len(AQB)) % 1.0; tx, tz = PX, 0.58
        o.location = (p0[0] + (tx - p0[0]) * u, p0[1], p0[2] + (tz - p0[2]) * u); sc_ = 1 - 0.6 * u; o.scale = (sc_, sc_, sc_)
    for k, o in enumerate(PIPEB):
        u = ((t / (TOTAL / 16)) + k / len(PIPEB)) % 1.0; o.location = (PX, PY - 0.0, 0.5 + PH_ * u)
    sq_on = 9.4 < t < 20.0
    for k, o in enumerate(DRIPS):
        u = ((t / (TOTAL / 20)) + k / len(DRIPS)) % 1.0; x = X0 + 0.3 + (k * 0.317 % 1.0) * (XW - 0.6)
        o.location = (x, Y0 - 0.012, Z_CL + 0.1 - 0.3 * u); hide(o, not sq_on)
    hide(GHOST_L, s < 0.02); hide(RBAR, drop < 0.005)
    RBAR.scale = (1, 1, max(drop, 0.001)); RBAR.location.z = surf + drop / 2
    for k, o in enumerate(WAVES): o.location.z = SL + 0.008 * math.sin(2 * math.pi * (t / (TOTAL / 8)) + k * 2)
    for k, b in enumerate(BOATS): b.location.z = SL + 0.03 + 0.01 * math.sin(2 * math.pi * (t / (TOTAL / 6)) + k); b.rotation_euler = (0.04 * math.sin(2 * math.pi * t / (TOTAL / 7) + k), 0, 0)
    tp = 12.6; ts = 13.6; tr = 15.5
    down = ease((t - tp) / 0.9) * (1 - ease((t - tr) / 0.8)); sq = ease((t - ts) / 1.2) * (1 - ease((t - tr) / 0.8))
    hS = 0.5 * (1 - 0.5 * sq); SPG.scale = (1 + 0.06 * sq, 1 + 0.06 * sq, 1 - 0.5 * sq)
    PRESS.location = (0, 0, 0.17 + hS + 0.03 + 0.9 * (1 - down))
    for k, o in enumerate(SDR):
        u = ((t / (TOTAL / 22)) + k / len(SDR)) % 1.0; side = -1 if k % 2 else 1
        o.location = (side * (0.5 + 0.05 * (k % 3)), -0.36 + 0.24 * (k % 4) / 3, 0.17 + 0.2 * (1 - u)); hide(o, sq < 0.15)
    ANCH["houses"] = tuple(zw(CEN, (0.55, 0.12, surf + 0.36))); ANCH["sea"] = tuple(zw(CEN, (1.7, -0.2, SL + 0.05))); ANCH["wall"] = tuple(zw(CEN, (X1 + 0.06, Y0, SURF0 + 0.06)))
    ANCH["pipe"] = tuple(zw(CEN, (PX, PY, SURF0 + 0.27))); ANCH["aq"] = tuple(zw(CEN, (PX + 0.55, Y0, 0.7))); ANCH["screen"] = tuple(zw(CEN, (PX, PY, 0.7)))
    ANCH["clay"] = tuple(zw(CEN, (-0.35, Y0, Z_CL + ch * 0.7))); ANCH["ghost"] = tuple(zw(CEN, (-0.9, Y0 - 0.03, SURF0 + 0.01))); ANCH["ruler"] = tuple(zw(CEN, (RX, Y0 - 0.08, SURF0 + 0.02)))
    ANCH["street"] = tuple(zw(CEN, (-0.6, -0.32, surf + 0.06))); ANCH["sponge"] = tuple(zw(Z1, (0, -0.35, 0.17 + hS + 0.02))); ANCH["drops"] = tuple(zw(Z1, (0.55, -0.36, 0.25)))
    ANCH["seatop"] = tuple(zw(CEN, (X1 + 0.3, Y0, SL))); ANCH["sealine"] = tuple(zw(CEN, (-0.1, Y0 - 0.045, SL)))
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
    os.makedirs("/home/claude/turun/test", exist_ok=True)
    for tt in A[1:]:
        t = float(tt); pose(t); sc.render.filepath = f"/home/claude/turun/test/t_{t:05.2f}.png"
        t0 = time.time(); bpy.ops.render.render(write_still=True); print("T", t, round(time.time() - t0, 2))
elif MODE == "render":
    os.makedirs(OUT, exist_ok=True); os.makedirs("/home/claude/turun/anch", exist_ok=True)
    for fi in range(int(A[1]), int(A[2]), int(A[3]) if len(A) > 3 else 1):
        path = f"{OUT}/f_{fi:05d}.png"
        if os.path.exists(path): continue
        pose(fi / FPS); json.dump(anchors_px(), open(f"/home/claude/turun/anch/a_{fi:05d}.json", "w"))
        sc.render.filepath = path; bpy.ops.render.render(write_still=True)
