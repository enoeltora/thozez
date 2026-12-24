import bpy, math, json, random, sys, os
from mathutils import Vector, Matrix, Euler, Quaternion
P = "/home/claude/diam/"; FPS = 30; TOTAL = 44.4; NF = round(TOTAL * FPS); random.seed(4)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; col = sc.collection
FONT = bpy.data.fonts.load("/usr/share/fonts/truetype/google-fonts/ofl/archivoblack/ArchivoBlack-Regular.ttf")
def lin(h, k=1.0):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4) * k for x in c)
RED, BLK, WIN, WHT = "#E01A2A", "#0C0A0D", "#1C0409", "#F8F6F5"
CREAM, INK = "#FFFFFF", "#17131A"
clamp = lambda x, a=0., b=1.: max(a, min(b, x))
ss = lambda x: (lambda u: u * u * (3 - 2 * u))(clamp(x))
sss = lambda x: (lambda u: u ** 3 * (u * (u * 6 - 15) + 10))(clamp(x))
eout = lambda x: 1 - (1 - clamp(x)) ** 3
def back(x):   # overshoot 0 -> 1
    x = clamp(x); return 0 if x <= 0 else 1 + 2.4 * (x - 1) ** 3 + 1.4 * (x - 1) ** 2
# ---------- timeline ----------
L = [0, 3.5, 7.5, 11.5, 15.25, 40.15, 43.8]      # landings (station 0 starts at 0; 6 = copy of 0 for the loop)
FL = .8                                           # flight time before each landing
T_BR, T_GO, T_TU, T_EA = 29.2, 30.3, 31.4, 32.5      # brake, speed up, turn, Earth
def v4(t):
    def m(a, b, u): return a + (b - a) * ss(u)
    if t < T_GO: return m(13, 3, (t - T_BR) / .38)
    if t < T_TU: return m(3, 21, (t - T_GO) / .45)
    return m(21, 13, (t - T_TU) / 1.1)
DT = 1 / 600; X4 = [0.]; Q4 = [0.]; BX4 = [0.]; q_ = qv = bx_ = bv = 0.
for i in range(int((L[5] + 1 - L[4]) / DT)):
    t_ = L[4] + i * DT; a_ = (v4(t_ + DT) - v4(t_)) / DT; X4.append(X4[-1] + v4(t_) * DT)
    qv += (-121 * (q_ + .016 * a_) - 2 * .16 * 11 * qv) * DT; q_ = max(-.62, min(.62, q_ + qv * DT)); Q4.append(q_)
    bv += (-30 * (bx_ + .034 * a_) - 2 * .62 * 5.5 * bv) * DT; bx_ = max(-.1, min(.55, bx_ + bv * DT)); BX4.append(bx_)
def tab(T, t):
    if t < L[4]: return (t - L[4]) * 13 if T is X4 else 0.
    return T[min(len(T) - 1, int((t - L[4]) / DT + .5))]
turn = lambda t: ss((t - T_TU) / .4) * (1 - ss((t - T_TU - .65) / .55))
SX = [0, 44, 88, 132, 176, 0, 0]; SX[5] = 262 + X4[int((L[5] - L[4]) / DT)] - 45.5; SX[6] = SX[5] + 56
# ---------- materials ----------
def mat(name, c, r=.3, m=0., e=0., coat=.6):
    M = bpy.data.materials.new(name); M.use_nodes = True; b = M.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*lin(c), 1); b.inputs["Roughness"].default_value = r; b.inputs["Metallic"].default_value = m
    b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = .06
    if e: b.inputs["Emission Color"].default_value = (*lin(c), 1); b.inputs["Emission Strength"].default_value = e
    return M
mCREAM, mRED, mINK, mORG, mWHT = mat("cream", CREAM, .22, e=.22), mat("red", RED, .25, e=.3), mat("ink", INK, .22), mat("org", "#B9BCC4", .25, .6), mat("wht", "#FFFFFF", .3, e=.1)
class NT:
    def __init__(s, t): s.t = t; s.l = t.links
    def n(s, k, **kw):
        x = s.t.nodes.new(k)
        for a, v in kw.items(): setattr(x, a, v)
        return x
    def math(s, op, a, b=None, c=None):
        x = s.n("ShaderNodeMath", operation=op)
        for i, v in enumerate((a, b, c)):
            if v is None: continue
            if isinstance(v, (int, float)): x.inputs[i].default_value = v
            else: s.l.new(v, x.inputs[i])
        return x.outputs[0]
    def mix(s, f, a, b):
        x = s.n("ShaderNodeMix", data_type="RGBA")
        for i, v in ((0, f), (6, a), (7, b)):
            if isinstance(v, (int, float)): x.inputs[i].default_value = v
            elif isinstance(v, tuple): x.inputs[i].default_value = (*v, 1)
            else: s.l.new(v, x.inputs[i])
        return x.outputs[2]
    def srange(s, v, a, b, c=0., d=1.):
        x = s.n("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP"); s.l.new(v, x.inputs[0])
        for i, k in enumerate((a, b, c, d)): x.inputs[i + 1].default_value = k
        return x.outputs[0]
# colour flood shared by floor and backdrop: node group with animated colours, centre and radius
G = bpy.data.node_groups.new("flood", "ShaderNodeTree"); G.interface.new_socket("Color", in_out="OUTPUT", socket_type="NodeSocketColor"); g = NT(G)
cA, cB = g.n("ShaderNodeRGB", name="A"), g.n("ShaderNodeRGB", name="B"); cR = g.n("ShaderNodeValue", name="R"); cC = g.n("ShaderNodeCombineXYZ", name="C")
geo = g.n("ShaderNodeNewGeometry"); dv = g.n("ShaderNodeVectorMath", operation="DISTANCE"); g.l.new(geo.outputs["Position"], dv.inputs[0]); g.l.new(cC.outputs[0], dv.inputs[1])
df = g.math("SUBTRACT", cR.outputs[0], dv.outputs["Value"]); inn = g.srange(df, 0., .06); c0 = g.mix(inn, cA.outputs[0], cB.outputs[0])
rim = g.math("MULTIPLY", g.srange(df, 0., .05), g.math("SUBTRACT", 1., g.srange(df, .25, 1.4))); c1 = g.mix(g.math("MULTIPLY", rim, .75), c0, (1., 1., 1.))
go = g.n("NodeGroupOutput"); g.l.new(c1, go.inputs[0])
BALLP = g  # keep
def flood_mat(name, floor):
    M = bpy.data.materials.new(name); M.use_nodes = True; t = NT(M.node_tree); M.node_tree.nodes.clear(); out = t.n("ShaderNodeOutputMaterial")
    gr = t.n("ShaderNodeGroup"); gr.node_tree = G; ge = t.n("ShaderNodeNewGeometry"); em = t.n("ShaderNodeEmission")
    sx = t.n("ShaderNodeSeparateXYZ"); oc = t.n("ShaderNodeTexCoord"); t.l.new(oc.outputs["Object"], sx.inputs[0])
    if floor:
        b = t.n("ShaderNodeBsdfPrincipled"); t.l.new(gr.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .32; b.inputs["Specular IOR Level"].default_value = .35
        d = t.math("SQRT", t.math("ADD", t.math("POWER", sx.outputs[0], 2), t.math("POWER", sx.outputs[1], 2))); f = t.srange(d, 7., 17.)
        t.l.new(gr.outputs[0], em.inputs[0]); mx = t.n("ShaderNodeMixShader"); t.l.new(f, mx.inputs[0]); t.l.new(b.outputs[0], mx.inputs[1]); t.l.new(em.outputs[0], mx.inputs[2]); t.l.new(mx.outputs[0], out.inputs[0])
    else:
        k = t.srange(sx.outputs[2], 0., 32., 1., .72); t.l.new(gr.outputs[0], em.inputs[0]); t.l.new(k, em.inputs[1]); t.l.new(em.outputs[0], out.inputs[0])
    return M
def obj(name, data, m=None, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    o = bpy.data.objects.new(name, data); col.objects.link(o); o.location = loc; o.rotation_euler = rot
    if m: data.materials.clear(); data.materials.append(m)
    if parent: o.parent = parent
    return o
def empty(name, loc=(0, 0, 0), parent=None, rot=(0, 0, 0)): return obj(name, None, None, parent, loc, rot)
def smooth(o):
    for p_ in o.data.polygons: p_.use_smooth = True
    return o
def sphere(name, r, m, parent=None, loc=(0, 0, 0), seg=96):
    import bmesh; bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); return smooth(obj(name, me, m, parent, loc))
def lathe(name, prof, m, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), n=64):
    vs = [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z) for i in range(n) for r, z in prof]; k = len(prof)
    fs = [(i * k + j, ((i + 1) % n) * k + j, ((i + 1) % n) * k + j + 1, i * k + j + 1) for i in range(n) for j in range(k - 1)]
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.update(); return smooth(obj(name, me, m, parent, loc, rot))
def cube(name, s, m, parent=None, loc=(0, 0, 0), bev=.05, rot=(0, 0, 0)):
    x, y, z = [v / 2 for v in s]; me = bpy.data.meshes.new(name)
    me.from_pydata([(a * x, b * y, c * z) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)], [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    o = obj(name, me, m, parent, loc, rot)
    if bev: md = o.modifiers.new("b", "BEVEL"); md.width = bev; md.segments = 4; smooth(o); me.use_auto_smooth = True
    return o
_c = bpy.data.curves.new("cal", "FONT"); _c.body = "H"; _c.font = FONT; _c.size = 1; _o = bpy.data.objects.new("cal", _c); col.objects.link(_o); bpy.context.view_layer.update(); CAPK = max(v[1] for v in _o.bound_box); bpy.data.objects.remove(_o); print("CAPK", CAPK)
def text(name, s, h, m, parent=None, loc=(0, 0, 0), depth=.28, stand=True, align="CENTER", bev=.035, sp=.94):
    """chunky 3D text; h = cap height in units"""
    c = bpy.data.curves.new(name, "FONT"); c.body = s; c.font = FONT; c.size = h / CAPK; c.extrude = depth; c.bevel_depth = bev * h; c.bevel_resolution = 3; c.offset = -bev * h * .55
    c.align_x = align; c.space_character = sp; c.resolution_u = 8
    return obj(name, c, m, parent, loc, (math.pi / 2, 0, 0) if stand else (0, 0, 0))
def width(o):
    bpy.context.view_layer.update(); xs = [v[0] for v in o.bound_box]; return min(xs), max(xs)
def silver(name, tint="#FFFFFF"):
    M = mat(name, "#C9CCD4", .22, .85); q = NT(M.node_tree); b_ = M.node_tree.nodes["Principled BSDF"]; tc_ = q.n("ShaderNodeTexCoord"); a = q.n("ShaderNodeSeparateXYZ"); q.l.new(tc_.outputs["Reflection"], a.inputs[0]); g_ = q.n("ShaderNodeSeparateXYZ"); q.l.new(tc_.outputs["Generated"], g_.inputs[0])
    c_ = q.mix(q.srange(a.outputs[2], -.35, .55), (.16, .165, .18), (.80, .82, .86)); hor = q.math("SUBTRACT", 1., q.srange(q.math("ABSOLUTE", q.math("SUBTRACT", g_.outputs[1], .46)), .0, .34)); c_ = q.mix(q.math("MULTIPLY", hor, .5), c_, (.07, .07, .08)); c_ = q.mix(q.math("MULTIPLY", q.srange(g_.outputs[1], .55, 1.), .55), c_, (1., 1., 1.))
    q.l.new(c_, b_.inputs["Emission Color"]); b_.inputs["Emission Strength"].default_value = .62; return M
mSIL = silver("silver")
# ---------- floor, backdrop, light ----------
RIG = empty("rig")
me = bpy.data.meshes.new("floor"); me.from_pydata([(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], [], [(0, 1, 2, 3)]); obj("floor", me, flood_mat("floorm", True), RIG)
dome = sphere("dome", 52, flood_mat("domem", False), RIG, seg=64)
wd = bpy.data.worlds.new("w"); sc.world = wd; wd.use_nodes = True; wt_ = NT(wd.node_tree); bg = wd.node_tree.nodes["Background"]
wc = wt_.n("ShaderNodeRGB", name="W"); tc = wt_.n("ShaderNodeTexCoord"); sz = wt_.n("ShaderNodeSeparateXYZ"); wt_.l.new(tc.outputs["Generated"], sz.inputs[0])
wt_.l.new(wt_.mix(wt_.srange(sz.outputs[2], -.1, .9), wc.outputs[0], (1., 1., 1.)), bg.inputs[0]); bg.inputs[1].default_value = .62
YAW = empty("yaw", (0, 0, 0), RIG)
def light(n, typ, loc, tgt, e, size, c=(1, 1, 1)):
    d = bpy.data.lights.new(n, typ); d.energy = e; d.color = c
    if typ == "AREA": d.size = size
    if typ == "SUN": d.angle = size; d.use_contact_shadow = True; d.shadow_cascade_max_distance = 40; d.shadow_cascade_count = 4
    o = bpy.data.objects.new(n, d); col.objects.link(o); o.parent = YAW; o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return o
light("key", "SUN", (-5, -7, 10), (0, 0, 0), 2.7, math.radians(9)); rl = light("rim", "AREA", (6, 6, 5), (0, 0, 1), 520, 4); rl.data.specular_factor = .15
RR = light("redrim", "AREA", (-6, 5, 4), (0, 0, 1), 0, 4, (1, .06, .09)); RR.data.specular_factor = .4
# ---------- chrome ball: procedural studio reflections, red enamel band ----------
MB = bpy.data.materials.new("chrome"); MB.use_nodes = True; t = NT(MB.node_tree); MB.node_tree.nodes.clear(); out = t.n("ShaderNodeOutputMaterial"); em = t.n("ShaderNodeEmission")
rf = t.n("ShaderNodeTexCoord"); rot = t.n("ShaderNodeVectorRotate", rotation_type="Z_AXIS", name="YAWN"); t.l.new(rf.outputs["Reflection"], rot.inputs["Vector"]); s3 = t.n("ShaderNodeSeparateXYZ"); t.l.new(rot.outputs[0], s3.inputs[0])
flo = t.n("ShaderNodeRGB", name="F"); x_, y_, z_ = s3.outputs
floorc = t.mix(t.srange(z_, -1., -.72, .0, 1.), t.mix(.75, flo.outputs[0], (0, 0, 0)), flo.outputs[0])     # own contact shadow under the ball
floorc = t.mix(t.srange(z_, -.28, -.02, 0., .85), floorc, (.012, .01, .014))                             # dark horizon line
sky = t.mix(t.srange(z_, .0, .55), t.mix(.45, flo.outputs[0], (.02, .02, .03)), (.80, .82, .86))
def box_(cx, wx, cz, wz):
    a = t.math("SUBTRACT", 1., t.srange(t.math("ABSOLUTE", t.math("SUBTRACT", x_, cx)), wx * .86, wx)); b = t.math("SUBTRACT", 1., t.srange(t.math("ABSOLUTE", t.math("SUBTRACT", z_, cz)), wz * .86, wz)); return t.math("MULTIPLY", a, b)
sky = t.mix(box_(-.55, .26, .52, .30), sky, (2.6, 2.6, 2.6)); sky = t.mix(box_(.62, .10, .45, .36), sky, (1.8, 1.8, 1.8))
c = t.mix(t.srange(z_, -.012, .012), floorc, sky); fr = t.n("ShaderNodeLayerWeight"); fr.inputs[0].default_value = .22; c = t.mix(t.math("MULTIPLY", fr.outputs["Facing"], .35), c, (1., 1., 1.))
ob = t.n("ShaderNodeSeparateXYZ"); t.l.new(rf.outputs["Object"], ob.inputs[0]); nz = t.math("ABSOLUTE", ob.outputs[2])
band = t.math("SUBTRACT", 1., t.srange(nz, .125, .15)); edge = t.math("SUBTRACT", t.math("SUBTRACT", 1., t.srange(nz, .165, .185)), band)
bc = t.mix(.72, c, lin(RED)); c = t.mix(band, c, bc); c = t.mix(t.math("MAXIMUM", edge, 0.), c, (.02, .02, .02))
t.l.new(c, em.inputs[0]); t.l.new(em.outputs[0], out.inputs[0])
BALL = sphere("ball", 1., MB, seg=128)
trailm = mat("trail", "#FFFFFF", .4, e=.5)
# ================= STATIONS =================
ANIM = []            # objects whose transform is baked
ST = [empty(f"st{k}", (SX[k], 0, 0)) for k in range(7)]
ST[5].rotation_euler = (0, 0, 0); ST[6].rotation_euler = (0, 0, -math.pi / 2)
R0 = .25
# ---- 0 / 6: DIAM? flips into SALAH; the chrome ball is the dot of the question mark
WH = .84; AB = {}; LAY = {}
def flipword(S, tag):
    H = WH; A_, B_ = "DIAM?", "SALAH"; piv = []; X = 0; W = []
    for i in range(5):
        a = text(f"{tag}a{i}", A_[i], H, mCREAM, None, depth=.2); b = text(f"{tag}b{i}", B_[i], H, mRED, None, depth=.2)
        wa, wb = width(a), width(b); W.append((a, b, wa, wb, max(wa[1] - wa[0], wb[1] - wb[0])))
    def lay(j):
        ws_ = [w[j][1] - w[j][0] for w in W]; x_ = -(sum(ws_) + 4 * .07) / 2; o_ = []
        for w_ in ws_: o_.append(x_ + w_ / 2); x_ += w_ + .07
        return o_
    XA, XB = lay(2), lay(3); LAY[tag] = (XA, XB); tot = 2 * abs(XA[0]); dot = None
    for i, (a, b, wa, wb, w) in enumerate(W):
        e = empty(f"{tag}p{i}", (XA[i], 0, H / 2), S)
        a.parent = e; a.location = (-(wa[0] + wa[1]) / 2, -.22, -H / 2); b.parent = e; b.location = (-(wb[0] + wb[1]) / 2, .22, H / 2); b.rotation_euler = (math.pi / 2 + math.pi, 0, 0)
        if i == 4:      # remove the dot of "?": the ball takes its place
            bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(a.evaluated_get(dg)); zs = [v.co.y for v in me.vertices]
            import bmesh; bm = bmesh.new(); bm.from_mesh(me); rm = [v for v in bm.verts if v.co.y < H * .30]; dx = [v.co.x for v in rm]; dot = ((min(dx) + max(dx)) / 2 + a.location.x + XA[i])
            bmesh.ops.delete(bm, geom=rm, context="VERTS"); bm.to_mesh(me); bm.free(); q = obj(f"{tag}q", me, mCREAM, e, a.location, a.rotation_euler); bpy.data.objects.remove(a)
        piv.append(e)
    k = text(f"{tag}k", "KAMU", 1.02, mSIL, S, (0, 0, WH + .24), depth=.2); piv.append(k); AB[tag] = W; return piv, dot, tot
P0, DOT, WTOT = flipword(ST[0], "w"); P6, _, _ = flipword(ST[6], "z"); DOTP = Vector((DOT, -.22, R0))
# ---- 1: globe spinning, chrome ball carried on the equator at Indonesia, toy jet overtaken (true 900 : 1670 ratio)
GC = Vector((0, 1.6, 3.55)); GR = 1.95; gl = empty("globe", GC, ST[1]); MG = mat("globe", CREAM, .25); nt = NT(MG.node_tree); b = MG.node_tree.nodes["Principled BSDF"]
im = nt.n("ShaderNodeTexImage"); im.image = bpy.data.images.load(P + "land.png"); im.image.colorspace_settings.name = "Non-Color"; tcn = nt.n("ShaderNodeTexCoord")
im.projection = "FLAT"; eq = nt.n("ShaderNodeCombineXYZ"); sp = nt.n("ShaderNodeSeparateXYZ"); nn = nt.n("ShaderNodeVectorMath", operation="NORMALIZE"); nt.l.new(tcn.outputs["Object"], nn.inputs[0]); nt.l.new(nn.outputs[0], sp.inputs[0])
nt.l.new(nt.math("ADD", nt.math("DIVIDE", nt.math("ARCTAN2", sp.outputs[1], sp.outputs[0]), 2 * math.pi), .5), eq.inputs[0]); nt.l.new(nt.math("ADD", nt.math("DIVIDE", nt.math("ARCSINE", sp.outputs[2]), math.pi), .5), eq.inputs[1]); nt.l.new(eq.outputs[0], im.inputs[0])
lm = nt.srange(im.outputs[0], .42, .58); lat = nt.math("ABSOLUTE", sp.outputs[2]); nz_ = nt.n("ShaderNodeTexNoise"); nz_.inputs["Scale"].default_value = 3.2; nz_.inputs["Detail"].default_value = 6; nt.l.new(tcn.outputs["Object"], nz_.inputs["Vector"])
landc = nt.mix(nt.srange(nz_.outputs[0], .42, .62), lin("#2E8B3D"), lin("#C9A45C")); landc = nt.mix(nt.srange(lat, .86, .93), landc, (.9, .93, .96)); sea = nt.mix(nt.srange(nz_.outputs[0], .35, .7), lin("#0A3F9E"), lin("#1673D6"))
gc = nt.mix(lm, sea, landc); nt.l.new(gc, b.inputs["Base Color"]); nt.l.new(gc, b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .28; nt.l.new(nt.math("ADD", .16, nt.math("MULTIPLY", lm, .5)), b.inputs["Roughness"]); bp = nt.n("ShaderNodeBump"); bp.inputs["Strength"].default_value = .35; bp.inputs["Distance"].default_value = .05; nt.l.new(nt.math("MULTIPLY", lm, nz_.outputs[0]), bp.inputs["Height"]); nt.l.new(bp.outputs[0], b.inputs["Normal"])
GLOBE = sphere("globes", GR, MG, gl, seg=512)
import numpy as np
iw, ih = im.image.size; px = np.array(im.image.pixels[:], np.float32).reshape(ih, iw, -1)[:, :, 0]; vs_ = GLOBE.data.vertices; co = np.empty(len(vs_) * 3, np.float32); vs_.foreach_get("co", co); co = co.reshape(-1, 3); rr_ = np.linalg.norm(co, axis=1, keepdims=True); nn_ = co / rr_
uu = ((np.arctan2(nn_[:, 1], nn_[:, 0]) / (2 * np.pi) + .5) * (iw - 1)).astype(int); vv = ((np.arcsin(np.clip(nn_[:, 2], -1, 1)) / np.pi + .5) * (ih - 1)).astype(int); co = nn_ * (GR + .045 * np.clip((px[vv, uu] - .3) / .4, 0, 1))[:, None]; vs_.foreach_set("co", co.astype(np.float32).ravel()); GLOBE.data.update()
MC = bpy.data.materials.new("cloud"); MC.use_nodes = True; q_ = NT(MC.node_tree); cb = MC.node_tree.nodes["Principled BSDF"]; tq = q_.n("ShaderNodeTexCoord"); mp_ = q_.n("ShaderNodeMapping"); mp_.inputs["Scale"].default_value = (1, 1, 2.2); q_.l.new(tq.outputs["Object"], mp_.inputs[0]); n1 = q_.n("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 1.5; n1.inputs["Detail"].default_value = 8; n1.inputs["Distortion"].default_value = .8; q_.l.new(mp_.outputs[0], n1.inputs["Vector"])
cb.inputs["Base Color"].default_value = (1, 1, 1, 1); cb.inputs["Emission Color"].default_value = (1, 1, 1, 1); cb.inputs["Emission Strength"].default_value = .25; lw = q_.n("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .5; q_.l.new(q_.math("MULTIPLY", q_.srange(n1.outputs[0], .54, .70, 0., .85), q_.srange(lw.outputs["Facing"], .45, .8, 1., 0.)), cb.inputs["Alpha"]); MC.blend_method = "BLEND"; MC.shadow_method = "NONE"; MC.show_transparent_back = False; CLOUD = sphere("clouds", GR + .085, MC, gl, seg=128)
lathe("gstand", [(0, 0), (.9, 0), (.92, .05), (.88, .1), (.16, .16), (.1, .3), (.1, 1.62)], mINK, ST[1], (0, 1.6, 0))
def ring(name, r, th, m, parent, loc=(0, 0, 0), rot=(0, 0, 0)):
    c = bpy.data.curves.new(name, "CURVE"); c.dimensions = "3D"; s = c.splines.new("POLY"); n = 160; s.points.add(n - 1)
    for i in range(n): s.points[i].co = (r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), 0, 1)
    s.use_cyclic_u = True; c.bevel_depth = th; c.bevel_resolution = 3; return obj(name, c, m, parent, loc, rot)
JET = empty("jet", (0, 0, 0), gl); JB = empty("jetb", (0, 0, 0), JET)
lathe("fus", [(0, -.52), (.03, -.5), (.075, -.3), (.095, -.05), (.095, .25), (.07, .42), (.03, .5), (0, .52)], mWHT, JB, rot=(-math.pi / 2, 0, 0), n=32)
def slab(name, pts, th, m, parent, loc=(0, 0, 0), rot=(0, 0, 0)):
    c = bpy.data.curves.new(name, "CURVE"); c.dimensions = "2D"; c.fill_mode = "BOTH"; s = c.splines.new("POLY"); s.points.add(len(pts) - 1)
    for i, p_ in enumerate(pts): s.points[i].co = (p_[0], p_[1], 0, 1)
    s.use_cyclic_u = True; c.extrude = th; c.bevel_depth = th * .5; return obj(name, c, m, parent, loc, rot)
slab("wing", [(-.62, -.16), (-.62, -.06), (-.07, .2), (.07, .2), (.62, -.06), (.62, -.16), (.07, -.02), (-.07, -.02)], .012, mWHT, JB); slab("tail", [(-.22, -.5), (-.22, -.43), (0, -.32), (.22, -.43), (.22, -.5), (0, -.45)], .009, mWHT, JB, (0, 0, .03)); slab("fin", [(-.5, 0), (-.28, .02), (-.44, .26), (-.52, .26)], .009, mINK, JB, (0, 0, .05), (math.pi / 2, 0, math.pi / 2))
N1 = text("n1", "1.670", 1.02, mSIL, ST[1], (0, -1.05, .62), .2); N1b = text("n1b", "KM/JAM", .42, mINK, ST[1], (0, -1.05, 0), .1)
# ---- 2: the Sun, a white track; the ball races round it
SUNC = Vector((0, 2.4, 4.35)); mSUN = mat("sun", "#FF1E2C", .35, e=1.0); qs = NT(mSUN.node_tree); sb = mSUN.node_tree.nodes["Principled BSDF"]; ts = qs.n("ShaderNodeTexCoord"); ns = qs.n("ShaderNodeTexNoise", noise_dimensions="4D", name="SN"); ns.inputs["Scale"].default_value = 2.6; ns.inputs["Detail"].default_value = 7; ns.inputs["Distortion"].default_value = 1.1; qs.l.new(ts.outputs["Object"], ns.inputs["Vector"])
fs = qs.n("ShaderNodeLayerWeight"); fs.inputs[0].default_value = .4; cs = qs.mix(qs.srange(ns.outputs[0], .34, .56), lin("#D92B00"), lin("#FF8A0A")); cs = qs.mix(qs.srange(ns.outputs[0], .55, .72), cs, lin("#FFE27A")); cs = qs.mix(qs.math("MULTIPLY", fs.outputs["Facing"], .7), cs, lin("#FF4A00")); qs.l.new(cs, sb.inputs["Emission Color"]); sb.inputs["Emission Strength"].default_value = 1.05; sb.inputs["Base Color"].default_value = (0, 0, 0, 1); sb.inputs["Coat Weight"].default_value = 0; sb.inputs["Specular IOR Level"].default_value = 0
SUNO = sphere("suno", 1.45, mSUN, ST[2], SUNC, 128)
MH = bpy.data.materials.new("halo"); MH.use_nodes = True; qh = NT(MH.node_tree); MH.node_tree.nodes.clear(); ho = qh.n("ShaderNodeOutputMaterial"); he = qh.n("ShaderNodeEmission"); htr = qh.n("ShaderNodeBsdfTransparent"); hm = qh.n("ShaderNodeMixShader"); htc = qh.n("ShaderNodeTexCoord"); hl = qh.n("ShaderNodeVectorMath", operation="LENGTH"); qh.l.new(htc.outputs["Object"], hl.inputs[0]); he.inputs[0].default_value = (1, .22, .03, 1); he.inputs[1].default_value = 1.0
qh.l.new(qh.math("MULTIPLY", qh.math("POWER", qh.srange(hl.outputs["Value"], 1.35, 3.0, 1., 0.), 2.2), .75), hm.inputs[0]); qh.l.new(htr.outputs[0], hm.inputs[1]); qh.l.new(he.outputs[0], hm.inputs[2]); qh.l.new(hm.outputs[0], ho.inputs[0]); MH.blend_method = "BLEND"; MH.shadow_method = "NONE"
hme = bpy.data.meshes.new("halo"); hme.from_pydata([(-3, 0, -3), (3, 0, -3), (3, 0, 3), (-3, 0, 3)], [], [(0, 1, 2, 3)]); HALO = obj("halo", hme, MH, ST[2], SUNC + Vector((0, .6, 0))); TR = 2.75; TRK = empty("trk", SUNC, ST[2], (math.radians(13), math.radians(-7), 0)); ring("track", TR, .035, mSIL, TRK)
def trail(name, pts, th, m, parent, loc=(0, 0, 0)):
    c = bpy.data.curves.new(name, "CURVE"); c.dimensions = "3D"; s = c.splines.new("POLY"); s.points.add(len(pts) - 1)
    for i, p_ in enumerate(pts): s.points[i].co = (*p_, 1); s.points[i].radius = 1
    c.bevel_depth = th; c.bevel_resolution = 3; c.use_fill_caps = True; c.bevel_factor_mapping_start = c.bevel_factor_mapping_end = "SPLINE"; return obj(name, c, m, parent, loc)
REV = 2.25; T2 = trail("t2", [(TR * math.cos(a), TR * math.sin(a), 0) for a in [(-.5 + 2 * REV * i / 500) * math.pi for i in range(501)]], .09, mCREAM, TRK)
N2 = text("n2", "107", 1.5, mSIL, ST[2], (0, -1.6, 1.62), .24); N2c = text("n2c", ".000", .98, mSIL, ST[2], (0, -1.6, .58), .2); N2b = text("n2b", "KM/JAM", .4, mRED, ST[2], (0, -1.6, 0), .1)
# ---- 3: galaxy of beads seen from above; the number lies on the floor
GAL = empty("gal", (0, 1.7, .95), ST[3], (math.radians(-14), 0, 0)); GS = empty("gs", (0, 0, 0), GAL)
def beads(name, n, cfun, m):
    import bmesh; bm = bmesh.new(); 
    for i in range(n):
        p_, r = cfun(i); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r, matrix=Matrix.Translation(p_))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); return smooth(obj(name, me, m, GS))
def arm(i, lo=.35, hi=3.35):
    u = random.random() ** .75; r = lo + (hi - lo) * u; a = math.pi * (i % 2) + 3.6 * math.log(r / .35 + .35) + random.gauss(0, .26) * (1.1 - .5 * u); return Vector((r * math.cos(a), r * math.sin(a), random.gauss(0, .07) * (1.3 - u))), random.uniform(.016, .05) * (1.15 - .35 * u)
def core(i): v = Vector([random.gauss(0, 1) for _ in range(3)]).normalized() * abs(random.gauss(0, .3)); v.z *= .7; return v, random.uniform(.03, .075)
beads("g1", 1100, arm, mat("b1", "#FFE9C9", .4, e=1.1)); beads("g2", 900, arm, mat("b2", "#FF4F9A", .4, e=1.0)); beads("g3", 600, arm, mat("b3", "#4FA8FF", .4, e=1.0)); beads("g4", 330, core, mat("b4", "#FFC65A", .4, e=1.7))
GRR = 2.55; T3 = trail("t3", [(GRR * math.cos(a), GRR * math.sin(a), .12) for a in [(-1.15 + 1.5 * i / 300) * math.pi for i in range(301)]], .05, trailm, GAL)
N3 = text("n3", "828.000", .84, mSIL, ST[3], (0, -2.75, .2), .2, stand=False); N3b = text("n3b", "KM/JAM", .4, mRED, ST[3], (0, -3.5, .1), .1, stand=False)
# ---- 4: a tray gliding at constant speed; ball, full glass of water and STABIL stand perfectly still while the floor rushes past
TRZ = 1.25; TRAY = empty("tray", (0, 0, TRZ), ST[4]); WRD = empty("wrd", (0, 0, 0), ST[4]); mWAL = mat("wall", "#D9DADF", .4); mCUS = mat("cus", "#C41424", .45, coat=.2)
cube("tr", (5.2, 2.5, .2), mWHT, TRAY, (0, 0, .28), .09); cube("trr", (5.24, .06, .09), mRED, TRAY, (0, -1.25, .28), .02)
cube("sc", (1.2, 1.15, .3), mCUS, TRAY, (-1.35, -.3, .63), .13); cube("sb", (.3, 1.12, 1.55), mCUS, TRAY, (-2.02, -.3, 1.38), .14, (0, math.radians(-9), 0)); cube("sh", (.32, .8, .42), mWHT, TRAY, (-2.13, -.3, 2.08), .12, (0, math.radians(-9), 0))
cube("sl", (.7, .8, .14), mSIL, TRAY, (-1.35, -.3, .44), .04); cube("sa", (1.05, .1, .1), mSIL, TRAY, (-1.4, .36, 1.12), .04)
lathe("tb", [(0, 0), (.34, 0), (.34, .05), (.06, .09), (.05, .46), (.66, .47), (.69, .50), (.66, .53), (0, .53)], mSIL, TRAY, (1.3, -.35, .38))
CAB = empty("cab", (0, 0, .38), TRAY)
def rrect(w_, h_, r_, n=8, top=False):
    o_ = []
    for cx, cz, a0 in ((w_ / 2 - r_, h_ / 2 - r_, 0), (-w_ / 2 + r_, h_ / 2 - r_, 90), (-w_ / 2 + r_, -h_ / 2 + r_, 180), (w_ / 2 - r_, -h_ / 2 + r_, 270)):
        for i in range(n + 1): an = math.radians(a0 + 90 * i / n); o_.append((cx + r_ * math.cos(an), cz + r_ * math.sin(an)))
    return o_
slab("wall", rrect(5.2, 3.5, .4), .06, mWAL, CAB, (0, 1.05, 1.75), (math.pi / 2, 0, 0)); cube("bin", (5.0, .85, .5), mWHT, CAB, (0, .72, 3.18), .2); cube("strp", (5.0, .05, .1), mRED, CAB, (0, .96, .95), .02)
MSK = bpy.data.materials.new("sky"); MSK.use_nodes = True; qk = NT(MSK.node_tree); MSK.node_tree.nodes.clear(); ko = qk.n("ShaderNodeOutputMaterial"); ke = qk.n("ShaderNodeEmission"); kc = qk.n("ShaderNodeNewGeometry"); km = qk.n("ShaderNodeMapping", name="MV"); km.inputs["Scale"].default_value = (.32, 1, 1.5); qk.l.new(kc.outputs["Position"], km.inputs[0]); kn = qk.n("ShaderNodeTexNoise"); kn.inputs["Scale"].default_value = 1.2; kn.inputs["Detail"].default_value = 5; qk.l.new(km.outputs[0], kn.inputs["Vector"])
qk.l.new(qk.mix(qk.srange(kn.outputs[0], .46, .66), lin("#2F8DF0"), (1., 1., 1.)), ke.inputs[0]); qk.l.new(ke.outputs[0], ko.inputs[0])
for i, wx in enumerate((-1.45, 0, 1.45)):
    slab(f"wf{i}", rrect(.98, 1.3, .36), .05, mSIL, CAB, (wx, .95, 2.05), (math.pi / 2, 0, 0)); slab(f"wp{i}", rrect(.78, 1.1, .3), .02, MSK, CAB, (wx, .88, 2.05), (math.pi / 2, 0, 0))
GLS = empty("gls", (1.3, -.35, .91), TRAY); GLS.scale = (1.5, 1.5, 1.5)
mGL = bpy.data.materials.new("glass"); mGL.use_nodes = True; b = mGL.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (.75, .85, .95, 1); b.inputs["Alpha"].default_value = .28; b.inputs["Roughness"].default_value = .05; mGL.blend_method = "BLEND"; mGL.shadow_method = "HASHED"; mGL.show_transparent_back = False
mWAT = mat("water", "#1B8CFF", .05, e=.25); lathe("gl", [(.26, 0), (.33, .82)], mGL, GLS); lathe("glr", [(.325, .82), (.345, .835), (.325, .85)], mWHT, GLS); WAT = lathe("wat", [(0, .03), (.245, .03), (.292, .56), (.2, .56), (.1, .56), (0, .56)], mWAT, GLS)
WAT.shape_key_add(name="B"); KX = WAT.shape_key_add(name="X"); KY = WAT.shape_key_add(name="Y")
for i, v_ in enumerate(WAT.data.vertices):
    if v_.co.z > .5: KX.data[i].co.z += v_.co.x; KY.data[i].co.z += v_.co.y
for k_ in (KX, KY): k_.slider_min = -1; k_.slider_max = 1
DRP = [sphere(f"dr{i}", random.Random(i).uniform(.035, .075), mWAT, ST[4], seg=20) for i in range(9)]
WORD = {}
def words(n, h, a_, b_, m, loc=(0, -1.45, .02)):
    o = text("wd" + n, n, h, m, WRD, loc, depth=.16); w = width(o); W_ = w[1] - w[0]; f_ = min(1, 4.3 / W_); o.location.x = loc[0] - (w[0] + w[1]) / 2 * f_; WORD[o.name] = (a_, b_, f_); return o
words("KENAPA?", .92, 15.55, 17.3, mRED); words("900", .9, 19.5, 28.9, mINK, (-.98, -1.45, .02)); words("KM/JAM", .32, 19.7, 28.9, mRED, (1.22, -1.45, .02))
words("NGEREM!", .9, T_BR + .02, T_GO, mRED); words("NGEBUT!", .9, T_GO + .04, T_TU, mINK); words("BELOK!", .95, T_TU + .04, T_EA, mRED); words("STABIL", .98, 33.3, 99, mRED)
ER = empty("er", (0, 3.4, 3.0), TRAY); ES = bpy.data.objects.new("es", GLOBE.data); col.objects.link(ES); ES.parent = ER; EC = bpy.data.objects.new("ec", CLOUD.data); col.objects.link(EC); EC.parent = ER
VT4 = 13.0   # tray speed (units/s)
random.seed(9)
dm = mat("dash", "#CFCAC0", .5); PIL = []
for i in range(155): cube(f"d{i}", (1.1, .16, .02), mRED if i % 4 == 0 else dm, ST[4], (-6 + i * 2.6, -2.1, .012), 0); cube(f"e{i}", (1.1, .16, .02), dm, ST[4], (-6 + i * 2.6, 2.4, .012), 0)
for i in range(78): h = random.uniform(1.0, 2.6); cube(f"pl{i}", (.55, .55, h), random.choice([mRED, mINK, mORG, mGL, mGL]), ST[4], (-4 + i * 5.1, 6.2 + 1.6 * (i % 2), h / 2), .08)
# ---- 5: Indonesia as a relief; the camera chases the ball from Sabang to Merauke towards the giant 5.290
geo_ = json.load(open(P + "idn.json")); MS = .56; LON0, LAT0 = 118., -2.4
def mp(lon, lat): return ((lon - LON0) * MS, (lat - LAT0) * MS)
def land(name, polys, m, th):
    c = bpy.data.curves.new(name, "CURVE"); c.dimensions = "2D"; c.fill_mode = "BOTH"; c.extrude = th; c.bevel_depth = .03; c.bevel_resolution = 2; c.offset = -.02
    for r in polys:
        q = [mp(*x) for x in r[:-1]]; s = c.splines.new("POLY"); s.points.add(len(q) - 1); s.use_cyclic_u = True
        for i, p_ in enumerate(q): s.points[i].co = (*p_, 0, 1)
    return obj(name, c, m, ST[5], (0, 0, th))
IDN = land("idn", geo_["idn"], mCREAM, .16); NB = land("nb", geo_["nb"], mat("nbm", "#8E0A16", .5), .05)
KEYC = [(95.32, 5.7), (98.6, 3.0), (101.8, .1), (104.6, -2.6), (106.9, -5.4), (110.4, -7.1), (113.8, -7.6), (117.2, -6.4), (120.2, -4.2), (123.5, -3.6), (128.5, -3.9), (133.5, -4.2), (137.4, -6.2), (140.4, -8.45)]
KP = [Vector((*mp(*k), .36 + R0 * .62)) for k in KEYC]
def cr(p_, u):
    n = len(p_) - 1; x = clamp(u) * n; i = min(int(x), n - 1); f = x - i; a, b, c, d = p_[max(i - 1, 0)], p_[i], p_[i + 1], p_[min(i + 2, n)]
    return .5 * ((2 * b) + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3)
TP = [cr(KP, i / 400) for i in range(401)]; T5 = trail("t5", [(p_.x, p_.y, .40) for p_ in TP], .075, mINK, ST[5])
XE = KP[-1].x; YE = KP[-1].y
N5 = empty("n5", (XE + 6.2, 0, 0), ST[5], (0, 0, -math.pi / 2)); n5 = text("n5t", "5.290", 3.4, mSIL, N5, (0, 0, 0), .35, sp=1.0); n5b = text("n5b", "KM", 1.0, mCREAM, N5, (0, -1.6, 0), .16)
lb1 = text("lb1", "SABANG", .42, mCREAM, ST[5], (KP[0].x + .1, KP[0].y - 1.25, .05), .05, stand=False); lb1.rotation_euler = (0, 0, -math.pi / 2); lb2 = text("lb2", "MERAUKE", .42, mCREAM, ST[5], (XE - 1.0, YE - 1.35, .05), .05, stand=False); lb2.rotation_euler = (0, 0, -math.pi / 2)
bpy.context.view_layer.update()
# x position (letter frame) of the hole of the "0" in 5.290: the last glyph
dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(n5.evaluated_get(dg)); xs = max(v.co.x for v in me.vertices); q = text("tmp0", "0", 3.4, mCREAM, None, depth=.35, sp=1.0); w0 = width(q); bpy.data.objects.remove(q); ZX = xs - (w0[1] - w0[0]) / 2
ZERO = N5.matrix_world @ Vector((ZX, 0, 1.70)); print("ZERO", ZERO, "DOT", DOTP, "W", WTOT)
# ================= ball path =================
def s_(k, v): return ST[k].matrix_world @ Vector(v)
def globe_ang(t): return -math.pi / 2 - .35 + 2 * math.pi * ss2(t)       # longitude of the ball seen from above
W1 = 2 * math.pi / 3.55
def ga(t): return -math.pi / 2 - .55 + W1 * (t - L[1])                    # constant spin
def gpos(t, r=GR + .36): a = ga(t); return s_(1, GC + Vector((r * math.cos(a), r * math.sin(a), 0)))
def orb(t): return (-.5 + 2 * REV * clamp((t - L[2]) / (L[3] - FL - L[2]))) * math.pi
def opos(t): a = orb(t); return TRK.matrix_world @ Vector((TR * math.cos(a), TR * math.sin(a), .0))
def gaa(t): return (-1.15 + 1.5 * clamp((t - L[3]) / (L[4] - FL - L[3]))) * math.pi
def g3(t): a = gaa(t); return GAL.matrix_world @ Vector((GRR * math.cos(a), GRR * math.sin(a), .12))
def trayx(t): return tab(X4, t)
def tmat(t): return ST[4].matrix_world @ Matrix.Translation((trayx(t), 0, TRZ)) @ Euler((.2 * turn(t), 0, .36 * turn(t))).to_matrix().to_4x4()
def b4(t): return tmat(t) @ Vector((-1.32 + tab(BX4, t), -.3 - .16 * turn(t - .08), .79 + .45))
M0, M1 = L[5], L[6] - .95
def mu(t): return ss((t - M0 - .1) / (M1 - M0 - .1)) * .75 + .25 * clamp((t - M0 - .1) / (M1 - M0 - .1))
def b5(t): return ST[5].matrix_world @ cr(KP, mu(t))
RB = [R0, .30, .30, .20, .46, R0 * .62, R0]
def b0(t):
    if t < 1.45: return s_(0, DOTP + Vector((.012 * math.sin(t * 50) * ss((t - .9) / .5), 0, 0)))
    a, b = DOTP, Vector((DOT - 1.2, -1.75, R0))                         # kicked out by the flip, bounces in front of SALAH
    u = clamp((t - 1.45) / .55); p_ = a.lerp(b, u); p_.z = R0 + 4 * 1.25 * u * (1 - u)
    if t > 2.0: v = clamp((t - 2.0) / .35); p_.z = R0 + 4 * .28 * v * (1 - v); p_.x += .25 * v
    return s_(0, p_)
POS = [b0, gpos, opos, g3, b4, b5, lambda t: s_(6, DOTP)]
def ball(t):
    for k in range(1, 7):
        if L[k] - FL <= t < L[k]:
            u = (t - (L[k] - FL)) / FL; a = POS[k - 1](L[k] - FL); b = POS[k](L[k]); e = u * .55 + .45 * sss(u) if k != 6 else ss(u) * .6 + .4 * u
            p_ = a.lerp(b, e)
            if k == 6:                                                   # through the hole of the zero, then drop onto the dot
                z = ZERO; m = .52; q0, q1 = (a, z) if u < m else (z, b); v = u / m if u < m else (u - m) / (1 - m)
                p_ = q0.lerp(q1, v); p_.z = (a.z + (z.z - a.z) * math.sin(v * math.pi / 2)) if u < m else z.z + (b.z - z.z) * v * v
            else: p_.z += 4 * [0, 2.4, 1.6, 2.6, 2.2, 2.4][k] * u * (1 - u)
            return p_, RB[k - 1] + (RB[k] - RB[k - 1]) * ss(u), k - 1
    k = max(i for i in range(7) if L[i] <= t + 1e-9); return POS[k](t), RB[k], k
# ================= camera =================
# per station: (cam from, target from, cam to, target to, lens from, lens to) in station space, y = depth
CAMS = [((.5, -9.0, 1.5), (0, 0, 1.6), (-.2, -8.4, 1.9), (0, 0, 1.45), 33, 33),
        ((1.7, -8.8, 1.7), (0, .6, 2.6), (-1.2, -9.4, 2.9), (0, .6, 2.5), 32, 32),
        ((-2.0, -9.6, 1.4), (0, .5, 2.9), (1.6, -10.2, 3.6), (0, .4, 2.8), 32, 32),
        ((.4, -5.6, 9.3), (0, .0, .3), (-.5, -4.7, 10.4), (0, -.35, .2), 33, 33),
        ((1.2, -9.8, 1.5), (0, 0, 1.3), (-1.4, -9.2, 2.3), (0, 0, 1.2), 32, 32), None, None]
def rel(k, v, t):
    if k == 4: v = Vector(v) + Vector((trayx(t), 0, 0))
    return ST[k].matrix_world @ Vector(v)
C4 = [(15.25, (1.2, -9.7, 2.3), (0, 0, 2.2)), (17.3, (.6, -9.7, 2.5), (0, 0, 2.35)), (19.4, (-1.0, -9.5, 2.8), (0, 0, 2.5)), (21.5, (-.5, -9.0, 2.7), (.1, 0, 2.5)), (22.7, (1.9, -4.9, 3.35), (1.0, -.3, 2.75)), (23.8, (1.5, -4.7, 3.2), (.95, -.3, 2.75)), (25.0, (-.7, -5.1, 3.1), (-1.0, -.3, 2.6)), (26.8, (-.2, -5.2, 2.9), (-.95, -.3, 2.6)),
      (28.5, (1.1, -9.6, 2.6), (0, 0, 2.45)), (31.4, (.1, -9.3, 2.5), (0, 0, 2.4)), (32.5, (-.4, -9.7, 2.6), (0, 0, 2.5)), (34.0, (-1.1, -10.2, 2.7), (0, .4, 2.75)), (39.35, (1.2, -9.7, 3.0), (0, .4, 2.75))]
def key4(t):
    t = clamp(t, C4[0][0], C4[-1][0]); i = max(j for j in range(len(C4) - 1) if C4[j][0] <= t); out_ = []
    for c_ in (1, 2):
        def tan(j):
            if j in (0, len(C4) - 1): return Vector((0, 0, 0))
            d0 = (Vector(C4[j][c_]) - Vector(C4[j - 1][c_])) / (C4[j][0] - C4[j - 1][0]); d1 = (Vector(C4[j + 1][c_]) - Vector(C4[j][c_])) / (C4[j + 1][0] - C4[j][0])
            return Vector([0 if x * y <= 0 else 2 * x * y / (x + y) for x, y in zip(d0, d1)])
        h = C4[i + 1][0] - C4[i][0]; u = (t - C4[i][0]) / h; p0, p1 = Vector(C4[i][c_]), Vector(C4[i + 1][c_])
        out_.append(p0 * (2 * u ** 3 - 3 * u * u + 1) + tan(i) * h * (u ** 3 - 2 * u * u + u) + p1 * (3 * u * u - 2 * u ** 3) + tan(i + 1) * h * (u ** 3 - u * u))
    out_[0].x += .5 * tab(Q4, t); return out_
def cam_st(k, t):
    if k == 4: c_, g_ = key4(t); return rel(4, c_, t), rel(4, g_, t), 32
    if k == 5:                                                           # chase camera down the archipelago
        q = b5(t); u = mu(t); q2 = ST[5].matrix_world @ Vector((XE + 6, 0, 0)); back_ = Vector((-5.6 + .9 * u, 0, 3.3 - 1.0 * u)); c_ = q + back_; c_.y = q.y * (1 - .35 * u) + (.35 * u) * q2.y - .5 * math.sin(u * 3)
        tg = q + Vector((3.6, 0, .1 + 1.0 * u)); tg.y = q.y * .55 + q2.y * .45 * 0; return c_, tg, 27 + 1.5 * u
    if k == 6: a = CAMS[0]; return rel(6, a[0], t), rel(6, a[1], t), a[4]
    a = CAMS[k]; t0 = L[k]; t1 = L[k + 1] - FL; u = clamp((t - t0) / (t1 - t0)); e = .5 * ss(u) + .5 * u
    if k == 0: e = ss(u)
    return rel(k, a[0], t).lerp(rel(k, a[2], t), e), rel(k, a[1], t).lerp(rel(k, a[3], t), e), a[4] + (a[5] - a[4]) * e
def cam(t):
    for k in range(1, 7):
        t0, t1 = L[k] - FL * 1.02, L[k] + .22
        if k == 6: t0, t1 = L[6] - .95, TOTAL
        if t0 <= t < t1:
            u = (t - t0) / (t1 - t0); e = sss(u); a = cam_st(k - 1, t0 if k - 1 != 4 else t); b = cam_st(k, t1 if k in (6,) else t); bp_ = ball(t)[0]
            if k == 6:                                                   # follow the ball through the zero
                z = ZERO; n = z + Vector((-1.4, 0, .22)); f = z + Vector((1.6, 0, .22)); K = [a[0], n, f, b[0]]; TM = [0, .30, .46, 1.]; i = 0 if u < TM[1] else 1 if u < TM[2] else 2
                v = (u - TM[i]) / (TM[i + 1] - TM[i]); v = v * v if i == 0 else (1 - (1 - v) ** 2.2 if i == 2 else v); c_ = K[i].lerp(K[i + 1], v)
                tg = a[1].lerp(z + Vector((3, 0, -.05)), ss(u / .28)); tg = tg.lerp(b[1], ss((u - .34) / .4)); ln = a[2] + (24 - a[2]) * ss(u / .3); ln = ln + (b[2] - ln) * ss((u - .5) / .5); return c_, tg, ln
            c_ = a[0].lerp(b[0], e); m = math.sin(math.pi * e); c_ += Vector((0, 2.6 * m if k != 5 else .8 * m, .5 * m)); w = ss(u / .3) * ss((1 - u) / .3); c_ = c_.lerp(Vector((bp_.x - 1.3, bp_.y - 5.6, bp_.z * .55 + .9)), .85 * w); tg = a[1].lerp(b[1], e).lerp(bp_ + Vector((.5, 0, .1)), .95 * w); return c_, tg, a[2] + (b[2] - a[2]) * e - 3 * m
    k = max(i for i in range(7) if L[i] <= t + 1e-9); return cam_st(k, t)
cd = bpy.data.cameras.new("cam"); CAM = bpy.data.objects.new("cam", cd); col.objects.link(CAM); sc.camera = CAM; cd.clip_start = .03; cd.clip_end = 200; cd.sensor_fit = "VERTICAL"; cd.sensor_height = 36
STK = {}
random.seed(21)
for k in range(1, 6):
    F = empty(f"fl{k}"); STK[k] = F; a_ = POS[k - 1](L[k] - FL); b_ = POS[k](L[k]); sm = mat(f"stm{k}", "#FFFFFF", .4, e=.55)
    for i in range(46):
        u = random.random(); c_ = a_.lerp(b_, u); y_ = random.choice((-1, 1)) * random.uniform(.9, 5.5) + (1.5 if k != 5 else 0); ln_ = random.uniform(1.2, 4.5)
        lathe(f"k{k}_{i}", [(0, -ln_ / 2), (random.uniform(.02, .055), 0), (0, ln_ / 2)], sm, F, (c_.x, c_.y * .3 + y_, random.uniform(.3, 6.8)), (0, math.pi / 2, 0), 8)
# ================= bake =================
KEY = {}; VAL = {}
def rec(o, loc=None, q=None, scl=None):
    d = KEY.setdefault(o.name, {"l": [], "q": [], "s": []})
    if loc is not None: d["l"].append(tuple(loc))
    if q is not None:
        if d["q"] and Quaternion(d["q"][-1]).dot(q) < 0: q = -q
        d["q"].append(tuple(q))
    if scl is not None: d["s"].append((scl, scl, scl) if isinstance(scl, (int, float)) else tuple(scl))
def val(path_owner, dp, idx, v): VAL.setdefault((path_owner, dp, idx), []).append(v)
def pop(t, t0, d=.45): return max(back((t - t0) / d), .0001)
COLS = [BLK, RED, BLK, WIN, WHT, RED, BLK]; ROLL = Quaternion((1, 0, 0, 0)) @ Euler((math.radians(62), math.radians(18), 0)).to_quaternion(); R_INIT = ROLL.copy(); FR = list(range(-1, NF + 2)); prev = None
for f in FR:
    t = f / FPS; tt = clamp(t, 0, TOTAL - 1e-6) if f < NF else TOTAL - 1e-6
    p_, r, k = ball(tt); land_k = max(i for i in range(7) if L[i] <= tt + 1e-9)
    if prev is not None:
        dv_ = p_ - prev; dl = dv_.length
        if dl > 1e-5 and not (land_k in (2, 3) and k == land_k) and k != 4: ax = Vector((0, 0, 1)).cross(dv_).normalized() if abs(dv_.z) < .999 * dl else Vector((1, 0, 0)); ROLL = Quaternion(ax, min(dl / max(r, .1), .55)) @ ROLL
        elif dl > 1e-5 and k in (2, 3): ROLL = Quaternion((0, 0, 1), .35) @ ROLL
    prev = p_.copy(); qb = ROLL
    if k == 4: qb = Quaternion((0, 1, 0), tab(BX4, tt) / .46) @ ROLL
    if tt >= L[6] - .35: qb = ROLL.slerp(Euler((0, 0, -math.pi / 2)).to_quaternion() @ R_INIT, ss((tt - L[6] + .35) / .45))
    sq = 1.0; dtl = tt - L[land_k]; sq = 1 - .22 * math.exp(-dtl * 9) * math.cos(dtl * 26) if land_k in (1, 4, 6) and k == land_k else 1.
    rec(BALL, p_, qb, r); BSQ = sq
    c_, tg, ln = cam(tt); d_ = tg - c_; qc = d_.to_track_quat("-Z", "Y"); rec(CAM, c_, qc); val(cd, "lens", -1, ln); yaw = math.atan2(d_.y, d_.x) - math.pi / 2
    ry = -math.pi / 2 * (ss((tt - L[5] + FL) / (FL + .2))); rec(RIG, (p_.x if land_k < 5 else p_.x + 2, 0, 0)); rec(YAW, q=Quaternion((0, 0, 1), ry)); val(MB.node_tree, 'nodes["YAWN"].inputs[3].default_value', -1, -ry)
    # colour flood
    A_ = COLS[max(land_k - 1, 0)] if land_k else BLK; B_ = COLS[land_k]; pc = POS[land_k](L[land_k]) if land_k else Vector((0, 0, 0)); rr = 200 if land_k == 0 else (0 if dtl < 0 else 70 * (dtl / .62) ** 1.7 if land_k != 6 else 75 * (dtl / .5) ** 1.5)
    ca, cb = lin(A_), lin(B_); mixu = clamp(dtl / .35) if land_k else 1; cw = [ca[i] + (cb[i] - ca[i]) * mixu for i in range(3)]
    for i in range(3):
        val(G, 'nodes["A"].outputs[0].default_value', i, ca[i]); val(G, 'nodes["B"].outputs[0].default_value', i, cb[i]); val(wd.node_tree, 'nodes["W"].outputs[0].default_value', i, .22 + .78 * cw[i]); val(MB.node_tree, 'nodes["F"].outputs[0].default_value', i, cw[i])
        val(G, f'nodes["C"].inputs[{i}].default_value', -1, (pc.x, pc.y, 0)[i])
    val(G, 'nodes["R"].outputs[0].default_value', -1, rr)
    val(RR.data, "energy", -1, 1500 * clamp(1 - 4 * cw[0]))
    # station 0
    for i, e in enumerate(P0[:5]): u = back((t - 1.42 - .075 * (4 - i)) / .5); hop = .55 * math.sin(math.pi * clamp((t - 1.42 - .075 * (4 - i)) / .42)); xa, xb = LAY["w"][0][i], LAY["w"][1][i]; rec(e, (xa + (xb - xa) * ss((t - 1.42) / .6), 0, WH / 2 + hop), Quaternion((1, 0, 0), -math.pi * u))
    rec(P0[5], (0, 0, WH + .24 + .75 * math.sin(math.pi * clamp((t - 1.36) / .72))))
    for i, e in enumerate(P6): rec(e, scl=1.0)
    # station 1
    rec(gl, scl=pop(t, L[1] - .5, .5)); rec(CLOUD, q=Quaternion((0, 0, 1), ga(t) * .93)); rec(GLOBE, q=Quaternion((0, 0, 1), ga(t) - math.radians(118) + math.pi * 0))
    ja = ga(L[1]) + .95 + W1 * 900 / 1670 * (t - L[1]); jr = GR + .75; rec(JET, (jr * math.cos(ja), jr * math.sin(ja), .42), Quaternion((0, 0, 1), ja) @ Quaternion((0, 1, 0), math.radians(-14)))
    rec(N1, scl=pop(t, L[1] + .1)); rec(N1b, scl=pop(t, L[1] + .3))
    rec(HALO, scl=pop(t, L[2] - .3, .6)); val(mSUN.node_tree, 'nodes["SN"].inputs[1].default_value', -1, t * .35); rec(SUNO, scl=pop(t, L[2] - .45, .5) * (1 + .012 * math.sin(t * 9))); rec(N2, scl=pop(t, L[2] + .1)); rec(N2c, scl=pop(t, L[2] + .22)); rec(N2b, scl=pop(t, L[2] + .4))
    u2 = clamp((t - L[2]) / (L[3] - FL - L[2])); val(T2.data, "bevel_factor_end", -1, max(u2, .0005)); val(T2.data, "bevel_factor_start", -1, max(u2 - .17, 0))
    rec(GS, q=Quaternion((0, 0, 1), .55 * (t - L[3])), scl=pop(t, L[3] - .5, .6)); rec(N3, scl=pop(t, L[3] + .15)); rec(N3b, scl=pop(t, L[3] + .35)); u3 = clamp((t - L[3]) / (L[4] - FL - L[3])); val(T3.data, "bevel_factor_end", -1, max(u3, .0005)); val(T3.data, "bevel_factor_start", -1, max(u3 - .3, 0))
    rec(TRAY, (trayx(t), 0, TRZ), Euler((.2 * turn(t), 0, .36 * turn(t))).to_quaternion()); rec(WRD, (trayx(t), 0, 0)); val(MSK.node_tree, 'nodes["MV"].inputs[1].default_value', 0, 0.)
    rec(CAB, scl=(1, 1, max(.0001, back((t - 17.35) / .55) * (1 - ss((t - T_EA + .05) / .3))))); val(WAT.data.shape_keys, 'key_blocks["X"].value', -1, clamp(tab(Q4, t), -.8, .8)); val(WAT.data.shape_keys, 'key_blocks["Y"].value', -1, clamp(-.55 * turn(t - .1) + .22 * math.sin(11 * (t - T_TU - .6)) * math.exp(-2.4 * max(0, t - T_TU - .6)) * (t > T_TU + .6), -.8, .8))
    for nm, (a_, b_, f_) in WORD.items(): rec(bpy.data.objects[nm], scl=max(.0001, f_ * pop(t, a_, .38) * (1 - ss((t - b_ + .14) / .14))))
    rec(ER, scl=.93 * pop(t, T_EA + .1, .7)); rec(ES, q=Quaternion((0, 0, 1), .35 * (t - T_EA) - 3.4)); rec(EC, q=Quaternion((0, 0, 1), .32 * (t - T_EA) - 3.4))
    for i, o in enumerate(DRP):
        rg = random.Random(100 + i); td = t - T_BR - .2 - rg.uniform(0, .08); p0 = tmat(T_BR + .2) @ Vector((1.7, -.35, 2.15)); o_ = ST[4].matrix_world.inverted() @ p0; vx = rg.uniform(7.5, 10.); vz = rg.uniform(1.6, 3.6)
        rec(o, (o_.x + vx * max(td, 0), o_.y + rg.uniform(-1, .3) * max(td, 0), o_.z + vz * max(td, 0) - 4.9 * max(td, 0) ** 2), scl=1. if 0 < td < .85 and o_.z + vz * td - 4.9 * td * td > .06 else .0001)
    ut = mu(tt) if tt >= L[5] else 0; val(T5.data, "bevel_factor_end", -1, max(ut, .0005))
    rec(IDN, scl=(1, 1, max(eout((t - L[5] + .5) / .5), .001)))
def fc(idb, dp, idx, vals, grp="CONSTANT" and None):
    ad = idb.animation_data or idb.animation_data_create(); ac = ad.action or bpy.data.actions.new(idb.name + "_a"); ad.action = ac; c = ac.fcurves.new(dp, index=max(idx, 0)); c.keyframe_points.add(len(vals)); c.keyframe_points.foreach_set("co", [x for f, v in zip(FR, vals) for x in (f, v)])
    for kp in c.keyframe_points: kp.interpolation = "LINEAR"
    c.update()
for n, d in KEY.items():
    o = bpy.data.objects[n]
    for key, dp, m in (("l", "location", 3), ("q", "rotation_quaternion", 4), ("s", "scale", 3)):
        if d[key]:
            if key == "q": o.rotation_mode = "QUATERNION"
            for i in range(m): fc(o, dp, i, [v[i] for v in d[key]])
for (own, dp, idx), v in VAL.items(): fc(own, dp, idx, v)
# visibility: only the current and neighbouring stations are drawn
def hide(root, a, b):
    st = [root]
    while st:
        o = st.pop(); st += list(o.children)
        for f, h in ((-1, not (a <= 0)), (int(a * FPS + 1e-6), False), (int(b * FPS + 1e-6), True)):
            if f == int(a * FPS + 1e-6) and a <= 0: continue
            o.hide_render = h; o.keyframe_insert("hide_render", frame=f)
for k in range(7): hide(ST[k], 0 if k == 0 else L[k] - FL, (L[k + 1] - .15 if k < 6 else 99))
for k, F in STK.items():
    for o in F.children:
        for f_, h_ in ((-1, True), (int((L[k] - FL * .8) * FPS), False), (int((L[k] - FL * .12) * FPS), True)): o.hide_render = h_; o.keyframe_insert("hide_render", frame=f_)
def vis(o, seq):
    for t_, h in seq: o.hide_render = h; o.keyframe_insert("hide_render", frame=max(-1, int(t_ * FPS)))
for i, (a_, b_, *_r) in enumerate(AB["w"]):
    t_ = 1.42 + .075 * (4 - i); a_ = bpy.data.objects["wq"] if i == 4 else a_
    vis(a_, ((-1, False), (t_ + .26, True))); vis(b_, ((-1, True), (t_ + .1, False), (L[1] - .15, True)))
for a_, b_, *_r in AB["z"]: bpy.data.objects.remove(b_)
# ---------- render settings ----------
sc.render.engine = "BLENDER_EEVEE"; sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.render.resolution_percentage = 100; sc.render.fps = FPS; sc.frame_start, sc.frame_end = 0, NF - 1
e = sc.eevee; e.taa_render_samples = 16; e.use_gtao = True; e.gtao_distance = 1.2; e.use_soft_shadows = True; e.shadow_cascade_size = "2048"; e.light_threshold = .02; e.use_ssr = True; e.use_ssr_halfres = True; e.ssr_thickness = .4; e.use_motion_blur = True; e.motion_blur_shutter = .55; e.motion_blur_steps = 1; e.motion_blur_max = 48
sc.view_settings.view_transform = "Standard"; sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 96; sc.render.use_persistent_data = True
from bpy_extras.object_utils import world_to_camera_view
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=P + "film.blend"); print("SAVED", len(bpy.data.objects))
