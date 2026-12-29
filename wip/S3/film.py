import bpy, sys, os, json, math, random
sys.path.insert(0, "/home/claude/mata"); import shade, numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True); LOOK_DIR = "/home/claude/mata"
for q in ("look.py", "motion.py", "mech.py"): exec(open(LOOK_DIR + "/" + q).read())
M = init(); random.seed(4); FPS = 30; TOTAL = 28.4; N_ = int(TOTAL * FPS); F = range(-1, N_ + 1); mj = minjerk; g = random.Random(11)
RD = pal("red"); WH = pal("white"); BK = pal("black", .36); SV = pal("silver", .2, 1., 0.); GD = pal("gold", .26, .35); IC = pal("ice", .25, .2)
def base(m): return m.node_tree.nodes["Principled BSDF"]
def unl(m, col=None, e=None):
    b = base(m)
    for k in ("Emission Strength", "Emission Color"):
        for l in list(b.inputs[k].links): m.node_tree.links.remove(l)
    if col: b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = e
    return b
def vis(objs, spans):
    for o in objs:
        o.hide_render = True; o.keyframe_insert("hide_render", frame=-2)
        for a, b in spans: o.hide_render = False; o.keyframe_insert("hide_render", frame=round(a * FPS)); o.hide_render = True; o.keyframe_insert("hide_render", frame=round(b * FPS))
def anim(sock, keys):
    for f in F:
        t = f / FPS; v = keys[0][1]
        for (a, p), (b, q) in zip(keys, keys[1:]):
            if t >= a: v = p + (q - p) * mj((t - a) / (b - a))
        sock.default_value = v; sock.keyframe_insert("default_value", frame=f)
def addmat(name, col, lo, hi, pw=2.5, gloss=0., extra=None):                 # additive glass: background + light, needs no sorting
    m = bpy.data.materials.new(name); m.use_nodes = True; t = N(m.node_tree); m.node_tree.nodes.clear(); m.blend_method = "BLEND"; m.shadow_method = "NONE"; m.show_transparent_back = True
    lw = t.n("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .5; e = t.n("ShaderNodeEmission"); e.inputs[0].default_value = (*lin(col), 1); st = t.m("ADD", lo, t.m("MULTIPLY", t.m("POWER", lw.outputs["Facing"], pw), hi)); k = t.n("ShaderNodeValue", name="k"); k.outputs[0].default_value = 1.; st = t.m("MULTIPLY", st, k.outputs[0])
    if extra: st = t.m("MULTIPLY", st, extra(t))
    t.l.new(st, e.inputs[1]); tr = t.n("ShaderNodeBsdfTransparent"); a = t.n("ShaderNodeAddShader"); t.l.new(tr.outputs[0], a.inputs[0]); t.l.new(e.outputs[0], a.inputs[1])
    if gloss: gl = t.n("ShaderNodeBsdfGlossy"); gl.inputs[0].default_value = (gloss,) * 3 + (1,); gl.inputs[1].default_value = .04; a2 = t.n("ShaderNodeAddShader"); t.l.new(a.outputs[0], a2.inputs[0]); t.l.new(gl.outputs[0], a2.inputs[1]); a = a2
    o = t.n("ShaderNodeOutputMaterial"); t.l.new(a.outputs[0], o.inputs[0]); return m
def join(objs, name):
    bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in objs]; bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join(); objs[0].name = name; return objs[0]
# ---------- hierarchy: G (turn) > E (gaze, optical axis = +z) > parts ----------
Z0 = 1.75; G = emp("G", (0, 0, Z0)); E = emp("E", (0, 0, 0), G); FULL = emp("FULL", (0, 0, 0), E); A = emp("A", (0, 0, 0), E); B = emp("B", (0, 0, 0), E); KA, KB = (90, 270), (-90, 90)
arc = lambda R, a, b, st=5: [(R * math.sin(math.radians(q)), -R * math.cos(math.radians(q))) for q in [a + (b - a) * i / max(1, round(abs(b - a) / st)) for i in range(round(abs(b - a) / st) + 1)]]
scl = surface("scl", "#D9CDC2", .30, 0., grain=.45, coat=.7); sE = surface("sclE", "#F6E2D2", .35, 0., grain=.1); sC = surface("sclC", "#E8D8CC", .45, 0., grain=.2); SC = (scl, sE, sC); CH = (surface("cho", "#5A0A10", .5, 0.),) * 3
ret = surface("ret", "#7E3010", .55, 0., grain=.6, spec=.12); rb = unl(ret); rt = N(ret.node_tree); tc = rt.n("ShaderNodeTexCoord").outputs["Object"]; sp3 = rt.n("ShaderNodeSeparateXYZ"); rt.l.new(tc, sp3.inputs[0]); lit = rt.n("ShaderNodeValue", name="lit").outputs[0]
RC = (ret, surface("retE", "#FFB46A", .4, 0., grain=.1), surface("retC", "#E88A3C", .5, 0., grain=.1))
dN = rt.n("ShaderNodeVectorMath", operation="NORMALIZE"); sb_ = rt.n("ShaderNodeVectorMath", operation="SUBTRACT"); rt.l.new(tc, sb_.inputs[0]); sb_.inputs[1].default_value = (0, 0, .8); rt.l.new(sb_.outputs[0], dN.inputs[0]); s2 = rt.n("ShaderNodeSeparateXYZ"); rt.l.new(dN.outputs[0], s2.inputs[0]); patch = rt.rng(s2.outputs[2], -math.cos(math.radians(25.5)), -math.cos(math.radians(27.2)), 1., 0.)
rt.l.new(rt.m("ADD", .04, rt.m("MULTIPLY", rt.m("MULTIPLY", patch, lit), .52)), rb.inputs["Emission Strength"]); rb.inputs["Emission Color"].default_value = (1., .47, .13, 1)
def shell(kind, par, keep):
    f = (lambda n, p, m: cutturn(n + kind, p, m, par, keep=keep)) if keep else (lambda n, p, m: turn(n + kind, p, m[0], par, n=160))
    o = [f("sc", arc(1.5, 0, 154) + (arc(1.43, 154, 0) if keep else []), SC)]
    if keep: o += [f("ch", arc(1.43, 0, 150) + arc(1.395, 150, 0), CH), f("re", arc(1.395, 0, 118) + arc(1.335, 118, 0), RC)]; o += [f("cb", [(1.06, .70), (1.20, .72), (1.02, 1.03), (.78, 1.10), (.76, 1.02), (.92, .90)], (surface("cb" + kind, "#7A1016", .5, 0.),) * 3)]
    return o
fsc = shell("F", FULL, None); hA = shell("A", A, KA); hB = shell("B", B, KB)
# iris: radial fibres, dark limbal ring
im_ = bpy.data.materials.new("iris"); im_.use_nodes = True; I = N(im_.node_tree); ib = base(im_); tc = I.n("ShaderNodeTexCoord").outputs["Object"]; s_ = I.n("ShaderNodeSeparateXYZ"); I.l.new(tc, s_.inputs[0]); x, y = s_.outputs[0], s_.outputs[1]; r_ = I.m("SQRT", I.m("ADD", I.m("MULTIPLY", x, x), I.m("MULTIPLY", y, y))); cb = I.n("ShaderNodeCombineXYZ"); I.l.new(I.m("DIVIDE", x, r_), cb.inputs[0]); I.l.new(I.m("DIVIDE", y, r_), cb.inputs[1]); I.l.new(I.m("MULTIPLY", r_, .55), cb.inputs[2])
n1 = I.n("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 15; n1.inputs["Detail"].default_value = 5; I.l.new(cb.outputs[0], n1.inputs["Vector"]); n2 = I.n("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 5; I.l.new(cb.outputs[0], n2.inputs["Vector"])
fib = I.rng(n1.outputs[0], .36, .64); col = I.mix(fib, lin("#4A1C06"), lin("#E8921E")); col = I.mix(I.m("MULTIPLY", I.rng(r_, .40, .27), I.rng(n2.outputs[0], .3, .6)), col, lin("#FFD070")); col = I.mix(I.rng(r_, .56, .68), col, lin("#120402")); col = I.mix(I.rng(r_, .30, .265), col, lin("#1A0702")); I.l.new(col, ib.inputs["Base Color"]); ib.inputs["Roughness"].default_value = .5; I.l.new(col, ib.inputs["Emission Color"]); ib.inputs["Emission Strength"].default_value = .22
bp = I.n("ShaderNodeBump"); bp.inputs["Strength"].default_value = .7; bp.inputs["Distance"].default_value = .03; I.l.new(fib, bp.inputs["Height"]); I.l.new(bp.outputs[0], ib.inputs["Normal"])
ip = [(.26, 1.20), (.27, 1.25), (.45, 1.245), (.72, 1.18), (.72, 1.13), (.45, 1.19)]; irC = surface("irC", "#B5651A", .5, 0.)
turn("irF", ip + ip[:1], im_, FULL, n=200); cutturn("irA", ip, (im_, im_, irC), A, keep=KA); cutturn("irB", ip, (im_, im_, irC), B, keep=KB)
blk = bpy.data.materials.new("pupil"); blk.use_nodes = True; base(blk).inputs["Base Color"].default_value = (.001, .001, .002, 1); base(blk).inputs["Roughness"].default_value = .6; base(blk).inputs["Specular IOR Level"].default_value = 0; disc("pup", .74, .01, blk, FULL, (0, 0, 1.10), n=64)
# cornea, lens, gel
def cap(r0, z0, z1, n=14): h = z1 - z0; R = (r0 * r0 + h * h) / (2 * h); a = math.asin(r0 / R); return [(R * math.sin(a * i / n), z1 - R + R * math.cos(a * i / n)) for i in range(n + 1)]
co = cap(.665, 1.345, 1.64); ci = cap(.62, 1.345, 1.585); cg = addmat("cor", "#BFE4FF", .010, .30, 3., gloss=.16); cs = addmat("corS", "#BFE4FF", .30, .3)
turn("coF", co, cg, FULL, n=128); cutturn("coA", co + ci[::-1], (cg, cg, cs), A, keep=KA); cutturn("coB", co + ci[::-1], (cg, cg, cs), B, keep=KB)
lf = cap(.52, .90, 1.10); lb = [(r, .90 - (z - .90) * 1.35) for r, z in lf]; lg = addmat("lens", "#A8DCFF", .05, .55, 2., gloss=.10); lc = addmat("lensC", "#A8DCFF", .17, .1); cutturn("lsA", lf + lb[::-1][:-1], (lg, lg, lc), A, keep=KA, small=.001)
gg = addmat("gel", "#3FA8E8", .006, .10, 2.2); gc = addmat("gelC", "#3FA8E8", .040, .0)
gp = arc(1.33, 0, 118) + [(1.02, .80), (.80, .92), (.55, .86)] + [(r, z - .03) for r, z in lb[::-1][1:]]; gel = cutturn("gel", gp, (gg, gg, gc), A, keep=KA, small=.001)
zon = []
for i in range(34): a = math.radians(92 + 176 * i / 33); c, s = math.cos(a), math.sin(a); zon.append(tube(f"z{i}", [(.80 * c, .80 * s, 1.03), (.515 * c, .515 * s, .92)], .0055, WH[0], A, res=1))
join(zon, "zon")
# sclera veins + retina vessels + nerve + muscles
def walk(R, p, d, n, st, r0, fork, wig, out, x=None):
    p = Vector(p).normalized() * R; pts = [p.copy()]
    for i in range(n):
        up = p.normalized(); d = (d - up * d.dot(up)).normalized(); d = (d + up.cross(d) * g.gauss(0, wig)).normalized(); p = (p + d * st).normalized() * R
        if x is not None and p.x > x: p.x = x; p = p.normalized() * R
        pts.append(p.copy())
        if g.random() < fork and i > 2 and r0 > .0045: walk(R, p, (d + up.cross(d) * g.choice((-.8, .8))), int((n - i) * .8), st, r0 * .66, fork, wig, out, x)
    out.append((pts, r0))
def vess(name, L, m, par): return join([tube(f"{name}{i}", p, r, m, par, res=1) for i, (p, r) in enumerate(L)], name)
vm = surface("vein", "#A3141A", .35, 0., grain=.1); L = []
for i in range(22): a = TAU * (i + g.random() * .7) / 22; walk(1.502, (math.cos(a), math.sin(a), g.uniform(.05, .35)), Vector((0, 0, 1)) + Vector((g.uniform(-.4, .4), g.uniform(-.4, .4), 0)), g.randint(7, 11), .075, .0085, .16, .32, L)
vF = vess("vF", L, vm, FULL)
L2 = []; ND = Vector((-.10, -.42, -1)).normalized()
for i, a in enumerate((0.3, 1.1, 2.0, 2.9, 3.7, 4.6, 5.5)): t1 = ND.orthogonal().normalized(); t2 = ND.cross(t1); walk(1.332, ND, t1 * math.cos(a) + t2 * math.sin(a), 20, .085, .011, .15, .20, L2, -.03)
rv = surface("rv", "#8E2408", .6, 0., grain=.1, spec=.1); vess("rvA", L2, rv, A)
disc("od", .15, .02, surface("od", "#FFD9A0", .5, 0.), A, tuple(ND * 1.335), tuple((-ND).to_track_quat("Z", "Y").to_euler()), n=48)
nq = ND.to_track_quat("Z", "Y").to_euler(); nv = emp("nv", tuple(ND * 1.42), A, tuple(nq)); turn("ns", [(.30, 0), (.25, .10), (.225, .30), (.215, 1.5), (0, 1.5)], WH[0], nv, n=64); [turn(f"nf{i}", [(0, 0), (.045, 0), (.045, 1.62), (0, 1.62)], GD[0], nv, (.12 * math.cos(TAU * i / 7), .12 * math.sin(TAU * i / 7), 0), n=16) for i in range(7)]
mu = surface("mus", "#8E1118", .45, 0., brush=.9, grain=.5, coat=.5, brush_axis=0); ten = surface("ten", "#E9D9CC", .4, 0., brush=.5, grain=.2)
def strap(nm, sy, m, a0, a1, tail):                                         # eye muscle: hugs the ball, then runs back
    P = [(1.535 * math.sin(math.radians(q)), -1.535 * math.cos(math.radians(q))) for q in range(a0, a1, -5)]; dy, dz = P[-1][0] - P[-2][0], P[-1][1] - P[-2][1]
    for i in range(tail): P.append((P[-1][0] + dy * (.9 ** i), P[-1][1] - .13))
    vs, fs = [], []; n = len(P)
    for i, (yy, zz) in enumerate(P):
        w = .20 + .10 * math.sin(math.pi * i / (n - 1)); h = .02 + .075 * math.sin(math.pi * min(1, i / (n - 1) + .08)) ** .8
        for j in range(12): an = TAU * j / 12; vs.append((-.30 + w * math.cos(an), sy * (yy + h * (math.sin(an) + .75)), zz))
    fs = [(i * 12 + j, i * 12 + (j + 1) % 12, (i + 1) * 12 + (j + 1) % 12, (i + 1) * 12 + j) for i in range(n - 1) for j in range(12)] + [tuple(range(12))[::-1], tuple((n - 1) * 12 + j for j in range(12))]
    me = bpy.data.meshes.new(nm); me.from_pydata(vs, [], fs); o = _add(nm, me, m, A, (0, 0, 0), (0, 0, 0), 60); import bmesh; b = bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free(); return o
for sy in (1, -1): strap(f"mu{sy}", sy, mu, 112, 45, 6); strap(f"tn{sy}", sy, ten, 128, 108, 0)
# ---------- floaters in the gel ----------
fm = surface("flo", "#E01420", .25, 0., grain=.1, coat=.8); unl(fm, (1., .035, .04), .75)
FV = emp("FV", (0, 0, .8), E); FL = []
def ball(n, r, m, p, loc): return turn(n, [(r * math.sin(math.pi * j / 10), -r * math.cos(math.pi * j / 10)) for j in range(11)], m, p, loc, n=14)
for k in range(shade.NS):
    c = shade.S[k].mean(0); q = shade.S[k] - c; r = .021 * (shade.SZ[k] / .3) ** .5; o = tube(f"f{k}", [tuple(v) for v in q], r, fm, FV, tuple(c), res=3); o = join([o] + [ball(f"fb{k}{i}", r * g.uniform(1.5, 2.3), fm, FV, tuple(shade.S[k][i])) for i in (4, 15, 23, 38, 47, 58)], f"flo{k}"); FL.append(o)
AP = [5.2, 6.35, 6.75, 7.1]
for k, o in enumerate(FL):
    for f in range(int(4.0 * FPS), N_ + 1): t = f / FPS; s = spring_to(t - AP[k], 1.5, .8) if t < 20 else 1; kf(o, "scale", (max(1e-4, s),) * 3, f)
for f in F: d, w = shade.rot(f / FPS); kf(FV, "rotation_euler", (d, w, 0), f)
# fine gel fibres that pull together into the clumps (shape key)
wf = addmat("fibre", "#CFEFFF", .22, .25); vs, vt, fs = [], [], []; rg = np.random.default_rng(3)
for i in range(150):
    k = i % shade.NS; c = shade.S[k][rg.integers(8, 56)] + shade.NP
    while True:
        p = rg.uniform(-1.2, 1.2, 3); p[0] = -abs(p[0]) * .55 - .04
        if np.linalg.norm(p) < 1.12 and p[2] < .55: break
    d = rg.normal(size=3) * (.3, 1, 1); d /= np.linalg.norm(d); ln = rg.uniform(.12, .26); ph = rg.uniform(0, 6.28); u = np.linspace(-1, 1, 12); q = p + u[:, None] * ln * d + .035 * np.sin(4 * u + ph)[:, None] * np.cross(d, [1, 0, .2]); q2 = c + (q - p) * .22; b0 = len(vs)
    q[:, 0] = np.minimum(q[:, 0], -.02)
    for a_, tgt in ((q, vs), (q2, vt)):
        for j in range(12):
            for h in range(3): an = TAU * h / 3; tgt.append(tuple(a_[j] + .0055 * (np.array([0, math.cos(an), math.sin(an)]) if abs(d[0]) > .7 else math.cos(an) * np.array([1, 0, 0]) + math.sin(an) * np.cross(d, [1, 0, 0]))))
    fs += [(b0 + j * 3 + h, b0 + j * 3 + (h + 1) % 3, b0 + (j + 1) * 3 + (h + 1) % 3, b0 + (j + 1) * 3 + h) for j in range(11) for h in range(3)]
me = bpy.data.meshes.new("fib"); me.from_pydata(vs, [], fs); fibo = _add("fib", me, wf, A, (0, 0, 0), (0, 0, 0)); fibo.shape_key_add(name="Basis"); sk = fibo.shape_key_add(name="c"); sk.data.foreach_set("co", np.array(vt, np.float32).ravel())
for f in F: t = f / FPS; sk.value = mj((t - 5.95) / 1.6); sk.keyframe_insert("value", frame=f)
anim(wf.node_tree.nodes["k"].outputs[0], [(-1, 0), (4.3, 0), (5.2, 1.), (7.0, 1.), (8.0, 0)])
# shadows + curtains (rewritten for each frame by r.py)
def strip(nm, m, loc):
    n = shade.K; me = bpy.data.meshes.new(nm); me.from_pydata([(0, 0, 0)] * (2 * n * shade.NS), [], [(b + 2 * i, b + 2 * i + 1, b + 2 * i + 3, b + 2 * i + 2) for k in range(shade.NS) for b in [2 * n * k] for i in range(n - 1)]); return _add(nm, me, m, A, loc, (0, 0, 0))
def dark(nm, col, al):
    m = bpy.data.materials.new(nm); m.use_nodes = True; t = N(m.node_tree); m.node_tree.nodes.clear(); m.blend_method = "BLEND"; m.shadow_method = "NONE"; m.show_transparent_back = True; e = t.n("ShaderNodeEmission"); e.inputs[0].default_value = (*lin(col), 1); e.inputs[1].default_value = 1; tr = t.n("ShaderNodeBsdfTransparent"); mx = t.n("ShaderNodeMixShader"); k = t.n("ShaderNodeValue", name="k"); k.outputs[0].default_value = al; t.l.new(k.outputs[0], mx.inputs[0]); t.l.new(tr.outputs[0], mx.inputs[1]); t.l.new(e.outputs[0], mx.inputs[2]); o = t.n("ShaderNodeOutputMaterial"); t.l.new(mx.outputs[0], o.inputs[0]); return m
sm = dark("shad", "#0A0102", .93); cm = dark("curt", "#2A0306", .4); strip("SHADOW", sm, (0, 0, 0)); strip("CURTAIN", cm, (.9, 0, 0))
LT = [(-1, 0), (8.0, 0), (9.1, 1), (19.4, 1), (20.4, .35), (23.6, .35), (24.2, 0)]; anim(ret.node_tree.nodes["lit"].outputs[0], LT)
anim(sm.node_tree.nodes["k"].outputs[0], [(-1, 0), (9.2, 0), (10.6, .93), (19.4, .93), (20.4, .6), (23.6, .6), (24.1, 0)]); anim(cm.node_tree.nodes["k"].outputs[0], [(-1, 0), (9.0, 0), (10.4, .40), (12.0, .40), (13.0, .12), (14.8, .22), (19.0, .22), (19.8, 0)])
# ---------- light: straight rays through the nodal point ----------
def rays(t):
    tc = t.n("ShaderNodeTexCoord").outputs["Object"]; ln = t.n("ShaderNodeVectorMath", operation="LENGTH"); t.l.new(tc, ln.inputs[0]); nn = t.n("ShaderNodeVectorMath", operation="NORMALIZE"); t.l.new(tc, nn.inputs[0]); nz = t.n("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 9; t.l.new(nn.outputs[0], nz.inputs["Vector"]); tv = t.n("ShaderNodeValue", name="tv")
    w = t.m("ADD", .82, t.m("MULTIPLY", t.m("SINE", t.m("ADD", t.m("MULTIPLY", ln.outputs["Value"], t.n("ShaderNodeValue", name="dir").outputs[0]), tv.outputs[0])), .16)); return t.m("MULTIPLY", t.m("MULTIPLY", t.m("ADD", .55, t.rng(nz.outputs[0], .35, .65)), w), t.rng(ln.outputs["Value"], .9 if True else 0, 3.0, 1., .0))
def cone(nm, sgn, par, L):
    a = math.radians(27); m = addmat(nm, "#FFD9A0", .15, .0, extra=rays); m.node_tree.nodes["dir"].outputs[0].default_value = 7. * sgn; z = lambda r, q: (r * math.sin(q), sgn * r * math.cos(q))
    if sgn > 0: pr = [(0, .02), z(.02, a)] + [z(L, a * (1 - i / 8)) for i in range(9)]
    else: pr = [(0, -.02), z(.02, a)] + [(1.33 * math.sin(q), -1.33 * math.cos(q) - .8) for q in [math.radians(45.9) * (1 - i / 10) for i in range(11)]]
    o = cutturn(nm, pr, (m,) * 3, par, (0, 0, .8), keep=KA, small=.001); anim(m.node_tree.nodes["k"].outputs[0], LT if sgn < 0 else [(a_ - (.35 if 7 < a_ < 9 else 0), b) for a_, b in LT])
    s = m.node_tree.nodes["tv"].outputs[0]; s.default_value = 0; s.keyframe_insert("default_value", frame=0); s.default_value = (-1 if sgn < 0 else 1) * 6.5 * TOTAL; s.keyframe_insert("default_value", frame=N_); return o
cone("cin", -1, A, 0); cone("cout", 1, A, 3.0)
# in: brightness must stay high at the retina
for nd in bpy.data.materials["cin"].node_tree.nodes:
    if nd.type == "MAP_RANGE" and abs(nd.inputs[2].default_value - 3.0) < 1e-3: nd.inputs[2].default_value = 9.
# ---------- warning: many new specks + a flash at the edge of the retina ----------
for i in range(70):
    while True:
        p = Vector((-abs(g.gauss(0, .30)) - .05, g.uniform(-1.05, 1.05), g.uniform(-1.05, .45)))
        if p.length < 1.15: break
    o = ball(f"sp{i}", g.uniform(.018, .042), fm, FV, tuple(p - Vector((0, 0, .8)))); a = 20.25 + 1.9 * g.random() ** 1.3
    for f in range(int(20 * FPS), N_ + 1): kf(o, "scale", (max(1e-4, mj((f / FPS - a) / .45)),) * 3, f)
    vis([o], [(20.1, 25.2)])
fl_m = bpy.data.materials.new("flash"); fl_m.use_nodes = True; fbs = base(fl_m); fbs.inputs["Base Color"].default_value = (0, 0, 0, 1); fbs.inputs["Emission Color"].default_value = (.04, .30, 1, 1); fbs.inputs["Emission Strength"].default_value = 0
arcs = [tube(f"fa{j}", [((1.30 - .02 * j) * math.sin(math.radians(q)) * -math.sin(math.radians(s)), (1.30 - .02 * j) * math.sin(math.radians(q)) * math.cos(math.radians(s)), -(1.30 - .02 * j) * math.cos(math.radians(q))) for i in range(25) for s in [3 + (44 - 8 * j) * i / 24] for q in [q0]], .016, fl_m, A, res=2) for j, q0 in enumerate((86, 76, 66))]
FK = [(-1, 0), (21.45, 0), (21.75, 2.6), (22.15, .3), (22.5, 2.2), (23.1, 0)]; anim(fbs.inputs["Emission Strength"], FK); vis(arcs, [(21.4, 23.2)])
pl = bpy.data.lights.new("fl", "POINT"); pl.color = (.35, .7, 1); pl.shadow_soft_size = .3; pl.use_shadow = False; po = bpy.data.objects.new("fl", pl); bpy.context.scene.collection.objects.link(po); po.parent = A; po.location = (.35, .75, -.1)
for t, v in FK: pl.energy = v * 14; pl.keyframe_insert("energy", frame=t * FPS)
# ---------- eyelids with lashes ----------
sk_ = surface("skin", "#B26E4E", .5, 0., grain=.6, coat=.05); nb = [n for n in sk_.node_tree.nodes if n.type == "BUMP"][0]; nb.inputs["Strength"].default_value = .45; nb.inputs["Distance"].default_value = .012; LR = 1.67
def lid(nm, up):
    e = emp(nm, (0, 0, 0), G); nu, nv, sw = 72, 46, math.radians(100 if up else 88); vs = []; R0, R1 = LR, LR + .13; prof = []
    for j in range(nv + 1): w = sw * j / nv; prof.append((w, R1 - .055 * math.exp(-((w - .40) / .05) ** 2) * (1 if up else .45) + .035 * math.exp(-((w - .22) / .14) ** 2) - .05 * math.exp(-w / .035)))
    prof = [(w, R0) for w in (sw, sw * .5, .05)] + [(-.012, R0 + .03), (-.016, R0 + .06)] + prof; k = len(prof)
    for i in range(nu + 1):
        u = math.radians(-88 + 176 * i / nu)
        for w, r in prof: s = 1 if up else -1; vs.append((r * math.sin(u), -r * math.cos(u) * math.cos(w), s * r * math.cos(u) * math.sin(w)))
    me = bpy.data.meshes.new(nm); me.from_pydata(vs, [], [(i * k + j, (i + 1) * k + j, (i + 1) * k + (j + 1) % k, i * k + (j + 1) % k) for i in range(nu) for j in range(k)]); o = _add(nm + "m", me, sk_, e, (0, 0, 0), (0, 0, 0), 70); import bmesh; b = bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free()
    la = []; n = 46 if up else 30
    for i in range(n):
        u = math.radians(-66 + 132 * (i + g.uniform(-.25, .25)) / (n - 1)); s = 1 if up else -1; ln = (.40 if up else .20) * g.uniform(.8, 1.1) * (.7 + .3 * math.cos(u)); p = Vector((math.sin(u), -math.cos(u), 0)) * (LR + .085); out = Vector((math.sin(u) * 1.25, -math.cos(u), 0)).normalized(); c = bpy.data.curves.new("l", "CURVE"); c.dimensions = "3D"; sp_ = c.splines.new("POLY"); sp_.points.add(8)
        for j in range(9): v = j / 8; q = p + out * ln * math.sin(v * 1.35) + Vector((g.uniform(-.01, .01), 0, s * ln * (.80 * v ** 2.2 - .62 * v))); sp_.points[j].co = (*q, 1); sp_.points[j].radius = 1 - .88 * v
        c.bevel_depth = .013 if up else .009; c.bevel_resolution = 2; t = bpy.data.objects.new("t", c); bpy.context.scene.collection.objects.link(t); bpy.context.view_layer.update(); mm = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(t); la.append(_add(f"{nm}l{i}", mm, BK[0], e, (0, 0, 0), (0, 0, 0), 60))
    join(la, nm + "lash"); return e
UP, LO = lid("up", True), lid("lo", False)
def closed(t): return mj((t - 3.05) / .42) if t < 10 else 1 - mj((t - 27.25) / .55)
def gone(t): return mj((t - 3.95) / 1.15) - mj((t - 24.0) / 1.15)
GZ = [(-.05, .30, -.18), (.42, .30, -.18), (.80, -.34, .16), (1.30, -.34, .16), (1.72, .26, .24), (2.15, .26, .24), (2.75, 0, 0)]     # gaze x, z in units of the thread position
TH = [(-.30, .72, -.62), (0.02, .64, -.68), (.40, .50, -.62), (.86, -.62, .42), (1.22, -.56, .56), (1.72, .58, .70), (2.10, .48, .78), (2.62, .10, .10), (3.10, 0, 0)]
def key(K, t):
    if t <= K[0][0]: return K[0][1:]
    for a, b in zip(K, K[1:]):
        if t < b[0]: u = mj((t - a[0]) / (b[0] - a[0])); return tuple(p + (q - p) * u for p, q in zip(a[1:], b[1:]))
    return K[-1][1:]
for f in F:
    t = f / FPS; c = closed(t); e = gone(t); tt = t if t < 20 else t - TOTAL
    gx, gz = key(GZ, tt); m = 1 - c
    if t > 20: gx, gz = GZ[0][1] * mj((t - 27.3) / .6), GZ[0][2] * mj((t - 27.3) / .6)
    turn_ = mj((t - 4.0) / 1.45) - mj((t - 23.95) / 1.25); kf(G, "rotation_euler", (0, 0, -math.pi / 2 * turn_), f); kf(G, "location", (.18 * turn_, 0, Z0 + .03 * math.sin(TAU * t / TOTAL * 3)), f)
    kf(E, "rotation_euler", (math.radians(90 + shade.pitch(t)) - gz * .62, 0, gx * .62), f)
    ga = 5.6 * e; wu = math.radians(33 + 12 * gz * (1 - c)) * (1 - c) - math.radians(9) * c; wl = math.radians(29 - 8 * gz * (1 - c)) * (1 - c) + math.radians(9) * c
    # lids belong to the front view, so undo the turn of G
    for o, s, w in ((UP, 1, wu), (LO, -1, wl)): kf(o, "rotation_euler", (-w * s, 0, math.pi / 2 * turn_ * .9), f); kf(o, "location", (0, -.6 * math.sin(math.pi * min(1, e)), ga * s), f)
    h = mj((t - 4.35) / 1.2) - mj((t - 23.9) / 1.0); kf(B, "location", (6.5 * h, 1.2 * h, 0), f)
vis([o for e in (UP, LO) for o in family(e) if o.type == "MESH"], [(-.05, 5.15), (23.95, TOTAL + 1)])
SW0, SW1 = 3.55, 25.25; vis([o for o in family(FULL) if o.type == "MESH"], [(-.05, SW0), (SW1, TOTAL + 1)]); vis([o for r in (A, FV) for o in family(r) if o.type == "MESH" and not o.name.startswith(("sp", "fa"))], [(SW0, SW1)]); vis([o for o in family(B) if o.type == "MESH"], [(SW0, 5.6), (23.85, SW1)])
# ---------- the thread in front of the eye (what you see) ----------
HT = emp("HT"); cu = lambda k, s: [(c[0] * s, .16 * s * math.sin(5 * i / 63 + k), c[1] * s) for i, c in enumerate(shade.curl(k))]
q = cu(0, .82); hero = tube("hero", q, .034, fm, HT, res=5); join([hero] + [ball(f"hb{i}", g.uniform(.044, .062), fm, HT, q[i]) for i in (3, 9, 18, 27, 36, 44, 52, 60)], "HERO")
q = cu(1, .52); H2 = emp("H2"); hero2 = tube("hero2", q, .024, fm, H2, res=4); join([hero2] + [ball(f"hc{i}", .036, fm, H2, q[i]) for i in (6, 17, 29, 44, 57)], "HERO2")
for f in F:
    t = f / FPS; tt = t if t < 20 else t - TOTAL; x, z = key(TH, tt); d = mj((tt - 2.10) / 1.0) if t < 20 else 1 - mj((t - 27.45) / .75); y = -2.55 + (2.55 - 1.10) * d; s = 1 - .82 * d
    if t > 20: x, z = TH[0][1] * (1 - d), TH[0][2] * (1 - d)
    kf(HT, "location", (x, y, Z0 + z + .05 * math.sin(2.2 * tt)), f); kf(HT, "rotation_euler", (.25 * math.sin(1.5 * tt), .25 * math.sin(1.1 * tt + .4), .22 * math.sin(1.2 * tt)), f); kf(HT, "scale", (max(1e-4, s * (1 if d < 1 else 0)),) * 3, f)
    kf(H2, "location", (-x * 1.05 - .1, y + .2, Z0 - z * 1.25 - .15 * (1 - d)), f); kf(H2, "rotation_euler", (.3 * math.sin(1.3 * tt), .3 * math.sin(tt), .25 * math.sin(.9 * tt)), f); kf(H2, "scale", (max(1e-4, s * (1 if d < 1 else 0)),) * 3, f)
vis([o for e in (HT, H2) for o in family(e) if o.type == "MESH"], [(-.05, 3.3), (27.4, TOTAL + 1)])
# ---------- teaser: a finger rubs the closed lid, stars burst out ----------
with bpy.data.libraries.load("/home/claude/mata/finger.blend") as (a_, b_l): b_l.objects = [n for n in a_.objects if n.startswith(("FINGER", "nl"))]
fg = [o for o in b_l.objects if o.name.startswith("FINGER")][0]; [bpy.context.scene.collection.objects.link(o) for o in b_l.objects]
TI = emp("tip"); fg.parent = TI; fg.location = (0, 0, 0); fg.scale = (.27,) * 3; fg.rotation_mode = "QUATERNION"; d = Vector((.42, -.42, -.80)).normalized(); yl = -(Vector((0, 1, 0)) - d * d.y).normalized(); from mathutils import Matrix; xl = yl.cross(d); fg.rotation_quaternion = Matrix((xl, yl, d)).transposed().to_quaternion()
for f in range(int(24.4 * FPS), N_ + 1):
    t = f / FPS; e = mj((t - 24.65) / .75) - mj((t - 26.65) / .7); a = TAU * 1.5 * (t - 25.3); k = mj((t - 25.3) / .4) * (1 - mj((t - 26.4) / .4)); kf(TI, "location", (.10 + .24 * k * math.cos(a) + 3.2 * (1 - e), -2.02 - 2.2 * (1 - e), Z0 + .12 + .16 * k * math.sin(a) - 3.4 * (1 - e)), f)
vis([fg] + [c for c in fg.children_recursive if c.type == "MESH"], [(24.6, 27.5)])
gm = surface("star", "#FFB21E", .25, .2, grain=.05, coat=.6); unl(gm, (1., .55, .08), .8); gw = surface("star2", "#FFFFFF", .25, 0., grain=.05); unl(gw, (.8, .92, 1), .7); ST_ = []
for i in range(30):
    r = g.uniform(.07, .20); o = plate(f"star{i}", [((r if j % 2 == 0 else r * .42) * math.cos(TAU * j / 10 + math.pi / 2), (r if j % 2 == 0 else r * .42) * math.sin(TAU * j / 10 + math.pi / 2)) for j in range(10)], r * .3, gm if i % 4 else gw, None, (0, 0, 0), (math.pi / 2, 0, 0), r * .08); a = TAU * i / 30 * 7 + g.random() * .4; R = g.uniform(1.55, 2.25); sx, sz = math.cos(a), math.sin(a); t0 = 25.45 + 1.0 * (i / 30); ST_.append(o); w0 = g.uniform(-2, 2)
    for f in range(int(25.2 * FPS), N_ + 1):
        t = f / FPS; u = t - t0; e = 1 - math.exp(-max(0, u) * 2.6); kf(o, "location", (sx * (.75 + (R - .75) * e) * .82, -2.05 + .3 * e, Z0 + sz * (.75 + (R - .75) * e) * 1.15), f); kf(o, "scale", (max(1e-4, spring_to(u, 2.2, .6) * (1 - mj((t - 26.95 - .3 * (i % 5) / 5) / .5))),) * 3, f); kf(o, "rotation_euler", (math.pi / 2, w0 + .9 * u, .5 * math.sin(2 * u + i)), f)
vis(ST_, [(25.3, 27.9)])
# ---------- stage, camera ----------
fl = stage(dark=[(2.6, 3.9, .035), (25.4, 24.2, .035)]); fl.location.z = -3.2; bpy.data.lights["rimR"].specular_factor = 0; bpy.data.lights["rimR"].diffuse_factor = .25
for n_, loc, e, c_, tg in (("sec", (-3.4, -5.2, 2.6), 42, (1, .94, .88), (.2, 0, Z0)), ("frL", (-3.0, 1.6, Z0 + 1.2), 170, (.45, .72, 1), (0, 0, Z0)), ("frR", (3.0, 1.4, Z0 + .4), 60, (1, .18, .07), (0, 0, Z0))):
    L = bpy.data.lights.new(n_, "AREA"); L.energy = e; L.size = 1.8; L.color = c_; L.use_shadow = False; q = bpy.data.objects.new(n_, L); bpy.context.scene.collection.objects.link(q); q.location = loc; q.rotation_euler = (Vector(tg) - q.location).to_track_quat("-Z", "Y").to_euler()
T = emp("tg"); c = camera(50, 5.6, T); colour_render(); fast()
KEY0 = ((.55, -9.6, Z0 + .35), (0, 0, Z0 + .12), 50)
CK = [(0, *KEY0), (2.2, (-.15, -8.6, Z0 + .15), (0, 0, Z0 + .12), 50), (3.5, (-.4, -8.4, Z0 + .1), (0, 0, Z0 + .12), 50), (5.6, (-3.4, -8.3, Z0 + .8), (.05, 0, Z0 + .12), 50), (7.6, (-2.6, -7.6, Z0 + .6), (.05, 0, Z0 + .10), 50), (9.2, (-3.6, -8.6, Z0 + .8), (-.12, 0, Z0 + .22), 50), (11.4, (-4.6, -6.0, Z0 + .6), (.22, .1, Z0 + .04), 50), (13.2, (-2.75, -2.75, Z0 + .45), (.88, .42, Z0 - .33), 50), (14.4, (-2.85, -3.0, Z0 + .5), (.84, .38, Z0 - .30), 50), (16.2, (-4.3, -7.2, Z0 + .6), (.12, 0, Z0 + .05), 50), (18.8, (-3.8, -7.6, Z0 + .6), (.15, 0, Z0 + .08), 50), (21.6, (-3.2, -7.4, Z0 + .5), (.10, 0, Z0 + .10), 50), (23.6, (-2.9, -7.6, Z0 + .5), (.12, 0, Z0 + .10), 50), (25.6, (.2, -9.7, Z0 + .3), (0, 0, Z0 + .12), 50), (TOTAL, *KEY0)]
path_cam(c, CK, FPS, TOTAL)
for f in F:
    t = f / FPS; a = mj((t - 11.6) / 1.6) - mj((t - 14.3) / 1.6); b = 1 - mj((t - 4) / 1.4) + mj((t - 24.) / 1.3); kf(T, "location", (1.1 * a, .35 * a - 1.5 * b, Z0 - .4 * a), f)
linear(); sc = bpy.context.scene; sc.render.fps = FPS; sc.frame_start = 0; sc.frame_end = N_ - 1; sc.view_settings.view_transform = "Standard"
for a in bpy.data.actions:
    for fc in a.fcurves:
        if fc.data_path == "hide_render":
            for k in fc.keyframe_points: k.interpolation = "CONSTANT"
from bpy_extras.object_utils import world_to_camera_view as w2c
LAB = {k: [] for k in ("gel", "flo", "ret", "sha", "nuc", "len")}
for f in range(N_):
    sc.frame_set(f); W = E.matrix_world; P = shade.proj(f / FPS)
    for k, p in (("gel", Vector((-.02, .85, -.30))), ("flo", Vector(P[0][0][40])), ("ret", Vector((-.02, .95, -.94))), ("sha", Vector(P[1][1][34])), ("len", Vector((0, .3, .95)))): v = w2c(sc, c, W @ p); LAB[k].append((round(v.x * 1080, 1), round((1 - v.y) * 1920, 1)))
json.dump(LAB, open("/home/claude/mata/lab.json", "w")); bpy.ops.wm.save_as_mainfile(filepath="/home/claude/mata/film.blend"); print("SAVED")
