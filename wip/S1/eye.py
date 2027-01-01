import bpy, sys, os, json, math, random
sys.path.insert(0, "/home/claude/kedut"); import dyn, numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True); LOOK_DIR = "/home/claude/kedut"
for q in ("look.py", "motion.py", "mech.py"): exec(open(LOOK_DIR + "/" + q).read())
M = init(); random.seed(4); FPS = 30; TOTAL = dyn.T; N_ = int(TOTAL * FPS); F = range(-1, N_ + 1); mj = minjerk; g = random.Random(11)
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
def shell(kind, par, keep):
    f = (lambda n, p, m: cutturn(n + kind, p, m, par, keep=keep)) if keep else (lambda n, p, m: turn(n + kind, p, m[0], par, n=160))
    o = [f("sc", arc(1.5, 0, 154) + (arc(1.43, 154, 0) if keep else []), SC)]
    if keep: o += [f("ch", arc(1.43, 0, 150) + arc(1.395, 150, 0), CH), f("re", arc(1.395, 0, 118) + arc(1.335, 118, 0), RC)]; o += [f("cb", [(1.06, .70), (1.20, .72), (1.02, 1.03), (.78, 1.10), (.76, 1.02), (.92, .90)], (surface("cb" + kind, "#7A1016", .5, 0.),) * 3)]
    return o
fsc = shell("F", FULL, None)
# iris: radial fibres, dark limbal ring
im_ = bpy.data.materials.new("iris"); im_.use_nodes = True; I = N(im_.node_tree); ib = base(im_); tc = I.n("ShaderNodeTexCoord").outputs["Object"]; s_ = I.n("ShaderNodeSeparateXYZ"); I.l.new(tc, s_.inputs[0]); x, y = s_.outputs[0], s_.outputs[1]; r_ = I.m("SQRT", I.m("ADD", I.m("MULTIPLY", x, x), I.m("MULTIPLY", y, y))); cb = I.n("ShaderNodeCombineXYZ"); I.l.new(I.m("DIVIDE", x, r_), cb.inputs[0]); I.l.new(I.m("DIVIDE", y, r_), cb.inputs[1]); I.l.new(I.m("MULTIPLY", r_, .55), cb.inputs[2])
n1 = I.n("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 15; n1.inputs["Detail"].default_value = 5; I.l.new(cb.outputs[0], n1.inputs["Vector"]); n2 = I.n("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 5; I.l.new(cb.outputs[0], n2.inputs["Vector"])
fib = I.rng(n1.outputs[0], .36, .64); col = I.mix(fib, lin("#4A1C06"), lin("#E8921E")); col = I.mix(I.m("MULTIPLY", I.rng(r_, .40, .27), I.rng(n2.outputs[0], .3, .6)), col, lin("#FFD070")); col = I.mix(I.rng(r_, .56, .68), col, lin("#120402")); col = I.mix(I.rng(r_, .30, .265), col, lin("#1A0702")); I.l.new(col, ib.inputs["Base Color"]); ib.inputs["Roughness"].default_value = .5; I.l.new(col, ib.inputs["Emission Color"]); ib.inputs["Emission Strength"].default_value = .22
bp = I.n("ShaderNodeBump"); bp.inputs["Strength"].default_value = .7; bp.inputs["Distance"].default_value = .03; I.l.new(fib, bp.inputs["Height"]); I.l.new(bp.outputs[0], ib.inputs["Normal"])
ip = [(.26, 1.20), (.27, 1.25), (.45, 1.245), (.72, 1.18), (.72, 1.13), (.45, 1.19)]; irC = surface("irC", "#B5651A", .5, 0.)
turn("irF", ip + ip[:1], im_, FULL, n=200)
blk = bpy.data.materials.new("pupil"); blk.use_nodes = True; base(blk).inputs["Base Color"].default_value = (.001, .001, .002, 1); base(blk).inputs["Roughness"].default_value = .6; base(blk).inputs["Specular IOR Level"].default_value = 0; disc("pup", .74, .01, blk, FULL, (0, 0, 1.10), n=64)

def cap(r0, z0, z1, n=14): h = z1 - z0; R = (r0 * r0 + h * h) / (2 * h); a = math.asin(r0 / R); return [(R * math.sin(a * i / n), z1 - R + R * math.cos(a * i / n)) for i in range(n + 1)]
co = cap(.665, 1.345, 1.64); ci = cap(.62, 1.345, 1.585); cg = addmat("cor", "#BFE4FF", .010, .30, 3., gloss=.16); cs = addmat("corS", "#BFE4FF", .30, .3)
turn("coF", co, cg, FULL, n=128)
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

