import numpy as np
rng = np.random.default_rng(50); ND = 10000
CEN = root("centre"); pedestal("ped", CEN, 1.0, 0.3)
def tris(o):
    bpy.context.view_layer.update(); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = e.to_mesh(); me.calc_loop_triangles(); w = np.array(o.matrix_world)
    v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3) @ w[:3, :3].T + w[:3, 3]
    t = np.empty(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", t); return v, t.reshape(-1, 3)
def sample(o, n, off=0.008):
    v, t = tris(o); a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]; nr = np.cross(b - a, c - a); ar = np.linalg.norm(nr, axis=1); k = rng.choice(len(t), n, p=ar / ar.sum())
    u, w = rng.random(n), rng.random(n); f = u + w > 1; u[f], w[f] = 1 - u[f], 1 - w[f]
    return a[k] + (b[k] - a[k]) * u[:, None] + (c[k] - a[k]) * w[:, None] + nr[k] / ar[k][:, None] * off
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
WM = M("wm", (0.9, 0.89, 0.9), 0.22, 0.0, (1, 0.95, 0.95), 0.05); SM = M("sm", (0.9, 0.9, 0.93), 0.18, 0.6, (1, 0.95, 0.95), 0.12); RM_ = M("rm_", (0.62, 0.008, 0.016), 0.18, 0.0, (1, 0.01, 0.02), 0.12)
# ---------------- 1: coin (generic) ----------------
CO = root("co"); CO.parent = CEN; CO.location = (0, 0, 1.42); COI = root("coi"); COI.parent = CO; COI.rotation_euler = (math.pi / 2, 0, 0)
coin = lathe("coin", [(0.0, -0.07), (0.74, -0.07), (0.76, -0.095), (0.88, -0.095), (0.92, -0.06), (0.92, 0.06), (0.88, 0.095), (0.76, 0.095), (0.74, 0.07), (0.0, 0.07)], SM, COI, 128)
for k in range(72): a = 2 * math.pi * k / 72; box("rd", (0.012, 0.018, 0.11), (0.925 * math.cos(a), 0.925 * math.sin(a), 0), SM, COI, 0, (0, 0, a))
CT = Type3D("ct", "1", CO, (0, -0.115, -0.40), 1.15, RM_, ext=0.03); [setattr(o, "location", (x, 0, 0)) for o, x in CT.ch]
for k in range(24): a = 2 * math.pi * k / 24; sph("bd", 0.018, (0.67 * math.cos(a), 0.67 * math.sin(a), 0.075), RM_, COI)
bpy.context.view_layer.update(); COP = sample(coin, ND, 0.012); COP[:, 2] -= 1.42
# ---------------- 2: bank ----------------
BK = root("bk"); BK.parent = CEN; BK.location = (0, 0, 0.31); bp = []
for k, (w, d, z) in enumerate(((1.80, 0.92, 0.04), (1.68, 0.84, 0.12), (1.56, 0.76, 0.20))): bp.append(box(f"st{k}", (w, d, 0.075), (0, 0, z), WM, BK, 0.01))
bp.append(box("wall", (1.22, 0.42, 1.0), (0, 0.10, 0.745), WM, BK, 0.01)); bp.append(box("door", (0.24, 0.03, 0.55), (0, -0.13, 0.52), RM_, BK, 0.01))
for k in range(6): x = -0.62 + 1.24 * k / 5; x += 0.0; bp.append(cyl(f"cl{k}", 0.062, 0.92, (x, -0.26, 0.725), SM, BK, verts=32)); bp.append(box(f"cb{k}", (0.17, 0.17, 0.05), (x, -0.26, 0.265), WM, BK, 0.008)); bp.append(box(f"cc{k}", (0.17, 0.17, 0.05), (x, -0.26, 1.21), WM, BK, 0.008))
bp.append(box("arch", (1.56, 0.74, 0.13), (0, 0, 1.305), WM, BK, 0.012)); tri = [(-0.82, 1.38), (0.82, 1.38), (0, 1.80)]; bp.append(mesh_obj("ped_", [(x, y, z) for y in (-0.39, 0.39) for x, z in tri], [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], WM, BK, False)); cyl("disc", 0.11, 0.03, (0, -0.40, 1.53), RM_, BK, (math.pi / 2, 0, 0), 40)
bpy.context.view_layer.update(); ar = [560] * 3 + [1300, 250] + sum([[330, 60, 60] for _ in range(6)], []) + [1100, 1970]; BKP = np.vstack([sample(o, n, 0.011) for o, n in zip(bp, ar)]); BKP = np.vstack([BKP, BKP[rng.integers(0, len(BKP), max(0, ND - len(BKP)))]])[:ND]; rng.shuffle(BKP)
# ---------------- 3: number typed on a screen ----------------
SC = root("sc"); SC.parent = CEN; SC.location = (0, 0, 1.45); rrect_prism("scf", 2.16, 1.10, 0.09, 0.12, SILV, SC); rrect_prism("scb", 2.08, 1.02, 0.02, 0.10, CASEK, SC).location = (0, -0.045, 0); cyl("scs", 0.05, 0.55, (0, 0.02, -0.83), SILV, SC); cyl("scp", 0.34, 0.035, (0, 0.02, -1.115), SILV, SC, verts=64)
NUM = np.load("/home/claude/money/num.npy"); CUR = box("cur", (0.035, 0.012, 0.42), (0, -0.075, 0), SPARKM, SC)
# ---------------- 4: house ----------------
HO = root("ho"); HO.parent = CEN; HO.location = (0, 0, 0.32); hp = [box("hb", (1.18, 0.86, 0.78), (0, 0, 0.39), WM, HO, 0.012)]
hp.append(mesh_obj("hg", [(x, y, z) for x in (-0.58, 0.58) for y, z in ((-0.43, 0.782), (0.43, 0.782), (0, 1.24))], [(0, 2, 1), (3, 4, 5), (0, 1, 4, 3)], WM, HO, False))
for s in (-1, 1): r = box(f"hr{s}", (1.40, 0.74, 0.055), (0, s * 0.265, 1.055), RM_, HO, 0.01); r.rotation_euler = (-s * math.atan2(0.46, 0.43), 0, 0); hp.append(r)
box("hd", (0.22, 0.03, 0.46), (0.0, -0.446, 0.24), RM_, HO, 0.01); sph("hk", 0.016, (0.07, -0.468, 0.24), SILV, HO)
WL = M("wl", (0.9, 0.75, 0.45), 0.2, 0.0, (1.0, 0.72, 0.35), 1.2)
for x in (-0.37, 0.37): box("wf", (0.27, 0.03, 0.29), (x, -0.44, 0.45), SILV, HO, 0.008); box("wg", (0.22, 0.012, 0.24), (x, -0.462, 0.45), WL, HO); box("wv", (0.014, 0.014, 0.24), (x, -0.474, 0.45), SILV, HO); box("wh", (0.22, 0.014, 0.014), (x, -0.474, 0.45), SILV, HO)
hp.append(box("chim", (0.15, 0.15, 0.40), (0.36, 0.20, 1.26), WM, HO, 0.01)); bpy.context.view_layer.update(); HOP = np.vstack([sample(o, n, 0.011) for o, n in zip(hp, (3600, 1100, 2400, 2400, 500))])
# ---------------- 5: savings jar ----------------
JR = root("jr"); JR.parent = CEN; JR.location = (0, 0, 0.31); JG = M("jg", (0.92, 0.94, 1.0), 0.04, 0.0, (1, 0.9, 0.9), 0.06, alpha=0.18)
JP = catmull([(0.0, 0.01), (0.50, 0.01), (0.62, 0.10), (0.64, 0.5), (0.63, 1.05), (0.50, 1.32), (0.44, 1.42), (0.46, 1.50)], 8); lathe("jar", JP, JG, JR); lathe("lid", [(0.0, 1.50), (0.50, 1.50), (0.51, 1.52), (0.51, 1.62), (0.49, 1.645), (0.0, 1.65)], SM, JR); box("slot", (0.30, 0.035, 0.012), (0, 0, 1.652), BLACKM, JR)
jz = np.array([p[1] for p in JP]); jr = np.array([p[0] for p in JP]); z = rng.uniform(0.05, 0.92, ND); a = rng.uniform(0, 2 * np.pi, ND); rr = np.sqrt(rng.random(ND)) * (np.interp(z, jz[2:], jr[2:]) * 0.93 - 0.01); JAP = np.stack([rr * np.cos(a), rr * np.sin(a), z + 0.31], 1); JTOP = np.clip((z - 0.86) / 0.06, 0, 1)
# ---------------- 6: 100 x 100 dots, 3 rows = 3 percent ----------------
gi, gj = np.divmod(np.arange(ND), 100); GRID = np.stack([(gi - 49.5) * 0.0192, np.zeros(ND), 1.50 + (gj - 49.5) * 0.0192], 1); G3 = gj < 3; pm = rng.permutation(ND); GRID, G3 = GRID[pm], G3[pm]
OC = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float); OF = np.array([(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)])
DME = bpy.data.meshes.new("dots"); DME.from_pydata((rng.random((ND * 6, 3)) * 7 - 3.5).tolist(), [], (OF[None] + 6 * np.arange(ND)[:, None, None]).reshape(-1, 3).tolist()); DOTS = bpy.data.objects.new("dots", DME); bpy.context.collection.objects.link(DOTS)
CA = DME.color_attributes.new("dc", "FLOAT_COLOR", "POINT"); DM = bpy.data.materials.new("dm"); DM.use_nodes = True; n_ = DM.node_tree; n_.nodes.clear()
at = n_.nodes.new("ShaderNodeVertexColor"); at.layer_name = "dc"; em = n_.nodes.new("ShaderNodeEmission"); ou = n_.nodes.new("ShaderNodeOutputMaterial"); n_.links.new(at.outputs[0], em.inputs[0]); n_.links.new(em.outputs[0], ou.inputs[0]); DM.shadow_method = "NONE"; DME.materials.append(DM)
RND = rng.random(ND); RN3 = rng.normal(0, 1, (ND, 3)); RN3 /= np.linalg.norm(RN3, axis=1)[:, None]
def set_dots(P, col, r):
    r = np.broadcast_to(np.asarray(r, float), (ND,)); V = (P[:, None, :] + OC[None] * r[:, None, None]).astype(np.float32); DME.vertices.foreach_set("co", V.ravel())
    c = np.ones((ND, 6, 4), np.float32); c[..., :3] = col[:, None, :]; CA.data.foreach_set("color", c.ravel()); DME.update()


T97 = Type3D("t97", "97%", CEN, (0, 1.05, 2.62), 0.92, TYPEW); TNC = Type3D("tnc", "NOT CASH", CEN, (0, -1.22, 0.02), 0.46, TYPEK)
TLO = Type3D("tlo", "LOAN", CEN, (0, -1.22, 0.02), 0.64, TYPEK); TNW = Type3D("tnw", "NEW MONEY", CEN, (0, -1.22, 0.02), 0.42, ORNG); TSV = Type3D("tsv", "SAVINGS", CEN, (0, -1.22, 0.02), 0.48, TYPEK)
TGN = Type3D("tgn", "GONE", CEN, (0, -1.22, 0.02), 0.64, ORNG); T3 = Type3D("t3", "3%", CEN, (0, 1.05, 2.72), 0.86, ORNG); TCA = Type3D("tca", "CASH", CEN, (0, -1.22, 0.02), 0.62, ORNG)
