import bpy, sys, os, json, math, random, bmesh; bpy.ops.wm.read_factory_settings(use_empty=True); LOOK_DIR = "/home/claude/face"; sys.path.insert(0, LOOK_DIR)
for q in ("look.py", "motion.py", "mech.py", "real.py", "tech.py"): exec(open(LOOK_DIR + "/" + q).read())
import numpy as np, dyn; from mathutils.bvhtree import BVHTree
init(); random.seed(2); FPS = 30; TOTAL = dyn.T; NF = int(round(TOTAL * FPS)); R = metals(); MAT.update(rubber=R["rubber"], dark=R["dark"], steel=R["steel"]); F = range(-1, NF + 1); mj = lambda u: float(dyn.mj(u)); pi = math.pi; V3 = Vector; ROOT = emp("root"); rg = np.random.default_rng(4)
x40 = open("ex40_film.py").read(); exec(x40[x40.index("def mesh("):x40.index("ball = [")]); ball = [(math.sin(pi * i / 40), -math.cos(pi * i / 40)) for i in range(41)]; AX = (pi / 2, 0, 0)
def emis(name, col, e, base=(.02, .02, .02)):
    m = bpy.data.materials.new(name); m.use_nodes = True; q = m.node_tree.nodes["Principled BSDF"]; q.inputs["Base Color"].default_value = (*base, 1); q.inputs["Emission Color"].default_value = (*lin(col), 1); q.inputs["Emission Strength"].default_value = e; return m
def glowm(name, a_="#58B4FF", b_="#FF1420"):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = N(m.node_tree); b = m.node_tree.nodes["Principled BSDF"]; A = lambda a: t.n("ShaderNodeAttribute", attribute_name=a).outputs["Fac"]; c = t.mix(A("r"), lin(a_), lin(b_)); t.put(b.inputs["Emission Color"], c); b.inputs["Base Color"].default_value = (0, 0, 0, 1); b.inputs["Specular IOR Level"].default_value = 0; t.put(b.inputs["Emission Strength"], A("e")); m.shadow_method = "NONE"; return m
def addv(name, col):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = N(m.node_tree); m.node_tree.nodes.clear(); m.blend_method = "BLEND"; m.shadow_method = "NONE"; e = t.n("ShaderNodeEmission"); e.inputs[0].default_value = (*lin(col), 1); t.l.new(t.n("ShaderNodeAttribute", attribute_name="e").outputs["Fac"], e.inputs[1]); a = t.n("ShaderNodeAddShader"); t.l.new(t.n("ShaderNodeBsdfTransparent").outputs[0], a.inputs[0]); t.l.new(e.outputs[0], a.inputs[1]); o = t.n("ShaderNodeOutputMaterial"); t.l.new(a.outputs[0], o.inputs[0]); return m
W = lambda v: np.stack([-v[:, 1], v[:, 0], v[:, 2]], 1) * .15
ss = lambda u: np.clip(u, 0, 1) ** 2 * (3 - 2 * np.clip(u, 0, 1))
# ---------- skin ----------
def skin(name="skin"):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = N(m.node_tree); b = m.node_tree.nodes["Principled BSDF"]; mp = t.n("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (6.67,) * 3; t.l.new(t.n("ShaderNodeTexCoord").outputs["Object"], mp.inputs[0]); tc = mp.outputs[0]; A = lambda a: t.n("ShaderNodeAttribute", attribute_name=a).outputs["Fac"]
    def noise(s, d=1.5): q = t.n("ShaderNodeTexNoise"); q.inputs["Scale"].default_value = s; q.inputs["Detail"].default_value = d; t.l.new(tc, q.inputs["Vector"]); return q.outputs[0]
    def voro(s, f="F1"): q = t.n("ShaderNodeTexVoronoi", feature=f); q.inputs["Scale"].default_value = s; t.l.new(tc, q.inputs["Vector"]); return q.outputs["Distance"]
    c = t.mix(t.rng(noise(.35), .35, .7), lin("#8A5440"), lin("#B07A60")); c = t.mix(t.m("MULTIPLY", t.rng(noise(1.1), .45, .75), .35), c, lin("#A04A3E")); po = t.rng(voro(6.5), .02, .17, 1., 0.); c = t.mix(t.m("MULTIPLY", po, .30), c, lin("#5A2416")); c = t.mix(t.m("MULTIPLY", A("cav"), .7), c, lin("#3A0E0A")); c = t.mix(t.m("MULTIPLY", A("lip"), .6), c, lin("#8E2E2C")); c = t.mix(t.m("MULTIPLY", A("hair"), .95), c, lin("#0B0708")); t.put(b.inputs["Base Color"], c)
    h = t.m("SUBTRACT", t.m("MULTIPLY", noise(9.), .35), t.m("ADD", t.m("MULTIPLY", t.rng(voro(2.6, "DISTANCE_TO_EDGE"), 0., .08, 1., 0.), .05), t.m("MULTIPLY", po, .6))); bp = t.n("ShaderNodeBump"); bp.inputs["Strength"].default_value = .30; bp.inputs["Distance"].default_value = .006; t.l.new(h, bp.inputs["Height"]); t.l.new(bp.outputs[0], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = .47; b.inputs["Coat Weight"].default_value = .08; b.inputs["Coat Roughness"].default_value = .3; t.put(b.inputs["Emission Color"], lin("#FF2A12")); t.put(b.inputs["Emission Strength"], t.m("MULTIPLY", A("thin"), .02)); return m
SK = skin()
def skinobj(n, v, f, at, ratio, it=12, kk=.10):
    E = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); E = np.concatenate([E, E[:, ::-1]]); c = np.bincount(E[:, 0], minlength=len(v)); s = v.copy()
    for _ in range(it): s = np.stack([np.bincount(E[:, 0], weights=s[E[:, 1], i], minlength=len(v)) for i in range(3)], 1) / np.maximum(c, 1)[:, None]
    me = bpy.data.meshes.new(n); me.from_pydata(v.tolist(), [], f.tolist()); me.update(); no = np.empty(len(v) * 3); me.vertices.foreach_get("normal", no); d = ((s - v) * no.reshape(-1, 3)).sum(1); at = dict(at, cav=np.clip(d / (kk * .15) - .1, 0, 1))
    for k in ("lip", "hair", "thin", "cav"): a = me.attributes.new(k, "FLOAT", "POINT"); a.data.foreach_set("value", np.broadcast_to(at.get(k, 0.), len(v)).astype(np.float32))
    o = _add(n, me, SK, None, (0, 0, 0), (0, 0, 0), 180); m = o.modifiers.new("d", "DECIMATE"); m.ratio = ratio; bpy.context.view_layer.update(); nm = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = nm; return o
def hairw(v): x, y, z = v[:, 0], np.abs(v[:, 1]), v[:, 2]; ln = np.interp(x, [-9, -7.6, -5.6, -4.2, -3.2, -2.4, -1.4, -.9, 2.2, 3.2, 5, 9], [14, 9.2, 7.6, 6.2, 4.9, 4.3, 4.2, 4.4, 4.0, -2., -5.8, -6.5]) + .35 * np.sin(x * 3.1); return ss((z - ln) / .9)
Z = np.load("head.npz"); hv, hf = Z["v"].astype(float), Z["f"][:, ::-1]; cut = (np.abs(hv[:, 0] - .2) < 2.85) & (np.abs(hv[:, 2]) < 3.75) & (np.abs(hv[:, 1]) > 3); kf_ = ~cut[hf].all(1); hf2 = hf[kf_]
lip = np.exp(-(((hv[:, 0] + 10.2) / 1.1) ** 2 + ((hv[:, 2] + 5.35) / .95) ** 2 + (hv[:, 1] / 2.3) ** 4)); use = np.unique(hf2); mp_ = -np.ones(len(hv), int); mp_[use] = np.arange(len(use))
skinobj("head", W(hv)[use], mp_[hf2], dict(lip=lip[use], hair=hairw(hv)[use]), .34)
Z = np.load("ear.npz"); el, ef = Z["v"].astype(float), Z["f"][:, ::-1]; ev = el + np.array([0, -6.55, 0]); ev[:, 1] += .03 * ss(np.maximum((np.abs(ev[:, 0] - .2) - 2.1) / .75, (np.abs(ev[:, 2]) - 3.0) / .75)); k = ((np.abs(ev[:, 0] - .2) < 3.3) & (np.abs(ev[:, 2]) < 4.2) & (ev[:, 1] < -3.5))[ef].all(1); ef = ef[k]; use = np.unique(ef); mp_ = -np.ones(len(ev), int); mp_[use] = np.arange(len(use)); ef = mp_[ef]; ev = ev[use]; el = el[use]; w_ = -el[:, 1]
at = dict(thin=np.clip((w_ - .75 - .25 * el[:, 0]) / .55, 0, 1), hair=hairw(ev) * (w_ < .15)); ew = W(ev); skinobj("earR", ew, ef, at, .2, 30, .09); skinobj("earL", ew * np.array([-1, 1, 1]), ef[:, ::-1], at, .34, 30, .09)
# ---------- body ----------
Z = np.load("body.npz"); tee = bpy.data.materials.new("tee"); tee.use_nodes = True; t = N(tee.node_tree); b = tee.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*lin("#14161F"), 1); b.inputs["Roughness"].default_value = .9; me = bpy.data.meshes.new("body"); me.from_pydata(W(Z["v"].astype(float)).tolist(), [], Z["f"][:, ::-1].tolist()); o = _add("body", me, tee, None, (0, 0, 0), (0, 0, 0), 180); o.modifiers.new("d", "DECIMATE").ratio = .2
q = np.array([2.75, 0, -18.]); tube("collar", [tuple(W(np.array([[2.75 + 5.75 * math.cos(a), 5.75 * math.sin(a), -18.0 + .58 * math.cos(a)]]))[0]) for a in np.linspace(0, TAU, 49)[:-1]], .065, tee, None, cyc=True)
# ---------- eyes: sclera, fibrous brown iris, wet cornea ----------
ir = bpy.data.materials.new("eye"); ir.use_nodes = True; t = N(ir.node_tree); b = ir.node_tree.nodes["Principled BSDF"]; tc = t.n("ShaderNodeTexCoord").outputs["Object"]; s_ = t.n("ShaderNodeSeparateXYZ"); t.l.new(tc, s_.inputs[0]); x, y, z = s_.outputs; r_ = t.m("SQRT", t.m("ADD", t.m("MULTIPLY", x, x), t.m("MULTIPLY", y, y))); cb = t.n("ShaderNodeCombineXYZ"); t.put(cb.inputs[0], t.m("DIVIDE", x, r_)); t.put(cb.inputs[1], t.m("DIVIDE", y, r_)); t.put(cb.inputs[2], t.m("MULTIPLY", r_, .9)); nz = t.n("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 9.; nz.inputs["Detail"].default_value = 5.; t.l.new(cb.outputs[0], nz.inputs["Vector"]); n2 = t.n("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 3.; n2.inputs["Detail"].default_value = 6.; t.l.new(tc, n2.inputs["Vector"])
c = t.mix(t.rng(nz.outputs[0], .35, .68), lin("#2A1208"), lin("#9A5A24")); c = t.mix(t.rng(r_, .46, .60), c, lin("#120806")); wh_ = t.mix(t.rng(n2.outputs[0], .52, .72), lin("#CFC6C0"), lin("#C58F86")); c = t.mix(t.rng(r_, .59, .655), c, wh_); c = t.mix(t.rng(r_, .22, .26, 1., 0.), c, (.001, .001, .001)); t.put(b.inputs["Base Color"], c); b.inputs["Roughness"].default_value = .22; b.inputs["Coat Weight"].default_value = 1.; b.inputs["Coat Roughness"].default_value = .02; EY = []
for s in (-1, 1):
    o = turn(f"eye{s}", [(1.35 * a, 1.35 * b_) for a, b_ in ball], ir, None, tuple(W(np.array([[-7.52, s * 3.1, 1.55]]))[0]), (pi / 2, 0, 0), n=64); o.scale = (.15,) * 3; EY.append(o)
# ---------- hair, brows, lashes ----------
bv = BVHTree.FromPolygons(hv.tolist(), hf.tolist()); hm = bpy.data.materials.new("hairm"); hm.use_nodes = True; b = hm.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (.010, .007, .007, 1); b.inputs["Roughness"].default_value = .42
def strands(name, ro, fl, nr, L, rad, lift, seg=3):
    n = len(ro); s = np.linspace(0, 1, seg); P = ro[:, None] + (L[:, None, None] * s[None, :, None]) * fl[:, None] + (lift * L)[:, None, None] * np.sin(s * 2.1)[None, :, None] * nr[:, None]; a = np.cross(fl, nr); a /= np.linalg.norm(a, axis=1)[:, None] + 1e-9; rr = (rad * (1 - .8 * s))[None, :, None]; v = np.stack([P + rr * (math.cos(q) * a[:, None] + math.sin(q) * nr[:, None]) for q in (0, 2.094, 4.189)], 2).reshape(-1, 3)
    i = np.arange(n)[:, None, None] * seg * 3 + np.arange(seg - 1)[None, :, None] * 3 + np.arange(3)[None, None]; j = np.arange(n)[:, None, None] * seg * 3 + np.arange(seg - 1)[None, :, None] * 3 + ((np.arange(3) + 1) % 3)[None, None]; me = bpy.data.meshes.new(name); me.from_pydata(W(v).tolist(), [], np.stack([i, j, j + 3, i + 3], -1).reshape(-1, 4).tolist()); return _add(name, me, hm, None, (0, 0, 0), (0, 0, 0), 180)
tri = hv[hf2]; no = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); ar = np.linalg.norm(no, axis=1); no /= ar[:, None] + 1e-9; ce = tri.mean(1); pr = ar * (hairw(ce) > .35) * (ce[:, 0] < 6); pr /= pr.sum(); NH = 11000; q = rg.choice(len(tri), NH, p=pr); u = rg.random((NH, 2)); u = np.where(u.sum(1)[:, None] > 1, 1 - u, u); ro = tri[q, 0] + (tri[q, 1] - tri[q, 0]) * u[:, :1] + (tri[q, 2] - tri[q, 0]) * u[:, 1:]; nn = no[q]; nn = nn if (nn * (ro - np.array([1, 0, 3]))).sum() > 0 else -nn
cr = np.array([3.4, 0, 10.8]); ta = (ro - cr) * np.array([.5, .8, 1]) + np.array([.9, 0, -1.2]); kz = ss((ro[:, 2:] - 6.5) / 6.5); ta = ta / np.linalg.norm(ta, axis=1)[:, None] * (1 - kz) + np.array([-.75, -.55, -.1]) * kz; ta += rg.normal(size=(NH, 3)) * .22 * np.linalg.norm(ta, axis=1)[:, None]; ta -= nn * (ta * nn).sum(1)[:, None]; ta /= np.linalg.norm(ta, axis=1)[:, None] + 1e-9; strands("hair", ro, ta, nn, np.interp(ro[:, 2], [-6, -1, 5, 10], [.35, .55, 1.2, 2.3]) * rg.uniform(.7, 1.2, NH) * np.clip(hairw(ro), .4, 1), .05, .42)
def onh(p): c_, n_, _, _ = bv.find_nearest(V3(p)); n_ = np.array(n_); return np.array(c_), n_ * (1 if n_ @ (np.array(p) - np.array([0, 0, 2])) > 0 else -1)
A_, B_, C_ = [], [], []
for s in (-1, 1):
    for i in range(420): k = rg.random(); p = np.array([-10.2, s * 1.0, 3.75]) * (1 - k) + np.array([-7.4, s * 5.4, 4.05]) * k + np.array([-.6, s * .5, .55 * math.sin(pi * k) + rg.normal(0, .17) * (1.2 - .8 * k)]); c_, n_ = onh(p); d = np.array([.62, s * .75, .28 - .35 * k]) + rg.normal(0, .16, 3); d -= n_ * (d @ n_); A_.append(c_); B_.append(d / np.linalg.norm(d)); C_.append(n_)
strands("brow", np.array(A_), np.array(B_), np.array(C_), rg.uniform(.5, .85, 840), .034, .25); A_, B_, C_ = [], [], []
for s in (-1, 1):
    for up in (1, 0):
        for i in range(70 if up else 40):
            u = -.95 + 1.9 * (i + rg.random() * .6) / (70 if up else 40); w = 1 - u * u; y = 3.1 + 1.42 * u; z = (1.62 + .60 * w ** .8 - .10 * u) if up else (1.52 - .42 * w); x = -7.45 - 1.62 * math.sqrt(max(.05, 1 - ((y - 3.1) / 1.78) ** 2 - ((z - 1.5) / 1.42) ** 2)) + .05; d = np.array([-.9, s * u * .55, .30 if up else -.35]) + rg.normal(0, .07, 3); A_.append((x, s * y, z)); B_.append(d / np.linalg.norm(d)); C_.append((0, 0, 1. if up else -1.))
L_ = np.tile(np.r_[rg.uniform(.65, .95, 70), rg.uniform(.28, .42, 40)], 2); strands("lash", np.array(A_), np.array(B_), np.array(C_), L_, .022, .45, 4)
# ---------- the dots: real rays from the phone to the card plane and on to the face ----------
sp = .0445; xs = np.arange(-1.14, 1.141, sp); zs = np.arange(-1.62, 1.47, sp); G = np.array([(x_, dyn.YC, z_) for z_ in zs for x_ in xs]); FV = []; HT = []; PPv = V3(dyn.PP); bw = [BVHTree.FromPolygons(W(hv).tolist(), hf2.tolist())] + [BVHTree.FromPolygons((ew * np.array([m_, 1, 1])).tolist(), ef.tolist()) for m_ in (1, -1)]; EC = [np.array(o.location) for o in EY]
for g in G:
    d = (V3(g) - PPv).normalized(); best = 1e9
    for b_ in bw: h = b_.ray_cast(PPv, d); best = min(best, h[3]) if h[0] else best
    for c_ in EC:
        oc = dyn.PP - c_; q = oc @ np.array(d); D_ = q * q - (oc @ oc - (1.35 * .15) ** 2)
        if D_ > 0: best = min(best, -q - math.sqrt(D_))
    p = dyn.PP + np.array(d) * (best if best < 50 else 6.); lo_ = np.array([[p[1], -p[0], p[2]]]) / .15; ok = best < 50 and hairw(lo_)[0] < .4 and p[2] > -1.9; HT.append(ok); FV.append(p)
np.savez("dots.npz", G=G, F=np.array(FV), hit=np.array(HT), nj=len(xs)); S_ = dyn.S(np.load("dots.npz")); print("DOTS", len(G), sum(HT), "edges", len(S_.E), "ghost", len(S_.gs), "rays", len(S_.ry))
bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.); ic = np.array([v.co[:] for v in bm.verts]); fi = np.array([[v.index for v in f.verts] for f in bm.faces]); np.save("ico.npy", ic); PFa = np.array(dyn.PF)
def dynm(n, cnt, kv, fc, m): vs = np.zeros((cnt * kv + 2, 3)); vs[-2:] = [[-16, -16, -9], [8, 8, 9]]; mesh(n, vs, (np.arange(cnt)[:, None, None] * kv + fc[None]).reshape(-1, fc.shape[1]).tolist(), m, 180)
gm = glowm("gdot"); dynm("dots", S_.N, 12, fi, gm); dynm("ghost", len(S_.gs), 12, fi, glowm("gghost", "#FFFFFF")); dynm("link", len(S_.gs), 6, PFa, gm); dynm("rays", len(S_.ry), 6, PFa, addv("ray", "#FF2030")); dynm("saved", len(S_.E), 6, PFa, gm); dynm("scan", len(S_.E), 6, PFa, gm)
# ---------- printed photo ----------
CD = emp("cardE", (0, dyn.YC + .035, 0)); pm = bpy.data.materials.new("photo"); pm.use_nodes = True; t = N(pm.node_tree); b = pm.node_tree.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .35; b.inputs["Coat Weight"].default_value = .25
if os.path.exists("photo.jpg"): im = bpy.data.images.load(LOOK_DIR + "/photo.jpg"); im.pack(); mp = t.n("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / 2.35, 1 / 3.24, 1); mp.inputs["Location"].default_value = (.5, .5, 0); t.l.new(t.n("ShaderNodeTexCoord").outputs["Object"], mp.inputs[0]); tx = t.n("ShaderNodeTexImage", image=im); t.l.new(mp.outputs[0], tx.inputs[0]); bwn = t.n("ShaderNodeHueSaturation"); bwn.inputs["Saturation"].default_value = 0.; bwn.inputs["Value"].default_value = .95; t.l.new(tx.outputs[0], bwn.inputs["Color"]); t.l.new(bwn.outputs[0], b.inputs["Base Color"]); t.l.new(bwn.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .6
plate("cardb", rounded(2.56, 3.46, .05), .03, real("paper", "#D8D6D2", .6, "paint", metal=0., wear=0., grime=.1, bump=.2), CD, (0, .012, .0), AX, .006); plate("card", rounded(2.35, 3.24, .01), .006, pm, CD, (0, -.008, .0), AX, 0)
for f in F: t_ = f / FPS; x = dyn.cardx(t_); kf(CD, "location", (x, dyn.YC + .035, .0), f); kf(CD, "rotation_euler", (0, .10 * x / 4.2, -.22 * x / 4.2), f)
# ---------- phone that scans ----------
up = V3((0, -1.4, .1)) - PPv; tl = math.atan2(up.z, -(-up.y)); PH = emp("phone", dyn.PP, None, (tl, 0, 0)); frm = R["steel"]; gl = real("gback", "#0D1018", .22, "paint", metal=.1, wear=0., grime=.2, bump=.05, coat=.6); bez = R["black"]
plate("pbody", rounded(1.06, 2.2, .16), .10, gl, PH, (0, -.03, -1.0), AX, .025); tube("prim", [(x, .0, y - 1.0) for x, y in rounded(1.06, 2.2, .16)], .032, frm, PH, cyc=True); plate("pscr", rounded(1.0, 2.13, .13), .012, emis("pscr", "#2A3550", .5), PH, (0, .06, -1.0), AX, .004)
plate("pcam", rounded(.46, .46, .11), .05, R["dark"], PH, (-.22, -.09, -.24), AX, .012)
for i, (x, z) in enumerate(((-.32, -.14), (-.12, -.14), (-.32, -.34))): disc(f"pl{i}", .085, .03, R["chrome"], PH, (x, -.135, z), AX, hole=.066, n=48, ch=.006); disc(f"pg{i}", .066, .02, bez, PH, (x, -.13, z), AX, n=40, ch=.006)
disc("pfl", .03, .02, emis("pfl", "#FFE8C0", .5), PH, (-.12, -.13, -.34), AX, n=24, ch=.004); box("pbt", (.02, .05, .26), frm, PH, (.56, .0, -.6), bev=.008)
pj = light("pj", dyn.PP, (1., .12, .14), .05); [setattr(pj, "energy", 6 * mj((f / FPS - 3.3) / .5) * (1 - mj((f / FPS - 7.2) / .3))) or pj.keyframe_insert("energy", frame=f) for f in F]
# ---------- match station: big phone, lock, screen ----------
MS = emp("match", (float(dyn.M[0]), 1.5, -.1)); plate("mb", rounded(3.7, 7.5, .5), .26, gl, MS, (0, .12, 0), AX, .05); tube("mr", [(x, 0, y) for x, y in rounded(3.7, 7.5, .5)], .085, frm, MS, cyc=True); sm_ = emis("mscr", "#1A2A48", .25, (.004, .005, .009)); sm_.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .12; plate("ms", rounded(3.52, 7.32, .42), .02, sm_, MS, (0, -.06, 0), AX, .006); tl_ = [emis("tl0", "#DDE8F6", .55), emis("tl1", "#E01A2A", .9), emis("tl2", "#6E88AA", .5), emis("tl3", "#39475C", .6)]; TL = []
OP = lambda t: mj((t - 19.75) / .5) * (1 - mj((t - 20.85) / .3))
for j in range(6):
    for i in range(4): o = plate(f"tl{j}{i}", rounded(.56, .56, .15), .03, tl_[(i * 2 + j * 3 + (i * j) % 3) % 4], MS, (-1.2 + .8 * i, -.09, 2.55 - .86 * j), AX, .01); TL.append((o, .05 * (i + j)))
for f in F:
    t_ = f / FPS; w = OP(t_)
    q = sm_.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]; q.default_value = .25 + .9 * w; q.keyframe_insert("default_value", frame=f)
    for o, d in TL: k = mj((t_ - 19.85 - d) / .4) * (1 - mj((t_ - 20.85) / .3)); kf(o, "scale", (max(k, 1e-4),) * 3, f)
LK = emp("lock", (float(dyn.M[0]), -1.0, -1.95)); lm = real("lkb", "#B5121F", .28, "brushed", metal=.55, wear=.9, bump=.4, coat=.4); plate("lkb", rounded(.98, .78, .14), .34, lm, LK, (0, .17, 0), AX, .045); disc("lkr", .17, .05, R["chrome"], LK, (0, -.02, .03), AX, hole=.10, n=64, ch=.012); kh = emis("kh", "#FF1420", 1.2); disc("lkh", .065, .03, kh, LK, (0, -.03, .05), AX, n=40, ch=.004); box("lks", (.05, .03, .17), kh, LK, (0, -.03, -.05), bev=.008)
for x in (-.40, .40):
    for z in (-.30, .30): disc(f"lkv{x}{z}", .035, .02, R["steel"], LK, (x, -.012, z), AX, n=24, ch=.006)
SH = emp("shk", (0, 0, 0), LK); tube("shackle", [(-.31, .17, .1), (-.31, .17, .50)] + [(-.31 * math.cos(a), .17, .58 + .31 * math.sin(a)) for a in np.linspace(.1, pi - .1, 20)] + [(.31, .17, .50), (.31, .17, .1)], .075, R["chrome"], SH, res=8)
for f in F:
    t_ = f / FPS; u = spring_to(t_ - 19.5, 2.6, .6) if t_ > 19.5 else 0.; u *= 1 - mj((t_ - 20.9) / .35); kf(SH, "location", (0, 0, .34 * u), f); sh_ = .05 * math.sin((t_ - 22.1) * TAU * 3.2) * math.exp(-(t_ - 22.1) * 3.2) * mj((t_ - 22.1) / .1) if t_ > 22.1 else 0.; kf(LK, "rotation_euler", (0, sh_ * 2.2, -.16 + .1 * math.sin(t_ * .9)), f)
    q = kh.node_tree.nodes["Principled BSDF"].inputs; w = mj((t_ - 19.4) / .2) * (1 - mj((t_ - 20.9) / .3)); q["Emission Color"].default_value = (*[a + (b_ - a) * w for a, b_ in zip(lin("#FF1420"), lin("#BFE6FF"))], 1); q["Emission Color"].keyframe_insert("default_value", frame=f)
# ---------- teaser: ear, earbud, sound rings ----------
EB = emp("budE", (0, 0, 0), None, (0, pi / 2, 0)); wht = real("budw", "#D9DCE2", .2, "paint", metal=0., wear=.1, grime=.1, bump=.05, coat=.8); turn("budb", [(0, -.115), (.05, -.112), (.10, -.10), (.135, -.07), (.15, -.02), (.145, .03), (.115, .08), (.07, .11), (.062, .14)], wht, EB, n=64); turn("budt", [(.06, .10), (.10, .11), (.115, .15), (.09, .21), (.05, .235), (.04, .20)], R["rubber"], EB, n=48); turn("budr", [(.0, -.121), (.055, -.120), (.062, -.114), (.062, -.108)], emis("budr", "#FF1420", 1.1), EB, n=64)
o = plate("bstem", rounded(.60, .150, .07), .11, wht, EB, (.33, .035, -.055), (0, 0, 0), .035); disc("bmic", .022, .01, R["black"], EB, (.55, .035, -.112), (pi, 0, 0), n=24, ch=.002); box("bsl", (.16, .022, .01), R["dark"], EB, (.30, .035, -.112), bev=.003)
for f in F: t_ = f / FPS; x = dyn.bud(t_); kf(EB, "location", (x, -.02 - .22 * (1 - mj((t_ - 24.3) / 1.)), -.05), f); kf(EB, "rotation_euler", (.5 * (1 - mj((t_ - 24.3) / 1.)), pi / 2, 0), f)
rm = add("ringm", "#FF2A38", .5, .8, 1.5); RN = []
for i in range(5):
    o = tube(f"ring{i}", [(0, math.cos(a), math.sin(a)) for a in np.linspace(0, TAU, 65)[:-1]], .012, rm, None, cyc=True, res=3); o = o; RN.append(o)
for f in range(int(23.0 * FPS), NF + 1):
    t_ = f / FPS
    for i, o in enumerate(RN): u = ((t_ - 23.) / 1.5 + i / 5) % 1.; s = .16 + .85 * (1 - u) ** .9; o.location = (-1.15 - 1.5 * (1 - u), -.03, -.04); o.scale = (1, s, s); o.keyframe_insert("location", frame=f); o.keyframe_insert("scale", frame=f); kp(o, 2.2 * mj(u / .2) * (1 - mj((u - .8) / .2)) * (1 - mj((t_ - 25.2) / .5)) * mj((t_ - 23.6) / .4), f)
# ---------- eyes look around a little ----------
for f in F:
    t_ = f / FPS; t_ = dyn.w0(t_); gx = -.06 + .16 * mj((t_ - .55) / .12) - .12 * mj((t_ - 1.9) / .12) + .05 * mj((t_ - 5.2) / .15); gz = -.03 - .10 * mj((t_ - 1.9) / .12)
    for o in EY: kf(o, "rotation_euler", (pi / 2 + gz, 0, gx), f)
# ---------- visibility ----------
def hide(ob, seq):
    for o in ob:
        if o.type != "MESH": continue
        for t_, h in seq: o.hide_render = h; o.keyframe_insert("hide_render", frame=int(round(t_ * FPS)))
OB = lambda *n: [bpy.data.objects[x] for x in n]; H_ = OB("head", "earL", "earR", "body", "collar", "hair", "brow", "lash") + EY
hide(H_, [(0, False), (17.45, True), (23.5, False)]); hide(family(CD), [(0, True), (6.4, False), (10.4, True)]); hide(family(PH), [(0, True), (3.15, False), (7.3, True)]); hide(OB("rays"), [(0, True), (3.2, False), (11.9, True)]); hide(OB("ghost", "link"), [(0, True), (9.8, False), (16.4, True)]); hide(OB("saved", "scan"), [(0, True), (17.0, False), (23.7, True)]); hide(family(MS) + family(LK), [(0, True), (16.2, False), (24.3, True)]); hide(family(EB) + RN, [(0, True), (23.7, False), (27.2, True)]); hide(OB("dots"), [(0, False), (23.7, True), (27.2, False)])
# ---------- light and camera ----------
darkroom(.30); c = camera(50, None); colour_render(); fast(7); ee = bpy.context.scene.eevee; ee.bloom_threshold = .9; ee.gtao_distance = .25; ee.use_ssr = False; ee.use_soft_shadows = False
wb = [q for q in bpy.data.worlds["room"].node_tree.nodes if q.type == "BACKGROUND"][0].inputs[1]
def area(n, loc, tg, e, col, sx=.5, sy=4.5):
    l = light(n, loc, col, typ="AREA"); l.shape = "RECTANGLE"; l.size = sx; l.size_y = sy; l.energy = e; bpy.data.objects[n].rotation_euler = (V3(tg) - V3(loc)).to_track_quat("-Z", "Y").to_euler(); return l
CO = (1., .90, .80); HL = [area("h1", (-3.6, -4.6, 3.2), (0, -1, 0), 150, CO, 1., 3.), area("h2", (3.8, 1.4, 1.9), (0, -.4, .2), 190, (.42, .66, 1.), .6, 4.), area("h3", (2.9, -3.8, -2.2), (0, -1, 0), 22, (1., .25, .22), 1., 1.), area("h4", (-3.6, 2.2, 1.6), (0, 0, .2), 110, (.5, .72, 1.), .5, 3.)]; HL[0].use_shadow = True; HE = [l.energy for l in HL]
for n in ("stripL", "stripR", "kick"): HL.append(bpy.data.lights[n]); HE.append(bpy.data.lights[n].energy)
for f in F:
    k = dyn.room(f / FPS); k = k if f / FPS < 17.2 or f / FPS > 23.2 else max(k, .8)
    for l, e in zip(HL, HE): l.energy = e * k; l.keyframe_insert("energy", frame=f)
    wb.default_value = .25 + .75 * k; wb.keyframe_insert("default_value", frame=f)
Mx = float(dyn.M[0]); area("m1", (Mx - 3.5, -6, 3), (Mx, -.5, -.5), 150, (.9, .95, 1.), 1., 3.); area("m2", (Mx + 3.8, -3, .5), (Mx, -.5, -1.), 110, (1., .5, .42), .6, 3.)
q0 = (V3((.60, -6.65, .30)), V3((0, -1.2, .30)), 50); Q_ = V3((Mx, 0, 0))
CK = [(0, *q0), (1.6, V3((.05, -6.05, .30)), V3((0, -1.2, .33)), 50), (2.9, V3((-.1, -6.25, .35)), V3((0, -1.25, .34)), 50), (4.5, V3((2.0, -14.4, .5)), V3((.0, -4.0, -.85)), 50), (6.0, V3((1.75, -13.9, .6)), V3((.0, -3.8, -.80)), 50), (7.3, V3((.9, -9.5, .45)), V3((0, -2.3, .22)), 50), (9.1, V3((.55, -9.1, .5)), V3((0, -2.3, .22)), 50), (10.8, V3((-1.9, -7.7, .75)), V3((0, -1.6, .30)), 50), (12.6, V3((-2.9, -6.7, .7)), V3((0, -1.5, .28)), 50), (14.4, V3((-5.1, -4.9, .55)), V3((-.1, -1.45, .22)), 50), (15.9, V3((-5.5, -4.5, .5)), V3((-.15, -1.45, .22)), 50), (17.7, Q_ + V3((.9, -9.65, .7)), Q_ + V3((0, 0, 0.52)), 50), (19.2, Q_ + V3((.3, -9.35, .55)), Q_ + V3((0, 0, 0.50)), 50), (20.8, Q_ + V3((-.5, -9.15, .4)), Q_ + V3((0, 0, 0.50)), 50), (23.3, Q_ + V3((.2, -8.95, .5)), Q_ + V3((0, 0, 0.52)), 50), (24.3, V3((-5.7, -2.0, .35)), V3((-1.0, -.06, .22)), 50), (26.2, V3((-5.3, -2.1, .3)), V3((-1.0, -.1, .2)), 50), (TOTAL, *q0)]
path_cam(c, CK, FPS, TOTAL, soft=.15); run(TOTAL); linear(); sc = bpy.context.scene; sc.render.fps = FPS; sc.frame_start = 0; sc.frame_end = NF - 1
for a in bpy.data.actions:
    for fc_ in a.fcurves:
        if fc_.data_path == "hide_render":
            for k_ in fc_.keyframe_points: k_.interpolation = "CONSTANT"
bpy.ops.wm.save_as_mainfile(filepath=LOOK_DIR + "/film.blend"); print("SAVED", len(bpy.data.objects), sum(len(o.data.vertices) for o in bpy.data.objects if o.type == "MESH"))
