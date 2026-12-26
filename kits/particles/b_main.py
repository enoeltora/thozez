import numpy as np
from mathutils.bvhtree import BVHTree
rng = np.random.default_rng(4); ND = 10000
CEN = root("centre"); HZ = 1.42
pedestal("ped", CEN, 1.0, 0.3)
# ---------------- head: open-licence canonical face mesh + skull + neck, fused by voxel remesh ----------------
def load_face(S=0.094):
    V, F_ = [], []
    for l in open("/home/claude/face/face.obj"):
        q = l.split()
        if not q: continue
        if q[0] == "v": x, y, z = map(float, q[1:4]); V.append((x * S, -(z - 2.0) * S, y * S))
        if q[0] == "f": F_.append(tuple(int(k.split("/")[0]) - 1 for k in q[1:4]))
    return V, F_
FV, FF = load_face(); fa = np.array(FV); print("FACE", fa.min(0), fa.max(0))
HEADM = M("headm", (0.05, 0.006, 0.009), 0.4, 0.25); HEADM.blend_method = "HASHED"; HEADM.shadow_method = "HASHED"
fo = mesh_obj("facem", FV, FF, HEADM); m_ = fo.modifiers.new("s", "SUBSURF"); m_.levels = 2; m_.render_levels = 2
m_ = fo.modifiers.new("so", "SOLIDIFY"); m_.thickness = 0.3; m_.offset = -1
def ell(n, r, loc, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=loc, segments=96, ring_count=64); o = link(bpy.context.object, None, HEADM); o.scale = r; o.rotation_euler = rot; return o
parts = [fo, ell("sk", (0.68, 0.83, 0.77), (0, 0.38, 0.38)), ell("jw", (0.555, 0.555, 0.54), (0, 0.225, -0.31)), cyl("nk", 0.36, 0.95, (0, 0.38, -0.9), HEADM, None, (0.12, 0, 0), 48)]
for sx in (-1, 1): parts.append(ell(f"er{sx}", (0.065, 0.15, 0.215), (sx * 0.71, 0.29, 0.045), (0.15, 0, sx * 0.35)))
bpy.context.view_layer.update(); bm = bmesh.new(); dg = bpy.context.evaluated_depsgraph_get()
for o in parts:
    e = o.evaluated_get(dg); me = e.to_mesh(); me.transform(o.matrix_world); bm.from_mesh(me)
me = bpy.data.meshes.new("head"); bm.to_mesh(me); bm.free()
for o in parts: bpy.data.objects.remove(o)
HEAD = bpy.data.objects.new("head", me); bpy.context.collection.objects.link(HEAD); HEAD.data.materials.append(HEADM); HEAD.data.polygons.foreach_set("material_index", [0] * len(me.polygons))
m_ = HEAD.modifiers.new("r", "REMESH"); m_.mode = "VOXEL"; m_.voxel_size = 0.018; m_.use_smooth_shade = True
m_ = HEAD.modifiers.new("sm", "SMOOTH"); m_.factor = 0.5; m_.iterations = 7
bpy.context.view_layer.update(); e = HEAD.evaluated_get(bpy.context.evaluated_depsgraph_get()); me2 = bpy.data.meshes.new_from_object(e)
bpy.data.objects.remove(HEAD); HEAD = bpy.data.objects.new("head", me2); bpy.context.collection.objects.link(HEAD)
for p in me2.polygons: p.use_smooth = True
me2.materials.clear(); me2.materials.append(HEADM)
# flat cut of the neck on the pedestal
bm = bmesh.new(); bm.from_mesh(me2); r_ = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0.305 - HZ), plane_no=(0, 0, -1), clear_outer=True); bm.to_mesh(me2); bm.free()
HR = root("hr"); HR.parent = CEN; HR.location = (0, 0, HZ); HR.rotation_euler = (0, 0, math.radians(-12)); HEAD.parent = HR
# ---------------- phone (generic) ----------------
PHONE0 = Vector((-0.76, -1.75, 1.05)); PH = root("ph"); PH.parent = CEN; PH.location = PHONE0
d_ = Vector((0, -0.2, 1.5)) - PHONE0; PH.rotation_euler = (math.atan2(d_.z, math.hypot(d_.x, d_.y)), 0, math.atan2(d_.y, d_.x) - math.pi / 2)
SCRM = M("scrm", (0.02, 0.004, 0.006), 0.08, 0.0, (0.8, 0.01, 0.02), 0.35); LENS = M("lensm", (0.01, 0.01, 0.02), 0.05, 0.4)
rrect_prism("phb", 0.5, 1.02, 0.065, 0.09, SILV, PH); rrect_prism("phs", 0.46, 0.98, 0.012, 0.075, SCRM, PH).location = (0, 0.036, 0); rrect_prism("phk", 0.45, 0.97, 0.012, 0.072, CASEK, PH).location = (0, -0.036, 0)
rrect_prism("phn", 0.17, 0.04, 0.008, 0.019, BLACKM, PH).location = (0, 0.045, 0.43)
PROJ = cyl("php", 0.011, 0.006, (0.05, 0.05, 0.43), REDG, PH, (math.pi / 2, 0, 0), 20); cyl("phc", 0.012, 0.006, (-0.05, 0.05, 0.43), LENS, PH, (math.pi / 2, 0, 0), 20)
for k, (x, z) in enumerate(((-0.13, 0.36), (-0.13, 0.22))): cyl(f"phl{k}", 0.055, 0.02, (x, -0.048, z), LENS, PH, (math.pi / 2, 0, 0), 32); ring(f"phr{k}", 0.055, 0.007, (x, -0.055, z), SILV, PH, (math.pi / 2, 0, 0))
bpy.context.view_layer.update(); PJ = PH.matrix_world @ Vector((0.05, 0.056, 0.43))
# ---------------- dot targets ----------------
def tris(o):
    bpy.context.view_layer.update(); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = e.to_mesh(); me.calc_loop_triangles(); w = np.array(o.matrix_world)
    v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3) @ w[:3, :3].T + w[:3, 3]
    t = np.empty(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", t); return v, t.reshape(-1, 3)
def sample(o, n, off=0.008):
    v, t = tris(o); a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]; nr = np.cross(b - a, c - a); ar = np.linalg.norm(nr, axis=1); k = rng.choice(len(t), n, p=ar / ar.sum())
    u, w = rng.random(n), rng.random(n); f = u + w > 1; u[f], w[f] = 1 - u[f], 1 - w[f]
    return a[k] + (b[k] - a[k]) * u[:, None] + (c[k] - a[k]) * w[:, None] + nr[k] / ar[k][:, None] * off
v, t = tris(HEAD); BV = BVHTree.FromPolygons([tuple(x) for x in v], [tuple(int(j) for j in x) for x in t])
ax = (Vector((0, 0, 1.5)) - PJ).normalized(); rt = ax.cross(Vector((0, 0, 1))).normalized(); up = rt.cross(ax); hits = []
st = 0.0078
for i in range(-110, 111):
    for j in range(-110, 111):
        x, y = (i + 0.5 * (j % 2)) * st, j * st * 0.87
        if x * x + y * y > 0.62: continue
        d = (ax + rt * (x + rng.normal(0, 0.0009)) + up * (y + rng.normal(0, 0.0009))).normalized(); h = BV.ray_cast(PJ, d)
        if h[0] is not None and h[0].z > 0.7: hits.append(h[0] + h[1] * 0.006 * (1 if h[1].dot(d) < 0 else -1))
hits = np.array([tuple(h) for h in hits]); print("HITS", len(hits))
FACE = hits[rng.permutation(len(hits))[:ND]] if len(hits) >= ND else np.vstack([hits, hits[rng.integers(0, len(hits), ND - len(hits))]])
rng.shuffle(FACE)
# digits: two panels (scan / saved)
half = ND // 2; DIG = np.load("/home/claude/face/dig.npy"); HALF = np.arange(ND) < half
# padlock
LK = root("lk"); LK.parent = CEN; LK.location = (0, 0, 1.38)
LBODY = M("lbody", (0.72, 0.01, 0.02), 0.15, 0.0, (1.0, 0.01, 0.02), 0.12)
lb = rrect_prism("lkb", 1.12, 0.94, 0.38, 0.16, LBODY, LK); cyl("lkh", 0.085, 0.03, (0, -0.2, 0.07), BLACKM, LK, (math.pi / 2, 0, 0)); box("lkh2", (0.07, 0.03, 0.22), (0, -0.2, -0.06), BLACKM, LK, 0.01)
SH = root("sh"); SH.parent = LK; sp_ = [(-0.33, 0, 0.14)] + [(-0.33 * math.cos(math.pi * k / 24), 0, 0.72 + 0.33 * math.sin(math.pi * k / 24)) for k in range(25)] + [(0.33, 0, 0.5)]
shk = tube_path("shk", [Vector(p) for p in sp_], 0.075, SILV, SH); shk.data.bevel_resolution = 8; shk.data.use_fill_caps = True
for sx in (-1, 1): cyl(f"lkc{sx}", 0.1, 0.03, (sx * 0.33, 0, 0.475), BLACKM, LK, verts=32)
nb = int(ND * 0.62); LOCKP = np.vstack([sample(lb, nb), sample(shk, ND - nb)]); ISSH = np.arange(ND) >= nb
bad = ISSH & (LOCKP[:, 2] < 1.38 + 0.5); LOCKP[bad] = LOCKP[rng.choice(np.nonzero(ISSH & ~bad)[0], bad.sum())]
# flat photo
FL = root("fl"); FL.parent = CEN; FL.location = (0, 0, 1.55)
rrect_prism("flf", 1.72, 2.06, 0.035, 0.05, OFFW, FL); rrect_prism("fli", 1.56, 1.9, 0.012, 0.03, CASEK, FL).location = (0, -0.022, 0)
v0 = np.array(HR.matrix_world.inverted()); FLAT = FACE @ v0[:3, :3].T + v0[:3, 3]; FLAT = np.stack([FLAT[:, 0] * 0.86, np.full(ND, -0.036), (FLAT[:, 2] - 0.05) * 0.86], 1)
FLAT[:, 2] = np.clip(FLAT[:, 2], -0.9, 0.9); FLAT[:, 0] = np.clip(FLAT[:, 0], -0.74, 0.74)
# one in a million: sphere of white dots, one red ball
k_ = np.arange(ND) + 0.5; ph_ = np.arccos(1 - 2 * k_ / ND); th_ = math.pi * (1 + 5 ** 0.5) * k_; SPH = np.stack([np.cos(th_) * np.sin(ph_), np.sin(th_) * np.sin(ph_), np.cos(ph_)], 1) * 0.86; rng.shuffle(SPH)
BALL = root("ball"); BALL.parent = CEN; BALL.location = (0, 0, 1.45); sph("ballc", 0.8, (0, 0, 0), HEADM.copy(), BALL).data.materials[0].blend_method = "OPAQUE"
ONE = sph("one", 0.085, (0.33, -0.80, 0.24), M("onem", (0.9, 0.01, 0.02), 0.2, 0.0, (1.0, 0.012, 0.03), 1.6), BALL)
# ---------------- the dots: one mesh of small octahedra, per-dot brightness and colour ----------------
OC = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float); OF = np.array([(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)])
DME = bpy.data.meshes.new("dots"); DME.from_pydata((rng.random((ND * 6, 3)) * 7 - 3.5).tolist(), [], (OF[None] + 6 * np.arange(ND)[:, None, None]).reshape(-1, 3).tolist()); DOTS = bpy.data.objects.new("dots", DME); bpy.context.collection.objects.link(DOTS)
CA = DME.color_attributes.new("dc", "FLOAT_COLOR", "POINT"); DM = bpy.data.materials.new("dm"); DM.use_nodes = True; n_ = DM.node_tree; n_.nodes.clear()
at = n_.nodes.new("ShaderNodeVertexColor"); at.layer_name = "dc"; em = n_.nodes.new("ShaderNodeEmission"); ou = n_.nodes.new("ShaderNodeOutputMaterial"); n_.links.new(at.outputs[0], em.inputs[0]); n_.links.new(em.outputs[0], ou.inputs[0]); DM.shadow_method = "NONE"; DME.materials.append(DM)
RND = rng.random(ND); RN3 = rng.normal(0, 1, (ND, 3)); RN3 /= np.linalg.norm(RN3, axis=1)[:, None]
def set_dots(P, col, r):
    r = np.broadcast_to(np.asarray(r, float), (ND,)); V = (P[:, None, :] + OC[None] * r[:, None, None]).astype(np.float32); DME.vertices.foreach_set("co", V.ravel())
    c = np.ones((ND, 6, 4), np.float32); c[..., :3] = col[:, None, :]; CA.data.foreach_set("color", c.ravel()); DME.update()
# ---------------- type ----------------
T30 = Type3D("t30", "30,000", CEN, (0, 1.0, 2.68), 0.9, TYPEW)
TDO = Type3D("tdo", "DOTS", CEN, (0, -1.22, 0.02), 0.62, TYPEK)
TIN = Type3D("tin", "INFRARED", CEN, (-1.45, -1.6, 0.02), 0.44, ORNG); TIN.r.rotation_euler = (0, 0, math.radians(-48))
T3D = Type3D("t3d", "3D MAP", CEN, (0, 1.0, 2.62), 0.8, TYPEW)
TMT = Type3D("tmt", "MATCH", CEN, (0, -1.22, 0.02), 0.62, TYPEK)
TFL = Type3D("tfl", "FLAT", CEN, (0, -1.22, 0.02), 0.72, ORNG)
T1I = Type3D("t1i", "1 IN", CEN, (0, 1.05, 2.78), 0.78, TYPEW)
T1M = Type3D("t1m", "1,000,000", CEN, (0, -1.22, 0.02), 0.5, TYPEW)
