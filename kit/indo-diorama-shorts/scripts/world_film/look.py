"""look.py: realistic machine look for EEVEE (from the person's helicopter reference). exec() or import after opening a scene.
Metals with real surface variation, studio softboxes, precise machine parts, and focus(): one part turns red while the rest fades to clay."""
import bpy, math, random
from mathutils import Vector
TAU = 2 * math.pi
def lin(h): h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]; return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)
class N:
    def __init__(s, t): s.t = t; s.l = t.links
    def n(s, k, **kw):
        x = s.t.nodes.new(k); [setattr(x, a, v) for a, v in kw.items()]; return x
    def put(s, sock, v):
        if hasattr(v, "is_output"): s.l.new(v, sock)
        else: sock.default_value = (*v, 1) if isinstance(v, tuple) and len(v) == 3 and len(sock.default_value) == 4 else v
    def m(s, op, a, b=None, c=None, clamp=False):
        x = s.n("ShaderNodeMath", operation=op, use_clamp=clamp); [s.put(x.inputs[i], v) for i, v in enumerate((a, b, c)) if v is not None]; return x.outputs[0]
    def mix(s, f, a, b): x = s.n("ShaderNodeMix", data_type="RGBA"); s.put(x.inputs[0], f); s.put(x.inputs[6], a); s.put(x.inputs[7], b); return x.outputs[2]
    def mixf(s, f, a, b): x = s.n("ShaderNodeMix"); s.put(x.inputs[0], f); s.put(x.inputs[2], a); s.put(x.inputs[3], b); return x.outputs[0]
    def rng(s, v, a, b, c=0., d=1.): x = s.n("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP"); s.put(x.inputs[0], v); [s.put(x.inputs[i + 1], q) for i, q in enumerate((a, b, c, d))]; return x.outputs[0]
RED, CLAY = "#E01A2A", "#4E5057"
def surface(name, color, rough, metal, brush=0., grain=.5, coat=0., spec=.5, brush_axis=2):
    """physically plausible surface: uneven roughness, fine brushing, faint smudges. Reads the object properties hi (0-1) and clay (0-1)."""
    M = bpy.data.materials.new(name); M.use_nodes = True; t = N(M.node_tree); b = M.node_tree.nodes["Principled BSDF"]; tc = t.n("ShaderNodeTexCoord").outputs["Object"]
    big = t.n("ShaderNodeTexNoise"); big.inputs["Scale"].default_value = 1.7; big.inputs["Detail"].default_value = 5; t.l.new(tc, big.inputs["Vector"])
    mp = t.n("ShaderNodeMapping"); sc_ = [3., 3., 3.]; sc_[brush_axis] = 160.; mp.inputs["Scale"].default_value = sc_ if brush else (60, 60, 60); t.l.new(tc, mp.inputs[0]); fine = t.n("ShaderNodeTexNoise"); fine.inputs["Scale"].default_value = 1.; fine.inputs["Detail"].default_value = 3; t.l.new(mp.outputs[0], fine.inputs["Vector"])
    hi = t.n("ShaderNodeAttribute", attribute_type="OBJECT", attribute_name="hi").outputs["Fac"]; cl = t.n("ShaderNodeAttribute", attribute_type="OBJECT", attribute_name="clay").outputs["Fac"]
    r = t.m("ADD", rough, t.m("MULTIPLY", t.m("SUBTRACT", big.outputs[0], .5), .32 * grain)); r = t.m("ADD", r, t.m("MULTIPLY", t.m("SUBTRACT", fine.outputs[0], .5), .22 * max(brush, .25 * grain)), clamp=True)
    col = t.mix(t.m("MULTIPLY", t.rng(big.outputs[0], .35, .7), .28 * grain), lin(color), tuple(x * .62 for x in lin(color)))
    t.put(b.inputs["Base Color"], t.mix(cl, t.mix(hi, col, lin(RED)), lin(CLAY))); t.put(b.inputs["Metallic"], t.mixf(cl, t.mixf(hi, metal, .35), 0.)); t.put(b.inputs["Roughness"], t.mixf(cl, t.mixf(hi, r, .3), .62))
    b.inputs["Specular IOR Level"].default_value = spec; b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = .08; t.put(b.inputs["Emission Color"], lin(RED)); t.put(b.inputs["Emission Strength"], t.m("MULTIPLY", hi, .22))
    bp = t.n("ShaderNodeBump"); bp.inputs["Strength"].default_value = .10 + .25 * brush; bp.inputs["Distance"].default_value = .004; t.l.new(fine.outputs[0], bp.inputs["Height"]); t.l.new(bp.outputs[0], b.inputs["Normal"]); return M
def materials(): return dict(steel=surface("steel", "#B9BCC2", .27, 1., brush=.6), polish=surface("polish", "#D6D8DC", .12, 1., grain=.35), dark=surface("dark", "#34363B", .34, 1., grain=.8), black=surface("black", "#101114", .42, .2, grain=.7, spec=.45),
    rubber=surface("rubber", "#0C0C0D", .75, 0., grain=.6, spec=.3), white=surface("white", "#E9E9EC", .34, 0., grain=.25, coat=.4), red=surface("redp", RED, .3, 0., grain=.25, coat=.6), brass=surface("brass", "#B08A4A", .28, 1., brush=.3))
# ---------- parts: real edges (bevels), real hardware ----------
def _add(name, me, m, parent, loc, rot, smooth=35):
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; o.parent = parent; me.materials.clear(); me.materials.append(m); o["hi"] = 0.; o["clay"] = 0.
    for p in me.polygons: p.use_smooth = True
    me.use_auto_smooth = True; me.auto_smooth_angle = math.radians(smooth); return o
def _bevel(o, w, seg=3):
    if w: b = o.modifiers.new("b", "BEVEL"); b.width = w; b.segments = seg; b.limit_method = "ANGLE"; b.angle_limit = math.radians(30); b.harden_normals = True
    return o
def turn(name, prof, m, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), n=96, bev=.0):       # lathe; prof = [(r, z)...]
    k = len(prof); vs = [(r * math.cos(TAU * i / n), r * math.sin(TAU * i / n), z) for i in range(n) for r, z in prof]; fs = [(i * k + j, ((i + 1) % n) * k + j, ((i + 1) % n) * k + j + 1, i * k + j + 1) for i in range(n) for j in range(k - 1)]; me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.validate(); me.update(); return _bevel(_add(name, me, m, parent, loc, rot), bev)
def disc(name, r, h, m, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), hole=0., ch=.03, n=128): # chamfered cylinder or ring
    c = min(ch, h * .4); p = [(hole, 0), (r - c, 0), (r, c), (r, h - c), (r - c, h), (hole, h)]; p = p + [(hole, 0)] if hole else [(0, 0)] + p[1:-1] + [(0, h)]; return turn(name, p, m, parent, loc, rot, n)
def plate(name, pts, h, m, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), bev=.03, holes=()):  # extruded outline with drilled holes [(x, y, r)]
    c = bpy.data.curves.new(name, "CURVE"); c.dimensions = "2D"; c.fill_mode = "BOTH"; c.extrude = h / 2 - bev; c.bevel_depth = bev; c.bevel_resolution = 3
    for q in [pts] + [[(x + r * math.cos(TAU * i / 40), y + r * math.sin(TAU * i / 40)) for i in range(40)] for x, y, r in holes]:
        s = c.splines.new("POLY"); s.points.add(len(q) - 1); s.use_cyclic_u = True
        for i, p in enumerate(q): s.points[i].co = (p[0], p[1], 0, 1)
    t = bpy.data.objects.new("t", c); bpy.context.scene.collection.objects.link(t); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(t); return _add(name, me, m, parent, loc, rot)
def box(name, s, m, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), bev=.04):
    x, y, z = [v / 2 for v in s]; me = bpy.data.meshes.new(name); me.from_pydata([(a * x, b * y, c * z) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)], [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); return _bevel(_add(name, me, m, parent, loc, rot), bev)
def rounded(w, h, r, n=8): return [(sx * (w / 2 - r) + r * math.cos(math.radians(a0 + 90 * i / n)), sy * (h / 2 - r) + r * math.sin(math.radians(a0 + 90 * i / n))) for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for i in range(n + 1)]
def gear(name, z, mod, h, m, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), hole=.3, bev=.015):   # involute-like teeth; pitch radius = z * mod / 2
    R = z * mod / 2; ro, rf = R + mod, R - 1.2 * mod; q = []
    for i in range(z):
        for da, r in ((-.27, rf), (-.235, R - .5 * mod), (-.175, R + .35 * mod), (-.105, ro), (.105, ro), (.175, R + .35 * mod), (.235, R - .5 * mod), (.27, rf)): a = TAU * (i + da) / z; q.append((r * math.cos(a), r * math.sin(a)))
    return plate(name, q, h, m, parent, loc, rot, bev, [(0, 0, hole)])
def tube(name, pts, r, m, parent=None, loc=(0, 0, 0), cyc=False, res=6):
    c = bpy.data.curves.new(name, "CURVE"); c.dimensions = "3D"; s = c.splines.new("POLY"); s.points.add(len(pts) - 1); s.use_cyclic_u = cyc
    for i, p in enumerate(pts): s.points[i].co = (*p, 1)
    c.bevel_depth = r; c.bevel_resolution = res; c.use_fill_caps = True; t = bpy.data.objects.new("t", c); bpy.context.scene.collection.objects.link(t); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(t); return _add(name, me, m, parent, loc, (0, 0, 0), 60)
def spring(name, R, r, L, turns, m, parent=None, loc=(0, 0, 0)):
    n = int(turns * 40); f = lambda u: L * (u if .06 < u < .94 else (u * .5 + (.03 if u > .5 else 0) + (.44 if u > .5 else 0) if u > .5 else u * .6)); return tube(name, [(R * math.cos(TAU * turns * i / n), R * math.sin(TAU * turns * i / n), L * i / n) for i in range(n + 1)], r, m, parent, loc)
def bolt(name, r, m, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), socket=True, washer=None):   # socket-head or hex bolt, head up +z
    from bpy import data; e = data.objects.new(name, None); bpy.context.scene.collection.objects.link(e); e.parent = parent; e.location = loc; e.rotation_euler = rot; h = r * 1.05
    if washer: disc(name + "w", r * 1.45, r * .2, washer, e, (0, 0, -r * .2), hole=r * .5, ch=r * .05, n=48)
    hexa = [(r * (.55 if socket else 1.12) * math.cos(TAU * i / 6), r * (.55 if socket else 1.12) * math.sin(TAU * i / 6)) for i in range(6)]
    if socket:
        c = [(r * math.cos(TAU * i / 48), r * math.sin(TAU * i / 48)) for i in range(48)]; o = plate(name + "h", c, h, m, e, (0, 0, h / 2), bev=r * .1); s = plate(name + "s", hexa, r * .06, MAT["rubber"], e, (0, 0, h + r * .012), bev=r * .01)
    else: plate(name + "h", hexa, h * .8, m, e, (0, 0, h * .4), bev=r * .09)
    return e
def bolts(name, n, R, r, m, parent, z=0., phase=0., **k): return [bolt(f"{name}{i}", r, m, parent, (R * math.cos(TAU * i / n + phase), R * math.sin(TAU * i / n + phase), z), (0, 0, TAU * i / n), **k) for i in range(n)]
def bearing(name, ri, ro, h, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), balls=12):        # returns (outer, inner, balls): spin the inner and the balls
    e = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(e); e.parent = parent; e.location = loc; e.rotation_euler = rot; w = (ro - ri); rm = (ri + ro) / 2; rb = min(w * .27, h * .42)
    g = lambda r0, s: [(r0, 0), (r0 + s * w * .27, 0), (r0 + s * w * .30, h * .06), (r0 + s * w * .30, h * .3), (r0 + s * w * .22, h * .5), (r0 + s * w * .30, h * .7), (r0 + s * w * .30, h * .94), (r0 + s * w * .27, h), (r0, h), (r0, 0)]
    a = turn(name + "o", g(ro, -1), MAT["steel"], e, bev=.008); b = turn(name + "i", g(ri, 1), MAT["steel"], e, bev=.008); bb = bpy.data.objects.new(name + "b", None); bpy.context.scene.collection.objects.link(bb); bb.parent = e
    for i in range(balls): turn(f"{name}b{i}", [(rb * math.sin(math.pi * j / 20), -rb * math.cos(math.pi * j / 20)) for j in range(21)], MAT["polish"], bb, (rm * math.cos(TAU * i / balls), rm * math.sin(TAU * i / balls), h / 2), n=32)
    return e, b, bb
def rod(name, a, b, r, m, parent=None, ends=None):                                       # link with eye ends between two points
    a, b = Vector(a), Vector(b); d = b - a; e = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(e); e.parent = parent; e.location = a; e.rotation_mode = "QUATERNION"; e.rotation_quaternion = d.to_track_quat("Z", "Y"); L = d.length; R = r * 2.1
    turn(name + "r", [(0, R * .8), (r * 1.25, R * .8), (r * 1.25, R * 1.5), (r, R * 1.7), (r, L - R * 1.7), (r * 1.25, L - R * 1.5), (r * 1.25, L - R * .8), (0, L - R * .8)], m, e, n=40, bev=r * .1)
    for z in (0, L): disc(name + "e", R, r * 1.7, ends or m, e, (0, r * .85, z), (math.pi / 2, 0, 0), hole=R * .5, ch=r * .18, n=56); disc(name + "p", R * .5, r * 2.3, MAT["polish"], e, (0, r * 1.15, z), (math.pi / 2, 0, 0), ch=r * .12, n=40)
    return e
def dial(name, R, parent=None, loc=(0, 0, 0), m=None, marks=72):                          # engraved base ring
    o = turn(name, [(0, -.5), (R * 1.04, -.5), (R * 1.04, -.12), (R, 0), (R * .90, 0), (R * .895, -.03), (R * .80, -.03), (R * .795, 0), (0, 0)], m or MAT["dark"], parent, loc, n=160, bev=.01)
    for i in range(marks): L = .10 if i % 6 else .2; a = TAU * i / marks; box(f"{name}t{i}", (L * R * .35, .012 * R / 2, .012), MAT["white"], parent, (loc[0] + R * .955 * math.cos(a), loc[1] + R * .955 * math.sin(a), loc[2] + .002), (0, 0, a), 0)
    return o
# ---------- teaching device ----------
def family(o): r = [o]; [r.extend(family(c)) for c in o.children]; return r
def focus(groups, times, everything, fps=30, fade=.35):
    """groups = {name: [objects/empties]}, times = [(name, t0, t1)]. During t0-t1 that group is red, all other parts are clay; otherwise real metal."""
    fam = {k: {o.name for x in v for o in family(x)} for k, v in groups.items()}
    for o in [q for x in everything for q in family(x) if q.type == "MESH"]:
        ks = {0: (0., 0.)}
        for g, a, b in times:
            on = o.name in fam[g]; v = (1., 0.) if on else (0., 1.)
            for t, w in ((a - fade / 2, 0), (a + fade / 2, 1), (b - fade / 2, 1), (b + fade / 2, 0)): ks[int(t * fps)] = (v[0] * w, v[1] * w)
        for f, (h, c) in sorted(ks.items()):
            o["hi"] = h; o["clay"] = c; o.keyframe_insert('["hi"]', frame=f); o.keyframe_insert('["clay"]', frame=f)
# ---------- dark studio: big soft boxes seen in the metal, dark backdrop for the camera ----------
def studio(bg="#0B0A0C", glow="#3A0A10", key=1.0, light=False):
    sc = bpy.context.scene; w = sc.world or bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes.clear(); t = N(w.node_tree); g = t.n("ShaderNodeTexCoord").outputs["Generated"]; s = t.n("ShaderNodeSeparateXYZ"); t.l.new(g, s.inputs[0]); x, y, z = s.outputs
    def sb(ax, lo, hi, zl, zh, e, soft=.09):   # softbox in azimuth/height
        az = t.m("DIVIDE", t.m("ARCTAN2", y, x), TAU); return t.m("MULTIPLY", t.m("MULTIPLY", t.m("MULTIPLY", t.rng(az, lo - soft * .3, lo + soft * .3), t.rng(az, hi - soft * .3, hi + soft * .3, 1., 0.)), t.m("MULTIPLY", t.rng(z, zl - soft, zl + soft), t.rng(z, zh - soft, zh + soft, 1., 0.))), e)
    E = t.m("ADD", t.m("ADD", sb(0, -.47, -.33, -.05, .75, 5.5 * key), sb(0, -.10, -.035, -.25, .85, 4.2 * key)), t.m("ADD", sb(0, .10, .34, .25, .6, 2.2 * key), t.m("MULTIPLY", t.rng(z, .72, .98), 3.2 * key))); base = t.m("ADD", E, t.rng(z, -.6, .5, .015, .16 if not light else .7))
    b1 = t.n("ShaderNodeBackground"); t.put(b1.inputs[0], (1., .985, .97)); t.l.new(base, b1.inputs[1]); wn = t.n("ShaderNodeTexCoord").outputs["Window"]; ds = t.n("ShaderNodeVectorMath", operation="DISTANCE"); t.l.new(wn, ds.inputs[0]); ds.inputs[1].default_value = (.5, .52, 0); b2 = t.n("ShaderNodeBackground"); t.put(b2.inputs[0], t.mix(t.rng(ds.outputs["Value"], .0, .62), lin(glow), lin(bg)))
    lp = t.n("ShaderNodeLightPath"); mx = t.n("ShaderNodeMixShader"); t.l.new(lp.outputs["Is Camera Ray"], mx.inputs[0]); t.l.new(b1.outputs[0], mx.inputs[1]); t.l.new(b2.outputs[0], mx.inputs[2]); o = t.n("ShaderNodeOutputWorld"); t.l.new(mx.outputs[0], o.inputs[0])
    for n, loc, e, ang, c, sh in (("key", (-5, -6, 8), 2.6 * key, 5, (1, .97, .93), True), ("rim", (6, 7, 4), 3.2 * key, 3, (1, .80, .78), False), ("fill", (7, -5, 1.5), .35 * key, 20, (.85, .9, 1), False)):
        d = bpy.data.lights.new(n, "SUN"); d.energy = e; d.angle = math.radians(ang); d.color = c; d.use_shadow = sh; d.use_contact_shadow = sh; d.contact_shadow_distance = .25; d.shadow_cascade_max_distance = 40; l = bpy.data.objects.new(n, d); sc.collection.objects.link(l); l.rotation_euler = (-Vector(loc)).to_track_quat("-Z", "Y").to_euler()
def camera(lens=60, fstop=None, focus_obj=None, w=1080, h=1920):
    sc = bpy.context.scene; d = bpy.data.cameras.new("cam"); o = bpy.data.objects.new("cam", d); sc.collection.objects.link(o); sc.camera = o; d.sensor_fit = "VERTICAL"; d.sensor_height = 36; d.lens = lens; d.clip_start = .05; d.clip_end = 300
    if fstop: d.dof.use_dof = True; d.dof.aperture_fstop = fstop; d.dof.focus_object = focus_obj
    e = sc.eevee; sc.render.engine = "BLENDER_EEVEE"; sc.render.resolution_x, sc.render.resolution_y = w, h; e.taa_render_samples = 11; e.use_gtao = True; e.gtao_distance = .6; e.gtao_factor = 1.25; e.use_ssr = True; e.use_ssr_halfres = False; e.ssr_max_roughness = .22; e.ssr_thickness = .05; e.ssr_quality = .5; e.use_soft_shadows = True; e.shadow_cascade_size = "2048"; e.use_bloom = True; e.bloom_threshold = 1.1; e.bloom_intensity = .035; e.bloom_radius = 5.5; e.use_motion_blur = True; e.motion_blur_shutter = .4
    sc.view_settings.view_transform = "Filmic"; sc.view_settings.look = "Medium High Contrast"; sc.view_settings.exposure = .15; sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 96; return o
MAT = {}
def init(): MAT.update(materials()); return MAT
