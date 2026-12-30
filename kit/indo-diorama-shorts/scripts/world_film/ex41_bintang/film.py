import bpy, sys, os, json, math, random
sys.path.insert(0, "/home/claude/bintang"); import shade, numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True); LOOK_DIR = "/home/claude/bintang"
for q in ("look.py", "motion.py", "mech.py"): exec(open(LOOK_DIR + "/" + q).read())
M = init(); random.seed(4); FPS = 30; TOTAL = 27.9; N_ = int(TOTAL * FPS); F = range(-1, N_ + 1); mj = minjerk; g = random.Random(11)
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
nq = ND.to_track_quat("Z", "Y").to_euler(); nv = emp("nv", tuple(ND * 1.42), A, tuple(nq)); turn("ns", [(.30, 0), (.25, .10), (.215, .22), (0, .22)], WH[0], nv, n=64)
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
def ball(n, r, m, p, loc): return turn(n, [(r * math.sin(math.pi * j / 10), -r * math.cos(math.pi * j / 10)) for j in range(11)], m, p, loc, n=14)
def glowmat(nm, base_c, k):                                                 # vertex attributes e (glow) and r (red share) are written per frame by r.py
    m = surface(nm, base_c, .3, 0., grain=.05, coat=.5); b = unl(m); t = N(m.node_tree); at = lambda n: [setattr(q, "attribute_name", n) for q in [t.n("ShaderNodeAttribute")]] and [q for q in m.node_tree.nodes if q.type == "ATTRIBUTE"][-1].outputs["Fac"]
    e, r = at("e"), at("r"); t.l.new(t.mix(r, lin("#FFB41E"), lin("#FF1420")), b.inputs["Emission Color"]); t.l.new(t.m("MULTIPLY", e, k), b.inputs["Emission Strength"]); return m
def cloud(nm, m, V, Fc, par):
    me = bpy.data.meshes.new(nm); me.from_pydata(V, [], Fc); [me.attributes.new(a, "FLOAT", "POINT") for a in ("e", "r")]; o = _add(nm, me, m, par, (0, 0, 0), (0, 0, 0), 180); return o
# retina cells: a row of rods on the cut edge + a field of small bumps on the inside
cv, cf, co_ = [], [], []
for i, u in enumerate(shade.U):
    u = Vector(u); q = u.orthogonal().normalized(); w = u.cross(q); b0 = len(cv); row = i < shade.NR; pr = [(1.335, .020), (1.275, .021), (1.262, .011), (1.235, .011), (1.225, .027), (1.205, .030), (1.185, .020)] if row else [(1.338, .020), (1.318, .019), (1.306, .010)]; nn = 8 if row else 6
    for R, r in pr:
        for h in range(nn): an = TAU * h / nn; cv.append(tuple(u * R + q * r * math.cos(an) + w * r * math.sin(an))); co_.append(i)
    cf += [(b0 + j * nn + h, b0 + j * nn + (h + 1) % nn, b0 + (j + 1) * nn + (h + 1) % nn, b0 + (j + 1) * nn + h) for j in range(len(pr) - 1) for h in range(nn)] + [tuple(b0 + (len(pr) - 1) * nn + h for h in range(nn))]
cloud("CELLS", glowmat("cell", "#D8B9A0", 2.2), cv, cf, A); np.savez(LOOK_DIR + "/cells.npz", v=np.array(cv), o=np.array(co_))
import bmesh
bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1); iv = [tuple(v.co) for v in bm.verts]; ifc = [tuple(v.index for v in f.verts) for f in bm.faces]; bm.free(); np.save(LOOK_DIR + "/ico.npy", np.array(iv))
cloud("BEADS", glowmat("bead", "#201008", 3.2), [tuple(a_ + b_ for a_, b_ in zip(v, (-6 + 16 * k_ / shade.NB, 0, -4 + 12 * ((k_ * 7) % 13) / 12))) for k_ in range(shade.NB) for v in iv], [tuple(i + len(iv) * k for i in f) for k in range(shade.NB) for f in ifc], None)
nm_ = surface("nerve", "#CDB9A6", .4, 0., brush=.4, grain=.3, coat=.4); NRV = tube("NERVE", [tuple(p) for p in shade.NV[::3]], .19, nm_, None, res=5)
# ---------- brain ----------
from mathutils import noise as nz_
BC = Vector((5.15, .75, 2.75)); BR = emp("BR", BC)
bmt = surface("brain", "#C98A80", .42, 0., grain=.2, coat=.35); bb = unl(bmt, (1., .50, .10), 0.); bt = N(bmt.node_tree); ca = bt.n("ShaderNodeAttribute"); ca.attribute_name = "cav"; src = bb.inputs["Base Color"].links[0].from_socket if bb.inputs["Base Color"].links else None; bt.l.new(bt.mix(ca.outputs["Fac"], lin("#D49A8C"), lin("#4A0A10")), bb.inputs["Base Color"])
ga_ = bt.n("ShaderNodeAttribute"); ga_.attribute_name = "back"; kb = bt.n("ShaderNodeValue", name="k"); kb.outputs[0].default_value = 0.; bt.l.new(bt.m("MULTIPLY", bt.m("MULTIPLY", ga_.outputs["Fac"], bt.m("ADD", .35, ca.outputs["Fac"])), kb.outputs[0]), bb.inputs["Emission Strength"])
def blob(nm, sub, fn, loc=(0, 0, 0)):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1); cvv, bk = [], []
    for v in bm.verts: p, c, b = fn(v.co.copy()); v.co = p; cvv.append(c); bk.append(b)
    me = bpy.data.meshes.new(nm); bm.to_mesh(me); bm.free(); me.attributes.new("cav", "FLOAT", "POINT").data.foreach_set("value", cvv); me.attributes.new("back", "FLOAT", "POINT").data.foreach_set("value", bk); return _add(nm, me, bmt, BR, loc, (0, 0, 0), 180)
def cortex(u):
    q = u * 1.0; w = Vector((nz_.noise(q * 1.7 + Vector((3, 1, 7))), nz_.noise(q * 1.7 + Vector((9, 4, 2))), nz_.noise(q * 1.7 + Vector((5, 8, 1))))); n = nz_.noise(q * 4.3 + w * 1.5); n2 = nz_.noise(q * 8.5 + w * 2 + Vector((4, 4, 4))); c = max(math.exp(-(n / .085) ** 2), .45 * math.exp(-(n2 / .07) ** 2)); mid = math.exp(-(u.y / .035) ** 2) * (1 if u.z > -.3 else 0); syl = math.exp(-((u.z + .10 - .30 * u.x) / .035) ** 2) * (1 if -.75 < u.x < .45 else 0)
    c = max(c, mid, syl); r = 1 - .095 * c; z = u.z if u.z > -.25 else -.25 + (u.z + .25) * .55
    if u.x < -.1 and u.z < -.1: z *= .88
    return Vector((u.x * 1.50 * r, u.y * 1.12 * r, z * 1.18 * r)), c, sm((u.x + .25) / 1.0)
blob("cortex", 7, cortex); blob("cereb", 5, lambda u: (Vector((u.x * .62, u.y * .80, u.z * .40)) * (1 - .05 * (.5 + .5 * math.cos(u.z * 46 + 3 * u.x))), .75 * (.5 + .5 * math.cos(u.z * 46 + 3 * u.x)) ** 2, .15), (.80, 0, -.86))
tube("stem", [(.25, 0, -.62), (.32, 0, -1.0), (.42, 0, -1.45), (.46, 0, -1.9)], .19, nm_, BR, res=5)
GLB = [(-1, 0), (8.9, 0), (9.6, 1.0), (10.4, 1.0), (11.2, 0), (14.4, .1), (15.6, .9), (16.4, 1.2), (18.8, 1.1), (19.8, 0)]; anim(kb.outputs[0], GLB)
# ---------- light through the pupil ----------
LT = [(-1, 0), (6.0, 0), (6.8, 1), (9.7, 1), (10.5, 0)]; LO_ = [(-1, 0), (5.5, 0), (6.2, 1), (9.9, 1), (10.7, 0)]; anim(ret.node_tree.nodes["lit"].outputs[0], LT)
def rays(t):
    tc = t.n("ShaderNodeTexCoord").outputs["Object"]; ln = t.n("ShaderNodeVectorMath", operation="LENGTH"); t.l.new(tc, ln.inputs[0]); nn = t.n("ShaderNodeVectorMath", operation="NORMALIZE"); t.l.new(tc, nn.inputs[0]); nz = t.n("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 9; t.l.new(nn.outputs[0], nz.inputs["Vector"]); tv = t.n("ShaderNodeValue", name="tv")
    w = t.m("ADD", .82, t.m("MULTIPLY", t.m("SINE", t.m("ADD", t.m("MULTIPLY", ln.outputs["Value"], t.n("ShaderNodeValue", name="dir").outputs[0]), tv.outputs[0])), .16)); return t.m("MULTIPLY", t.m("MULTIPLY", t.m("ADD", .55, t.rng(nz.outputs[0], .35, .65)), w), t.rng(ln.outputs["Value"], .9 if True else 0, 3.0, 1., .0))
def cone(nm, sgn, par, L):
    a = math.radians(27); m = addmat(nm, "#FFD9A0", .15, .0, extra=rays); m.node_tree.nodes["dir"].outputs[0].default_value = 7. * sgn; z = lambda r, q: (r * math.sin(q), sgn * r * math.cos(q))
    if sgn > 0: pr = [(0, .02), z(.02, a)] + [z(L, a * (1 - i / 8)) for i in range(9)]
    else: pr = [(0, -.02), z(.02, a)] + [(1.33 * math.sin(q), -1.33 * math.cos(q) - .8) for q in [math.radians(45.9) * (1 - i / 10) for i in range(11)]]
    o = cutturn(nm, pr, (m,) * 3, par, (0, 0, .8), keep=KA, small=.001); anim(m.node_tree.nodes["k"].outputs[0], LT if sgn < 0 else LO_)
    s = m.node_tree.nodes["tv"].outputs[0]; s.default_value = 0; s.keyframe_insert("default_value", frame=0); s.default_value = (-1 if sgn < 0 else 1) * 6.5 * TOTAL; s.keyframe_insert("default_value", frame=N_); return o
cone("cin", -1, A, 0); cone("cout", 1, A, 3.0)
# in: brightness must stay high at the retina
for nd in bpy.data.materials["cin"].node_tree.nodes:
    if nd.type == "MAP_RANGE" and abs(nd.inputs[2].default_value - 3.0) < 1e-3: nd.inputs[2].default_value = 9.
fl_m = bpy.data.materials.new("flash"); fl_m.use_nodes = True; fbs = base(fl_m); fbs.inputs["Base Color"].default_value = (0, 0, 0, 1); fbs.inputs["Emission Color"].default_value = (.04, .30, 1, 1); fbs.inputs["Emission Strength"].default_value = 0
arcs = [tube(f"fa{j}", [(.05, R_ * math.sin(math.radians(q)), -R_ * math.cos(math.radians(q))) for i in range(25) for q in [a0_ + (a1_ - a0_) * i / 24]], r_, fl_m, A, res=3) for j, (R_, a0_, a1_, r_) in enumerate(((1.17, 28, 92, .030), (1.09, 40, 82, .020), (1.02, 52, 74, .013)))]
FK = [(-1, 0), (21.0, 0), (21.3, 2.6), (21.75, .3), (22.15, 2.4), (22.55, .3), (22.95, 1.8), (23.5, 0)]; anim(fbs.inputs["Emission Strength"], FK); vis(arcs, [(20.95, 23.6)])
pl = bpy.data.lights.new("fl", "POINT"); pl.color = (.35, .7, 1); pl.shadow_soft_size = .3; pl.use_shadow = False; po = bpy.data.objects.new("fl", pl); bpy.context.scene.collection.objects.link(po); po.parent = A; po.location = (.35, .75, -.1)
for t, v in FK: pl.energy = v * 45; pl.keyframe_insert("energy", frame=t * FPS)
# ---------- eyelids with lashes ----------
sk_ = surface("skin", "#96705E", .52, 0., grain=.6, coat=.03); nb = [n for n in sk_.node_tree.nodes if n.type == "BUMP"][0]; nb.inputs["Strength"].default_value = .45; nb.inputs["Distance"].default_value = .012; LR = 1.67
skc = surface("skinC", "#C4313A", .5, 0., grain=.4)
def lid(nm, up, side=0):
    e = emp(nm, (0, 0, 0), G); nu, nv, sw = 72, 46, math.radians((100 if up else 88) if not side else (84 if up else 76)); vs = []; R0, R1 = LR, LR + .13; prof = []
    for j in range(nv + 1): w = sw * j / nv; prof.append((w, R1 - .055 * math.exp(-((w - .40) / .05) ** 2) * (1 if up else .45) + .035 * math.exp(-((w - .22) / .14) ** 2) - .05 * math.exp(-w / .035)))
    prof = [(w, R0) for w in (sw, sw * .5, .05)] + [(-.012, R0 + .03), (-.016, R0 + .06)] + prof; k = len(prof)
    for i in range(nu + 1):
        u = math.radians(-88 + 176 * i / nu) if not side else math.radians(88 * i / nu) * side
        for w, r in prof: s = 1 if up else -1; vs.append((r * math.sin(u), -r * math.cos(u) * math.cos(w), s * r * math.cos(u) * math.sin(w)))
    me = bpy.data.meshes.new(nm); me.from_pydata(vs, [], [(i * k + j, (i + 1) * k + j, (i + 1) * k + (j + 1) % k, i * k + (j + 1) % k) for i in range(nu) for j in range(k)] + ([tuple(range(k))] if side else [])); o = _add(nm + "m", me, sk_, e, (0, 0, 0), (0, 0, 0), 70); me.materials.append(skc); me.polygons[len(me.polygons) - 1].material_index = 1 if side else 0; me.polygons[len(me.polygons) - 1].use_smooth = not side; import bmesh; b = bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free()
    la = []; n = 46 if up else 30
    for i in range(n):
        u = math.radians(-66 + 132 * (i + g.uniform(-.25, .25)) / (n - 1))
        if side and u * side < -.02: continue
        s = 1 if up else -1; ln = (.40 if up else .20) * g.uniform(.8, 1.1) * (.7 + .3 * math.cos(u)); p = Vector((math.sin(u), -math.cos(u), 0)) * (LR + .085); out = Vector((math.sin(u) * 1.25, -math.cos(u), 0)).normalized(); c = bpy.data.curves.new("l", "CURVE"); c.dimensions = "3D"; sp_ = c.splines.new("POLY"); sp_.points.add(8)
        for j in range(9): v = j / 8; q = p + out * ln * math.sin(v * 1.35) + Vector((g.uniform(-.01, .01), 0, s * ln * (.80 * v ** 2.2 - .62 * v))); sp_.points[j].co = (*q, 1); sp_.points[j].radius = 1 - .88 * v
        c.bevel_depth = .013 if up else .009; c.bevel_resolution = 2; t = bpy.data.objects.new("t", c); bpy.context.scene.collection.objects.link(t); bpy.context.view_layer.update(); mm = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(t); la.append(_add(f"{nm}l{i}", mm, BK[0], e, (0, 0, 0), (0, 0, 0), 60))
    join(la, nm + "lash"); return e
UP, LO = lid("up", True), lid("lo", False)
AU, AL, BU, BL = lid("Aup", True, -1), lid("Alo", False, -1), lid("Bup", True, 1), lid("Blo", False, 1)
# ---------- the press: one shape key on everything that belongs to the eye half ----------
from mathutils import Euler
PK = []
def dentkey(o, n):
    co = np.array([v.co for v in o.data.vertices]); dv = shade.dentv(co, np.array(n))
    if np.abs(dv).max() < 1e-3: return
    if not o.data.shape_keys: o.shape_key_add(name="Basis")
    k = o.shape_key_add(name="press"); k.data.foreach_set("co", (co + dv).astype(np.float32).ravel()); PK.append(k)
for o in family(A):
    if o.type == "MESH" and o.name != "CELLS" and o.location.length < .01 and not o.name.startswith(("cin", "cout", "fa")): dentkey(o, shade.PN)
C9 = math.radians(9)
for e, s in ((AU, 1), (AL, -1)):
    M_ = Euler((C9 * s, 0, 0)).to_matrix(); n = M_.transposed() @ Vector((0, -shade.PN[2], shade.PN[1]))
    for o in family(e):
        if o.type == "MESH": dentkey(o, tuple(n))
for f in F:
    v = float(shade.press(f / FPS))
    for k in PK: k.value = v; k.keyframe_insert("value", frame=f)
# ---------- motion ----------
def wr(t): return t if t < 20 else t - TOTAL
T0, T1 = 2.12, 23.85
def rub(tt): return .19 * math.cos(TAU * 1.45 * tt), .13 * math.sin(TAU * 1.45 * tt)      # finger circles on the closed lid
def fin(tt): return 1 - mj((tt - 1.35) / .7) if tt > 0 else mj((tt + 1.15) / .6)
TW = (25.2, 25.5, 25.95, 26.2, 26.45)
def twitch(t): return sum(math.exp(-((t - a) / .062) ** 2) for a in TW)
SW0, SW1 = 2.14, 25.12
for f in F:
    t = f / FPS; tt = wr(t); tu = mj((t - T0) / 1.35) - mj((t - T1) / 1.25); kf(G, "rotation_euler", (0, 0, -math.pi / 2 * tu), f); kf(G, "location", (.18 * tu, 0, Z0), f); kf(E, "rotation_euler", (math.radians(90), 0, 0), f)
    rx, rz = rub(tt); fi = fin(tt); q = twitch(t); kf(UP, "rotation_euler", (C9 - math.radians(5.5) * q - .16 * rz * fi, 0, .30 * rx * fi), f); kf(LO, "rotation_euler", (-C9 + math.radians(2.5) * q - .10 * rz * fi, 0, .22 * rx * fi), f); kf(FULL, "location", (.05 * rx * fi, 0, 0), f)
    op = float(shade.lids(t)); h = mj((t - 2.35) / 1.1) - mj((t - 23.8) / 1.1); kf(B, "location", (6.5 * h, 1.2 * h, 0), f)
    for o in (AU, BU): kf(o, "rotation_euler", (C9 - math.radians(41) * op, 0, 0), f)
    for o in (AL, BL): kf(o, "rotation_euler", (-C9 + math.radians(37) * op, 0, 0), f)
    for o in (BU, BL): kf(o, "location", (6.5 * h, 0, 1.2 * h), f)
ms = lambda r: [o for o in family(r) if o.type == "MESH"]
vis([o for e in (UP, LO, FULL) for o in ms(e)], [(1.75, SW0), (SW1, 25.2)])
vis([o for o in ms(A) if not o.name.startswith("fa")] + [o for e in (AU, AL) for o in ms(e)] + ms(BR) + [NRV, bpy.data.objects["BEADS"]], [(SW0, SW1)]); vis([o for e in (B, BU, BL) for o in ms(e)], [(SW0, 3.45), (23.85, SW1)])

# ---------- the face around the closed eye (hook and ending) ----------
def smax(a, b, k=.16): return k * np.logaddexp(a / k, b / k)
lash_z = lambda x: -.62 + .115 * x * x; crease = lambda x: .50 - .10 * x * x
def depth(x, z):
    r2 = (x / 1.12) ** 2 + (z + .05) ** 2; dome = np.sqrt(np.maximum(1.98 ** 2 - r2, .01)); b = .95 + .62 * np.exp(-((z - 2.15 - .05 * x) / .75) ** 2) * (1 - .25 * np.clip(x / 3, 0, 1)) + 1.5 * mjv((-x - 1.95) / 1.7) * (1 - .35 * mjv((z - .5) / 3)) + .30 * np.exp(-((z + 2.9) / 1.2) ** 2 - ((x - .8) / 2) ** 2); d = smax(b, dome)
    w = np.exp(-(np.maximum(0, np.abs(x) - 1.55) / .22) ** 2); q = z - lash_z(x); d = d + w * (.065 * mjv(q / .05 + .5) * np.exp(-np.maximum(q, 0) / .8) - .075 * np.exp(-((q + .015) / .035) ** 2)); q = z - crease(x); d = d - .085 * np.exp(-(q / .055) ** 2) * w + .05 * np.exp(-((q - .16) / .16) ** 2) * w; q = z - (-1.12 + .13 * (x - .1) ** 2); return d - .035 * np.exp(-(q / .09) ** 2) * w
mjv = lambda u: shade.mj(np.asarray(u, float))
nx, nz = 300, 330; gx, gz = np.meshgrid(np.linspace(-3.6, 3.6, nx), np.linspace(-4.2, 4.6, nz)); fx, fz = gx.ravel(), gz.ravel(); FVv = [np.stack([fx, -depth(fx, fz), fz], 1)]; root = [np.stack([fx, fz], 1)]
ff = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(nz - 1) for i in range(nx - 1)]; nface = len(ff); nv0 = nx * nz
def hair(P, r):
    global nv0
    P = np.array(P); n = len(P); tg = np.gradient(P, axis=0); a = np.cross(tg, [0, 1, .01]); a /= np.linalg.norm(a, axis=1)[:, None] + 1e-9; b = np.cross(tg, a); b /= np.linalg.norm(b, axis=1)[:, None] + 1e-9; rr = r * (1 - .93 * np.linspace(0, 1, n) ** 1.3)
    FVv.append(np.stack([P + rr[:, None] * (math.cos(h * TAU / 4) * a + math.sin(h * TAU / 4) * b) for h in range(4)], 1).reshape(-1, 3)); root.append(np.repeat(P[:1, [0, 2]], 4 * n, 0)); ff.extend([(nv0 + i * 4 + h, nv0 + i * 4 + (h + 1) % 4, nv0 + (i + 1) * 4 + (h + 1) % 4, nv0 + (i + 1) * 4 + h) for i in range(n - 1) for h in range(4)]); nv0 += 4 * n
hr = np.random.default_rng(8); v = np.linspace(0, 1, 9)[:, None]
for x in np.linspace(-1.62, 1.66, 74):
    x = x + hr.uniform(-.02, .02); z = lash_z(x); p = np.array([x, -depth(x, z) - .01, z]); ln = (.52 + .16 * (x > .4)) * hr.uniform(.8, 1.12) * (1 - .25 * abs(x) / 1.7); out = np.array([.42 * x + hr.uniform(-.10, .10), -.55, -.55]); hair(p + ln * (v * out + (v ** 2) * np.array([.10 * x, -.18, .34])), .017)
for _ in range(1100):
    u = hr.beta(1.15, 1.35); x = -1.75 + 3.75 * u; mid = 2.02 + .42 * math.sin(math.pi * (.15 + .72 * u)) - .10 * u; th_ = .30 * (1 - .80 * u ** 1.6) * min(1, .55 + u * 4); z = mid + hr.uniform(-1, 1) * th_; an = math.radians(78 - 78 * min(1, u * 1.9) - 16 * u) + hr.normal(0, .13) - .55 * (z - mid) / th_ * .5; ln = hr.uniform(.32, .52); p = np.array([x, -depth(x, z) + .01, z]); d = np.array([math.cos(an), 0, math.sin(an)]); q = p + ln * v * d; q[:, 1] = -depth(q[:, 0], q[:, 2]) - .05 * np.sin(np.pi * v[:, 0] * .8) - .01; hair(q, .013)
CO = np.concatenate(FVv); RT = np.concatenate(root); fme = bpy.data.meshes.new("FACE"); fme.from_pydata(CO.tolist(), [], ff); FACE = _add("FACE", fme, sk_, None, (0, 0, Z0), (0, 0, 0), 180); lsh = surface('lash', '#07070A', .75, 0., grain=.1, spec=.12); fme.materials.append(lsh); fme.polygons.foreach_set("material_index", [0] * nface + [1] * (len(ff) - nface)); fme.polygons.foreach_set("use_smooth", [True] * len(ff))
FACE.shape_key_add(name="Basis"); X, Z_ = RT[:, 0], RT[:, 1]; kp = FACE.shape_key_add(name="p"); a = .20 * np.exp(-((X - .12) ** 2 + (Z_ - .14) ** 2) / .42 ** 2) - .045 * np.exp(-((np.hypot(X - .12, Z_ - .14) - .72) / .22) ** 2); kp.data.foreach_set("co", (CO + np.stack([0 * a, a, 0 * a], 1)).astype(np.float32).ravel())
kt = FACE.shape_key_add(name="t"); a = np.exp(-((X - .35) / .95) ** 2) * mjv((Z_ - lash_z(X) + .12) / .12) * np.exp(-np.maximum(0, Z_ - .1) / .5); kt.data.foreach_set("co", (CO + np.stack([.04 * a, -.08 * a * np.cos(9 * (Z_ - .2)), .23 * a], 1)).astype(np.float32).ravel())
kx = FACE.shape_key_add(name="sx"); a = np.exp(-(X ** 2 + (Z_ - .1) ** 2) / .95 ** 2); kx.data.foreach_set("co", (CO + np.stack([.16 * a, 0 * a, 0 * a], 1)).astype(np.float32).ravel()); kz = FACE.shape_key_add(name="sz"); kz.data.foreach_set("co", (CO + np.stack([0 * a, 0 * a, .13 * a], 1)).astype(np.float32).ravel())
for k in (kx, kz): k.slider_min = -1
for f in F:
    t = f / FPS; tt = wr(t); rx, rz = rub(tt); fi = fin(tt)
    for k, v_ in ((kp, fi), (kt, min(1, twitch(t))), (kx, fi * rx / .19), (kz, fi * rz / .13)): k.value = v_; k.keyframe_insert("value", frame=f)
    up_ = mj((t - 1.80) / 1.15) - mj((t - 23.85) / 1.2); yy = mj((t - 1.62) / .55) - mj((t - 24.65) / .6); kf(FACE, "location", (0, -1.05 * yy, Z0 + 9.2 * up_), f)
vis([FACE], [(-.05, 2.95), (23.85, TOTAL + 1)])
# ---------- finger: on the lid from the front, and in the section ----------
from mathutils import Matrix
with bpy.data.libraries.load(LOOK_DIR + "/finger.blend") as (a_, b_l): b_l.objects = [n for n in a_.objects if n.startswith(("FINGER", "nl"))]
fg = [o for o in b_l.objects if o.name.startswith("FINGER")][0]; [bpy.context.scene.collection.objects.link(o) for o in b_l.objects]
FS = .36
mn = min(v.co.z for v in fg.data.vertices); print('FINGER', mn, [round(max(abs(v.co[i]) for v in fg.data.vertices if v.co.z < mn + 3), 2) for i in (0, 1)])
def aim(o, d, up): d = Vector(d).normalized(); up = Vector(up); yl = (up - d * d.dot(up)).normalized(); xl = yl.cross(d); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Matrix((xl, yl, d)).transposed().to_quaternion(); o.location = (0, 0, 0); o.scale = (FS,) * 3
TI, TJ = emp("tip"), emp("tip2"); fg.parent = TI; aim(fg, (.42, -.42, -.80), (0, -1, 0)); K1 = [c_ for c_ in fg.children_recursive if c_.type == "MESH"]
for o_ in [fg]:
    for m_ in o_.data.materials:
        b_ = m_.node_tree.nodes.get("Principled BSDF"); print("FMAT", m_.name, [n.type for n in m_.node_tree.nodes][:14], tuple(b_.inputs["Base Color"].default_value)); b_.inputs["Roughness"].default_value = .5; b_.inputs["Coat Weight"].default_value = .08
        h_ = m_.node_tree.nodes.new("ShaderNodeHueSaturation"); h_.inputs["Saturation"].default_value = .84; h_.inputs["Value"].default_value = .62; l_ = b_.inputs["Base Color"].links
        if l_: s_q = l_[0].from_socket; m_.node_tree.links.new(s_q, h_.inputs["Color"]); m_.node_tree.links.new(h_.outputs[0], b_.inputs["Base Color"])
fh = fg.copy(); bpy.context.scene.collection.objects.link(fh); fh.parent = TJ; K2 = []
for c_ in K1: q = c_.copy(); bpy.context.scene.collection.objects.link(q); q.parent = fh; q.matrix_parent_inverse = c_.matrix_parent_inverse.copy(); K2.append(q)
DJ = Vector((-.42, -.16, .90)).normalized(); aim(fh, DJ, (-.8, -.6, .1)); PW = Vector((-shade.PN[2], 0, shade.PN[1]))
for f in F:
    t = f / FPS; tt = wr(t); rx, rz = rub(tt); e = fin(tt); kf(TI, "location", (.12 + rx + 3.0 * (1 - e), -2.10 - 1.8 * (1 - e), Z0 + .14 + rz - 3.4 * (1 - e)), f)
    p = float(shade.press(t)); far = 1 - mj((t - 10.95) / 1.0) + mj((t - 20.0) / 1.1); near = mj((t - 11.75) / .85) * (1 - mj((t - 19.45) / .8)); w = mj((t - 12.5) / .5) * (1 - mj((t - 18.9) / .5)); kf(TJ, "location", Vector(shade.EC) + PW * (1.64 + .22 * (1 - near) - .33 * p) + Vector((.05 * w * math.sin(TAU * 1.35 * (t - 12.5)), 0, 0)) + DJ * 5.5 * far, f)
vis([fg] + K1, [(-.05, 2.4), (26.6, TOTAL + 1)]); vis([fh] + K2, [(10.9, 21.2)])
# ---------- stars ----------
gm = surface("star", "#FFB21E", .25, .2, grain=.05, coat=.6); unl(gm, (1., .50, .06), .85); gw = surface("star2", "#FFFFFF", .25, 0., grain=.05); unl(gw, (.85, .92, 1), .75)
def nosh(o): o.data.materials[0].shadow_method = 'NONE'; return o
def star(nm, r, m): return nosh(plate(nm, [((r if j % 2 == 0 else r * .42) * math.cos(TAU * j / 10 + math.pi / 2), (r if j % 2 == 0 else r * .42) * math.sin(TAU * j / 10 + math.pi / 2)) for j in range(10)], r * .3, m, None, (0, 0, 0), (math.pi / 2, 0, 0), r * .08))
S1, S2 = [], []
for i in range(44):                                                         # hook + loop: born between -1.0 and 1.9 s
    r = g.uniform(.075, .21); o = star(f"star{i}", r, gm if i % 4 else gw); a = i * 2.399963 + g.random() * .3; R = g.uniform(1.45, 2.2); sx, sz = math.cos(a), math.sin(a); t0 = -.95 + 2.75 * i / 43; S1.append(o); w0 = g.uniform(-2, 2)
    for f in list(range(-1, int(3.3 * FPS))) + list(range(int(26.6 * FPS), N_ + 1)):
        t = f / FPS; u = wr(t) - t0; e = 1 - math.exp(-max(0, u) * 2.2); kf(o, "location", (sx * (.75 + (R - .75) * e) * 1.0, -3.15 + .3 * e, Z0 + sz * (.75 + (R - .75) * e) * 1.2), f); kf(o, "scale", (max(1e-4, spring_to(u, 2.2, .6) * (1 - mj((u - .85) / .55))),) * 3, f); kf(o, "rotation_euler", (math.pi / 2, w0 + .9 * u, .5 * math.sin(2 * u + i)), f)
vis(S1, [(-.05, 3.2), (26.7, TOTAL + 1)])
for i in range(34):                                                         # the same stars come out of the brain
    r = g.uniform(.085, .23); o = star(f"bst{i}", r, gm if i % 4 else gw); a = i * 2.399963; R = g.uniform(1.5, 2.15); sx, sz = math.cos(a), math.sin(a); t0 = 16.35 + 2.0 * i / 33; S2.append(o); w0 = g.uniform(-2, 2)
    for f in range(int(16 * FPS), int(20.6 * FPS)):
        t = f / FPS; u = t - t0; e = 1 - math.exp(-max(0, u) * 2.2); kf(o, "location", (BC.x + sx * (.8 + (R - .8) * e) * .86, BC.y - 1.75 + .2 * e, BC.z + .1 + sz * (.6 + (R - .6) * e) * 1.05), f); kf(o, "scale", (max(1e-4, spring_to(u, 2.2, .6) * (1 - mj((t - 19.1 - .3 * (i % 5) / 5) / .5))),) * 3, f); kf(o, "rotation_euler", (math.pi / 2, w0 + .8 * u, .5 * math.sin(2 * u + i)), f)
vis(S2, [(16.3, 20.2)])
# ---------- stage, camera ----------
fl = stage(dark=[(1.9, 3.1, .035), (25.1, 23.9, .035)]); fl.location.z = -3.2; bpy.data.lights["rimR"].specular_factor = 0; bpy.data.lights["rimR"].diffuse_factor = .25
for n_, loc, e, c_, tg in (("sec", (-3.4, -5.2, 2.6), 42, (1, .94, .88), (.2, 0, Z0)), ("frL", (-3.0, 1.6, Z0 + 1.2), 170, (.45, .72, 1), (0, 0, Z0)), ("frR", (3.0, 1.4, Z0 + .4), 60, (1, .18, .07), (0, 0, Z0)), ("brK", (3.2, -5.0, 5.6), 120, (1, .93, .86), tuple(BC)), ("brL", (3.2, 3.2, 4.6), 170, (.45, .72, 1), tuple(BC)), ("brR", (7.6, 2.6, 3.0), 90, (1, .18, .07), tuple(BC))):
    L = bpy.data.lights.new(n_, "AREA"); L.energy = e; L.size = 1.8; L.color = c_; L.use_shadow = False; q = bpy.data.objects.new(n_, L); bpy.context.scene.collection.objects.link(q); q.location = loc; q.rotation_euler = (Vector(tg) - q.location).to_track_quat("-Z", "Y").to_euler()
T = emp("tg"); c = camera(50, 5.6, T); colour_render(); fast()
KEY0 = ((.45, -12.0, Z0 + .45), (0, 0, Z0 + .52), 50)
CK = [(0, *KEY0), (1.8, (-.05, -11.0, Z0 + .35), (0, 0, Z0 + .42), 50), (3.4, (-1.1, -9.5, Z0 + .5), (.12, 0, Z0 + .22), 50), (4.9, (1.05, -4.4, Z0 + .25), (.98, 0, Z0 - .02), 50), (6.4, (-1.5, -10.3, Z0 + .5), (-.12, 0, Z0 + .28), 50), (7.9, (-.5, -8.6, Z0 + .35), (.55, 0, Z0 + .1), 50), (9.5, (4.7, -9.9, Z0 + 1.0), (4.85, .5, 2.75), 50), (11.3, (-1.3, -10.4, Z0 + .7), (.05, 0, Z0 + .62), 50), (13.1, (-.4, -7.0, Z0 + .9), (.12, 0, Z0 + .55), 50), (14.3, (.3, -7.3, Z0 + .7), (.3, 0, Z0 + .45), 50), (15.7, (5.0, -9.9, 3.1), (4.95, .5, 2.85), 50), (18.9, (4.4, -10.9, 2.8), (5.0, .5, 2.9), 50), (20.5, (-1.0, -10.0, Z0 + .6), (.05, 0, Z0 + .35), 50), (23.4, (-.5, -8.9, Z0 + .4), (.08, 0, Z0 + .22), 50), (25.3, (.1, -11.2, Z0 + .4), (0, 0, Z0 + .45), 50), (TOTAL, *KEY0)]
path_cam(c, CK, FPS, TOTAL)
for f in F:
    t = f / FPS; b = 1 - mj((t - 2.1) / 1.3) + mj((t - 23.9) / 1.2); br = mj((t - 8.3) / 1.2) - mj((t - 10.0) / 1.2) + mj((t - 14.5) / 1.2) - mj((t - 19.2) / 1.2); kf(T, "location", (4.9 * br, -1.6 * b - .5 * br, Z0 + br), f)
linear(); sc = bpy.context.scene; sc.render.fps = FPS; sc.frame_start = 0; sc.frame_end = N_ - 1; sc.view_settings.view_transform = "Standard"
for a in bpy.data.actions:
    for fc in a.fcurves:
        if fc.data_path == "hide_render":
            for k in fc.keyframe_points: k.interpolation = "CONSTANT"
from bpy_extras.object_utils import world_to_camera_view as w2c
LAB = {k: [] for k in ("ret", "nrv", "brn", "fin")}; PT = dict(ret=Vector(shade.W([0, .72, -1.15])[0]), nrv=Vector(shade.nerve(np.array([1.6]))[0]) + Vector((0, -.2, 0)), brn=BC + Vector((-.2, -1.0, .6)), fin=Vector(shade.EC) + PW * 1.5)
for f in range(N_):
    sc.frame_set(f)
    for k, p in PT.items(): v = w2c(sc, c, p); LAB[k].append((round(v.x * 1080, 1), round((1 - v.y) * 1920, 1)))
json.dump(LAB, open(LOOK_DIR + "/lab.json", "w")); bpy.ops.wm.save_as_mainfile(filepath=LOOK_DIR + "/film.blend"); print("SAVED")
