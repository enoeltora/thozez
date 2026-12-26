import numpy as np
rng = np.random.default_rng(47); ND = 10000
CEN = root("centre"); pedestal("ped", CEN, 1.0, 0.3)
def tris(o):
    bpy.context.view_layer.update(); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = e.to_mesh(); me.calc_loop_triangles(); w = np.array(o.matrix_world)
    v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3) @ w[:3, :3].T + w[:3, 3]
    t = np.empty(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", t); return v, t.reshape(-1, 3)
def sample(o, n, off=0.008):
    v, t = tris(o); a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]; nr = np.cross(b - a, c - a); ar = np.linalg.norm(nr, axis=1); k = rng.choice(len(t), n, p=ar / ar.sum())
    u, w = rng.random(n), rng.random(n); f = u + w > 1; u[f], w[f] = 1 - u[f], 1 - w[f]
    return a[k] + (b[k] - a[k]) * u[:, None] + (c[k] - a[k]) * w[:, None] + nr[k] / ar[k][:, None] * off
def brain_mesh():
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=7, radius=1.0)
    for v in bm.verts:
        p = v.co.normalized(); sd = 1 if p.x >= 0 else -1
        q = Vector((abs(p.x) * 1.0, p.y * 1.15, p.z)) * 2.5 + Vector((sd * 7.3, 1.7, 3.1))
        wv = noise.noise_vector(q * 0.8) * 0.55; n = noise.noise(q + wv); n2 = noise.noise(q * 1.7 + wv * 1.5 + Vector((9, 4, 2)))
        groove = math.exp(-(n / 0.085) ** 2) * 0.115 + math.exp(-(n2 / 0.07) ** 2) * 0.05
        mid = math.exp(-(p.x / 0.05) ** 2) * 0.2 * max(0.0, min(1.0, p.z * 2 + 0.7))
        r = 1.0 + 0.03 * noise.noise(q * 0.5) - groove - mid
        x, y, z = p.x * r * 0.74, p.y * r * 1.0, p.z * r * 0.78
        if z < -0.28: z = -0.28 + (z + 0.28) * 0.42
        # temporal lobes bulge low on the sides
        x *= 1 + 0.12 * math.exp(-((p.z + 0.25) / 0.25) ** 2) * math.exp(-((p.y + 0.1) / 0.5) ** 2)
        v.co = (x, y, z)
    me = bpy.data.meshes.new("brain"); bm.to_mesh(me); bm.free()
    for f in me.polygons: f.use_smooth = True
    me.materials.append(PINK); return me
BRM = brain_mesh()
def brain(name, parent, loc, s, rz):
    r = root(name); r.parent = parent; r.location = loc; r.rotation_euler = (0, 0, rz); r.scale = (s, s, s)
    o = bpy.data.objects.new(name + "m", BRM); bpy.context.collection.objects.link(o); o.parent = r
    for k in range(7):
        c = ring(f"{name}cb{k}", 0.30 - 0.035 * abs(k - 3), 0.045, (0, 0.62, -0.40 - 0.05 * (k - 3)), PINKD, r); c.scale = (1.15, 0.8, 1)
    sph(name + "cbc", 0.27, (0, 0.62, -0.4), PINKD, r)
    st = cyl(name + "st", 0.12, 0.5, (0, 0.32, -0.55), PINKD, r, (0.35, 0, 0), 24)
    return r


def lathe(name, prof, mat, parent, n=96):
    vs, fs = [], []
    for r_, z_ in prof:
        for j in range(n): a = 2 * math.pi * j / n; vs.append((r_ * math.cos(a), r_ * math.sin(a), z_))
    for i in range(len(prof) - 1):
        for j in range(n): j2 = (j + 1) % n; fs.append((i * n + j, i * n + j2, (i + 1) * n + j2, (i + 1) * n + j))
    return mesh_obj(name, vs, fs, mat, parent)
def catmull(P, k=10):
    P = [Vector(p) for p in P]; out = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for j in range(k): t = j / k; out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return [(max(0.0, p.x), p.y) for p in out + [P[-1]]]
WHT = np.array([1.0, 0.95, 0.95]); RD = np.array([1.35, 0.04, 0.07])
# ---------------- 1: tired eye. Dots = iris fibres and red veins ----------------
EZ = 1.5; EY = root("eye"); EY.parent = CEN; EY.location = (0, 0, EZ); GZ = root("gaze"); GZ.parent = EY
def smooth_sph(n, r, mat, par): bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=96, ring_count=64); o = link(bpy.context.object, par, mat); o.name = n; [setattr(p, "use_smooth", True) for p in o.data.polygons]; return o
SCL = M("scl", (0.86, 0.8, 0.8), 0.16, 0.0, (1, 0.8, 0.8), 0.06); smooth_sph("ball", 0.85, SCL, GZ)
def disc_on(n, th, r, mat, seg=72, rn=10):
    vs = [(0, -r, 0)]; fs = []
    for i in range(1, rn + 1):
        for j in range(seg): q = th * i / rn; a = 2 * math.pi * j / seg; vs.append((r * math.sin(q) * math.cos(a), -r * math.cos(q), r * math.sin(q) * math.sin(a)))
    fs += [(0, 1 + j, 1 + (j + 1) % seg) for j in range(seg)]
    for i in range(rn - 1):
        for j in range(seg): j2 = (j + 1) % seg; fs.append((1 + i * seg + j, 1 + (i + 1) * seg + j, 1 + (i + 1) * seg + j2, 1 + i * seg + j2))
    return mesh_obj(n, vs, fs, mat, GZ)
disc_on("irisb", 0.60, 0.853, M("irisb", (0.10, 0.002, 0.004), 0.3)); PUP = M("pupm", (0.002, 0.002, 0.003), 0.04)
disc_on("pup", 0.23, 0.866, PUP)
box("gl1", (0.11, 0.012, 0.15), (-0.17, -0.872, 0.17), M("glint", (1, 1, 1), 0.2, 0.0, (1, 1, 1), 2.5), GZ, 0.01, (-0.2, 0, -0.2))
LIDM = M("lidm", (0.42, 0.006, 0.012), 0.22); LUP = root("lup"); LUP.parent = EY; LLO = root("llo"); LLO.parent = EY
def hemi(n, r, sgn, par):
    pr = [(r * math.cos(math.radians(a)), sgn * r * math.sin(math.radians(a))) for a in range(0, 91, 3)]; lathe(n, pr, LIDM, par, 96); ring(n + "e", r, 0.016, (0, 0, 0), SILV, par)
hemi("hup", 0.94, 1, LUP); hemi("hlo", 0.905, -1, LLO)
n1 = 7400; fib = rng.integers(0, 170, n1); az = fib / 170 * 2 * np.pi + rng.normal(0, 0.006, n1); q = 0.245 + (0.585 - 0.245) * rng.random(n1) ** 0.85; az = az + 0.05 * np.sin(q * 22 + fib)
def onsph(q, az, r): return np.stack([r * np.sin(q) * np.cos(az), -r * np.cos(q), r * np.sin(q) * np.sin(az)], 1)
IR = onsph(q, az, 0.866); u_ = (q - 0.245) / 0.34; ICOL = WHT * (1 - np.clip(u_ * 1.7, 0, 1))[:, None] * 1.5 + RD * np.clip(u_ * 1.7, 0.15, 1)[:, None] * (0.55 + 0.75 * rng.random(n1))[:, None]
vp = []
for k in range(46):
    a, th = rng.uniform(0, 2 * np.pi), 1.45; da = 0
    for s in range(60):
        vp.append((th, a)); th -= rng.uniform(0.008, 0.016); da = 0.8 * da + rng.normal(0, 0.012); a += da
        if th < 0.72: break
        if rng.random() < 0.02: a += rng.choice([-0.12, 0.12])
vp = np.array(vp); k = rng.integers(0, len(vp), ND - n1); VE = onsph(vp[k, 0] + rng.normal(0, 0.003, ND - n1), vp[k, 1] + rng.normal(0, 0.003, ND - n1), 0.857)
EYEP = np.vstack([IR, VE]); EYEC = np.vstack([ICOL, np.repeat(RD[None] * 0.75, ND - n1, 0)])
# ---------------- 2: swaying glass, dots = the drink ----------------
GL = root("gl"); GL.parent = CEN; GL.location = (0, 0, 0.42)
GP = catmull([(0.02, 0.0), (0.44, 0.012), (0.40, 0.045), (0.07, 0.09), (0.045, 0.3), (0.045, 0.62), (0.12, 0.74), (0.42, 0.95), (0.58, 1.25), (0.56, 1.55), (0.47, 1.95)], 8)
GLM = M("glm", (0.92, 0.94, 1.0), 0.04, 0.0, (1, 0.9, 0.9), 0.12, alpha=0.22); lathe("glo", GP, GLM, GL); ring("glr", 0.47, 0.012, (0, 0, 1.95), SILV, GL)
gz = np.array([p[1] for p in GP]); gr = np.array([p[0] for p in GP]); m_ = gz > 0.76; order = np.argsort(gz[m_]); gzz, grr = gz[m_][order], gr[m_][order]
def bowl(z): return np.interp(z, gzz, grr) * 0.95 - 0.012
LV = 1.38; z = []; 
while len(z) < ND: zz = rng.uniform(0.79, LV, 4000); z += list(zz[rng.random(4000) < (bowl(zz) / 0.56) ** 2])
z = np.array(z[:ND]); a = rng.uniform(0, 2 * np.pi, ND); rr = np.sqrt(rng.random(ND)); LIQ = np.stack([rr, a, z], 1)
# ---------------- 3: brain ----------------
BR = brain("br", CEN, (0, 0, 1.42), 0.86, math.radians(62)); bpy.context.view_layer.update()
BRP = sample([o for o in BR.children if o.name.startswith("brm")][0], ND, 0.012); PATCH = np.array([noise.noise(Vector(p) * 2.2) for p in BRP])
# ---------------- 4: eleven moons ----------------
MI = np.arange(ND) % 11; ma = np.pi / 2 - MI / 11 * 2 * np.pi; MC = np.stack([0.98 * np.cos(ma), np.zeros(ND), 1.52 + 0.88 * np.sin(ma)], 1)
kk = (np.arange(ND) // 11) + 0.5; kn = ND // 11 + 1; p_ = np.arccos(1 - 2 * kk / kn); t_ = math.pi * (1 + 5 ** 0.5) * kk; NRM = np.stack([np.cos(t_) * np.sin(p_), np.sin(t_) * np.sin(p_), np.cos(p_)], 1); MOON = MC + NRM * 0.175
MCOREM = M("mcore", (0.03, 0.004, 0.006), 0.4); MCORE = [sph(f"mc{i}", 0.165, (0.98 * math.cos(math.pi / 2 - i / 11 * 2 * math.pi), 0, 1.52 + 0.88 * math.sin(math.pi / 2 - i / 11 * 2 * math.pi)), MCOREM, CEN) for i in range(11)]
LIT = np.clip((NRM @ np.array([0.86, 0.36, 0.36])) * 5.0, 0, 1)
# ---------------- 5: something that isn't there ----------------
def ghost(n):
    out = []
    while len(out) < n:
        a, z = rng.uniform(-np.pi, 0), rng.uniform(0, 1.55); r = 0.58 * math.sqrt(max(0, 1 - ((z - 0.98) / 0.57) ** 2)) if z > 0.98 else 0.58 + 0.10 * (0.98 - z) ** 1.5
        if z < 0.12 + 0.10 * math.cos(a * 7) or rng.random() > (r / 0.68): continue
        x, y = r * math.cos(a), r * math.sin(a)
        if ((abs(x) - 0.2) / 0.095) ** 2 + ((z - 1.08) / 0.14) ** 2 < 1 or (x / 0.09) ** 2 + ((z - 0.78) / 0.12) ** 2 < 1: continue
        out.append((x, y, z + 0.72))
    return np.array(out)
GHO = ghost(ND)
# ---------------- 6: trophy ----------------
TROM = M("trom", (0.9, 0.9, 0.93), 0.2, 0.55, (1, 0.95, 0.95), 0.16); TR_ = root("tro"); TR_.parent = CEN; TR_.location = (0, 0, 0.36)
TP = catmull([(0.0, 0.86), (0.2, 0.88), (0.42, 1.1), (0.53, 1.45), (0.56, 1.82)], 8); TM_ = lathe("trc", [(0.07, 0.42), (0.07, 0.8), (0.12, 0.86)] + TP[8:] + [(0.60, 1.84), (0.60, 1.88), (0.54, 1.88), (0.50, 1.5), (0.38, 1.15), (0.0, 0.95)], TROM, TR_)
TB = lathe("trb", [(0.0, 0.0), (0.42, 0.0), (0.42, 0.2), (0.40, 0.22), (0.30, 0.24), (0.28, 0.36), (0.10, 0.42), (0.07, 0.46)], CASEK, TR_); HN = []
for sx in (-1, 1): HN.append(tube_path(f"trh{sx}", [Vector((sx * x, 0, z)) for x, z in catmull([(0.55, 1.68), (0.80, 1.72), (0.88, 1.45), (0.72, 1.2), (0.47, 1.17)], 8)], 0.04, TROM, TR_))
TROP = np.vstack([sample(TM_, 6600, 0.01), sample(TB, 1800, 0.01), sample(HN[0], 800, 0.01), sample(HN[1], 800, 0.01)])
# ---------------- the dots ----------------
OC = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float); OF = np.array([(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)])
DME = bpy.data.meshes.new("dots"); DME.from_pydata((rng.random((ND * 6, 3)) * 7 - 3.5).tolist(), [], (OF[None] + 6 * np.arange(ND)[:, None, None]).reshape(-1, 3).tolist()); DOTS = bpy.data.objects.new("dots", DME); bpy.context.collection.objects.link(DOTS)
CA = DME.color_attributes.new("dc", "FLOAT_COLOR", "POINT"); DM = bpy.data.materials.new("dm"); DM.use_nodes = True; n_ = DM.node_tree; n_.nodes.clear()
at = n_.nodes.new("ShaderNodeVertexColor"); at.layer_name = "dc"; em = n_.nodes.new("ShaderNodeEmission"); ou = n_.nodes.new("ShaderNodeOutputMaterial"); n_.links.new(at.outputs[0], em.inputs[0]); n_.links.new(em.outputs[0], ou.inputs[0]); DM.shadow_method = "NONE"; DME.materials.append(DM)
RND = rng.random(ND); RN3 = rng.normal(0, 1, (ND, 3)); RN3 /= np.linalg.norm(RN3, axis=1)[:, None]
def set_dots(P, col, r):
    r = np.broadcast_to(np.asarray(r, float), (ND,)); V = (P[:, None, :] + OC[None] * r[:, None, None]).astype(np.float32); DME.vertices.foreach_set("co", V.ravel())
    c = np.ones((ND, 6, 4), np.float32); c[..., :3] = col[:, None, :]; CA.data.foreach_set("color", c.ravel()); DME.update()

T24 = Type3D("t24", "24", CEN, (0, 1.05, 2.66), 1.0, TYPEW); THO = Type3D("tho", "HOURS", CEN, (0, -1.22, 0.02), 0.56, TYPEK)
T10 = Type3D("t10", "0.10%", CEN, (0, 1.05, 2.66), 0.86, TYPEW); TAL = Type3D("tal", "ALCOHOL", CEN, (0, -1.22, 0.02), 0.44, ORNG)
TMS = Type3D("tms", "MICROSLEEP", CEN, (0, -1.22, 0.02), 0.37, TYPEK)
T64 = Type3D("t64", "264", CEN, (0, -0.05, 1.27), 0.74, TYPEW); TH2 = Type3D("th2", "HOURS", CEN, (0, -1.22, 0.02), 0.56, TYPEK)
TD4 = Type3D("td4", "DAY 4", CEN, (0, 1.05, 2.60), 0.82, TYPEW); TST = Type3D("tst", "STOPPED", CEN, (0, -1.22, 0.02), 0.46, ORNG)
