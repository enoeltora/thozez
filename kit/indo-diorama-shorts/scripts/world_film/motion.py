"""motion.py: premium motion-design worlds (person's target: the on-screen video of instagram.com/p/DhRyjK1Ov8K). Use after look.py.
colour world + warm softboxes, reactive tile floor, 3D letters that rise with the wave, wireframe -> solid reveal, striped window light, whip camera."""
FONT_B = __import__("os").path.join(globals().get("LOOK_DIR", "/home/claude/look"), "MontBold.ttf")
clamp = lambda x, a=0., b=1.: max(a, min(b, x))
sm = lambda u: (lambda q: q * q * (3 - 2 * q))(clamp(u)); smm = lambda u: (lambda q: q ** 3 * (q * (6 * q - 15) + 10))(clamp(u)); eout = lambda u: 1 - (1 - clamp(u)) ** 3
def back(u, s=1.9): u = clamp(u); return 0. if u <= 0 else 1 + (s + 1) * (u - 1) ** 3 + s * (u - 1) ** 2
def emp(n, loc=(0, 0, 0), p=None, rot=(0, 0, 0)): o = bpy.data.objects.new(n, None); bpy.context.scene.collection.objects.link(o); o.parent = p; o.location = loc; o.rotation_euler = rot; return o
def kf(o, path, v, f): setattr(o, path, v); o.keyframe_insert(path, frame=f)
def world(c="#D9101C", edge="#7E0610", warm=(1., .86, .72)):
    """backdrop colour (centre, edge) for the camera, warm studio for reflections and light. Recolour over time with recolour()."""
    sc = bpy.context.scene; w = sc.world or bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes.clear(); t = N(w.node_tree); g = t.n("ShaderNodeTexCoord").outputs["Generated"]; s = t.n("ShaderNodeSeparateXYZ"); t.l.new(g, s.inputs[0]); x, y, z = s.outputs
    C = t.n("ShaderNodeRGB", name="C"); E = t.n("ShaderNodeRGB", name="E"); C.outputs[0].default_value = (*lin(c), 1); E.outputs[0].default_value = (*lin(edge), 1); az = t.m("DIVIDE", t.m("ARCTAN2", y, x), TAU)
    def sb(lo, hi, zl, zh, e, q=.03): return t.m("MULTIPLY", t.m("MULTIPLY", t.m("MULTIPLY", t.rng(az, lo - q, lo + q), t.rng(az, hi - q, hi + q, 1., 0.)), t.m("MULTIPLY", t.rng(z, zl - .08, zl + .08), t.rng(z, zh - .08, zh + .08, 1., 0.))), e)
    box_ = t.m("ADD", t.m("ADD", sb(-.46, -.32, .05, .75, 2.3), sb(-.16, -.08, -.05, .85, 1.7)), t.m("ADD", sb(.14, .36, .12, .5, 1.5), t.m("MULTIPLY", t.rng(z, .75, .98), 1.1)))
    b0 = t.n("ShaderNodeBackground"); t.l.new(C.outputs[0], b0.inputs[0]); b0.inputs[1].default_value = .38; b1 = t.n("ShaderNodeBackground"); t.put(b1.inputs[0], warm); t.l.new(box_, b1.inputs[1]); ad = t.n("ShaderNodeAddShader"); t.l.new(b0.outputs[0], ad.inputs[0]); t.l.new(b1.outputs[0], ad.inputs[1])
    wn = t.n("ShaderNodeTexCoord").outputs["Window"]; ds = t.n("ShaderNodeVectorMath", operation="DISTANCE"); t.l.new(wn, ds.inputs[0]); ds.inputs[1].default_value = (.5, .60, 0); b2 = t.n("ShaderNodeBackground"); t.put(b2.inputs[0], t.mix(t.rng(ds.outputs["Value"], .05, .72), C.outputs[0], E.outputs[0]))
    lp = t.n("ShaderNodeLightPath"); mx = t.n("ShaderNodeMixShader"); t.l.new(lp.outputs["Is Camera Ray"], mx.inputs[0]); t.l.new(ad.outputs[0], mx.inputs[1]); t.l.new(b2.outputs[0], mx.inputs[2]); o = t.n("ShaderNodeOutputWorld"); t.l.new(mx.outputs[0], o.inputs[0]); return w
def recolour(f, c, edge):
    for n, q in (("C", c), ("E", edge)): s = bpy.context.scene.world.node_tree.nodes[n].outputs[0]; s.default_value = (*lin(q), 1); s.keyframe_insert("default_value", frame=f)
def sun(loc, e, ang=2.5, c=(1, .90, .78), shadow=True):
    d = bpy.data.lights.new("sun", "SUN"); d.energy = e; d.angle = math.radians(ang); d.color = c; d.use_shadow = shadow; d.use_contact_shadow = shadow; d.contact_shadow_distance = .3; d.shadow_cascade_max_distance = 45; l = bpy.data.objects.new("sun", d); bpy.context.scene.collection.objects.link(l); l.rotation_euler = (-Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return l
def slats(toward, target, m, n=9, w=.42, gap=.52, L=14, dist=9, tilt=.35):              # window blind that throws striped light; the camera never sees it
    e = emp("slats", Vector(target) + Vector(toward).normalized() * dist); e.rotation_mode = "QUATERNION"; e.rotation_quaternion = Vector(toward).to_track_quat("Z", "Y")
    for i in range(n): o = box(f"sl{i}", (L, w, .02), m, e, (0, (i - (n - 1) / 2) * (w + gap), 0), (0, 0, tilt), 0); o.visible_camera = False
    return e
class Tiles:
    """glossy tile floor in one mesh. hit(f0, x, y, amp) sends a ripple out from a point; everything is evaluated on the GPU-side geometry nodes, so it is cheap."""
    def __init__(s, name, m, nx=34, ny=34, size=.62, gap=.035, loc=(0, 0, 0), parent=None, edge_m=None):
        vs, fs, ct = [], [], []; h, c = size / 2 - gap / 2, .035
        for i in range(nx):
            for j in range(ny):
                cx, cy = (i - (nx - 1) / 2) * size, (j - (ny - 1) / 2) * size; k = len(vs)
                for z, r in ((-.5, h), (-c, h), (0, h - c)): vs += [(cx + a * r, cy + b * r, z) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                fs += [(k + 8, k + 9, k + 10, k + 11)] + [(k + 4 * q + a, k + 4 * q + (a + 1) % 4, k + 4 * q + 4 + (a + 1) % 4, k + 4 * q + 4 + a) for q in (0, 1) for a in range(4)]; ct += [(cx, cy, random.random())] * 12
        me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.attributes.new("ctr", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", [q for v in ct for q in v]); s.o = _add(name, me, m, parent, loc, (0, 0, 0), 20)
        g = bpy.data.node_groups.new(name, "GeometryNodeTree"); g.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry"); g.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry"); t = s.t = N(g); a = t.n("NodeGroupInput"); b = t.n("NodeGroupOutput"); at = t.n("GeometryNodeInputNamedAttribute", data_type="FLOAT_VECTOR"); at.inputs[0].default_value = "ctr"; pos = t.n("GeometryNodeInputPosition")
        s.cv = [x for x in at.outputs if x.type == "VECTOR" and x.enabled][0]; mv = t.n("ShaderNodeMix", data_type="VECTOR"); mv.inputs[0].default_value = .75; t.l.new(s.cv, mv.inputs[4]); t.l.new(pos.outputs[0], mv.inputs[5]); s.xy = t.n("ShaderNodeSeparateXYZ"); t.l.new(mv.outputs[1], s.xy.inputs[0]); s.sum = t.n("ShaderNodeValue").outputs[0]; s.sum.default_value = 0.; s.cz = t.n("ShaderNodeCombineXYZ"); sp = t.n("GeometryNodeSetPosition"); t.l.new(a.outputs[0], sp.inputs[0]); t.l.new(s.cz.outputs[0], sp.inputs["Offset"]); t.l.new(sp.outputs[0], b.inputs[0]); t.l.new(s.sum, s.cz.inputs[2]); mo = s.o.modifiers.new("w", "NODES"); mo.node_group = g; s.n = 0
    def hit(s, f0, x, y, amp=.55, speed=9., width=.85, life=1.5, fps=30):
        t = s.t; S = t.n("ShaderNodeValue", name=f"S{s.n}"); A = t.n("ShaderNodeValue", name=f"A{s.n}"); s.n += 1; dx = t.m("SUBTRACT", s.xy.outputs[0], x); dy = t.m("SUBTRACT", s.xy.outputs[1], y); r = t.m("SQRT", t.m("ADD", t.m("MULTIPLY", dx, dx), t.m("MULTIPLY", dy, dy))); q = t.m("DIVIDE", t.m("SUBTRACT", r, S.outputs[0]), width)
        z = t.m("MULTIPLY", t.m("MULTIPLY", t.m("EXPONENT", t.m("MULTIPLY", t.m("MULTIPLY", q, q), -1.)), t.m("COSINE", t.m("MULTIPLY", q, 2.6))), A.outputs[0]); s.sum = t.m("ADD", s.sum, z); t.l.new(s.sum, s.cz.inputs[2])
        for f in range(int(life * fps) + 2):
            u = f / fps; S.outputs[0].default_value = speed * u ** .85; S.outputs[0].keyframe_insert("default_value", frame=f0 + f); A.outputs[0].default_value = amp * clamp(u / .05) * (1 - u / life) ** 1.6 if u < life else 0.; A.outputs[0].keyframe_insert("default_value", frame=f0 + f)
        A.outputs[0].default_value = 0.; A.outputs[0].keyframe_insert("default_value", frame=f0 - 1)
def letters(name, s, h, m, loc=(0, 0, 0), parent=None, depth=.30, track=.02, width_max=None, font=FONT_B):
    """thick 3D letters, one object each, standing on the floor. returns the pivots (at the foot of each letter)."""
    F = bpy.data.fonts.load(font, check_existing=True); root = emp(name, loc, parent); L = []; x = 0
    for i, ch in enumerate(s):
        if ch == " ": x += h * .32; continue
        c = bpy.data.curves.new(name, "FONT"); c.body = ch; c.font = F; c.size = h / .70; c.extrude = depth * h / 2; c.bevel_depth = .016 * h; c.bevel_resolution = 3; c.offset = 0; c.resolution_u = 10; t = bpy.data.objects.new("t", c); bpy.context.scene.collection.objects.link(t); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(t)
        xs = [v.co.x for v in me.vertices]; w = max(xs) - min(xs); p = emp(f"{name}{i}", (x + w / 2, 0, 0), root); _add(f"{name}m{i}", me, m, p, (-(min(xs) + max(xs)) / 2, 0, 0), (math.pi / 2, 0, 0), 28); L.append(p); x += w + track * h + .03 * h
    tot = x - .03 * h - track * h
    for p in L: p.location.x -= tot / 2
    if width_max and tot > width_max: root.scale = (width_max / tot,) * 3
    root["w"] = min(tot, width_max or tot); return root, L
def rise(L, f0, h, stagger=.055, d=.55, fps=30, out=None):                                # letters shoot up out of the floor with overshoot, then settle
    for i, p in enumerate(L):
        a = f0 + i * stagger * fps
        for k in range(int(d * fps) + 3):
            u = k / (d * fps); z = -1.35 * h * (1 - back(u, 2.2)); kf(p, "location", (p.location.x, 0, z), a + k); kf(p, "rotation_euler", (math.radians(-38) * (1 - back(u, 1.5)), 0, math.radians(14) * (1 - eout(u)) * (-1) ** i), a + k)
        kf(p, "location", (p.location.x, 0, -1.6 * h), f0 - 1)
def draw_solid(root, f0, wire_d=.5, hold=.25, solid_d=.35, thick=.010, fps=30, col="#FFFFFF"):
    """object draws itself as a white wireframe from the bottom up, then turns solid from the bottom up."""
    parts = [o for o in family(root) if o.type == "MESH"]; bpy.context.view_layer.update(); zs = [(o.matrix_world @ Vector(c)).z for o in parts for c in o.bound_box]; z0, z1 = min(zs) - .05, max(zs) + .05; WM = bpy.data.materials.new("wire"); WM.use_nodes = True; t = N(WM.node_tree); WM.node_tree.nodes.clear(); WM.blend_method = "CLIP"; WM.shadow_method = "NONE"
    def cut(t, nm, sh, keep_below=True): g = t.n("ShaderNodeSeparateXYZ"); t.l.new(t.n("ShaderNodeNewGeometry").outputs["Position"], g.inputs[0]); v = t.n("ShaderNodeValue", name=nm); mx = t.n("ShaderNodeMixShader"); t.l.new(t.m("GREATER_THAN", g.outputs[2], v.outputs[0]) if keep_below else t.m("LESS_THAN", g.outputs[2], v.outputs[0]), mx.inputs[0]); t.l.new(sh, mx.inputs[1]); t.l.new(t.n("ShaderNodeBsdfTransparent").outputs[0], mx.inputs[2]); return mx.outputs[0], v
    em = t.n("ShaderNodeEmission"); em.inputs[0].default_value = (*lin(col), 1); em.inputs[1].default_value = 1.6; a, v1 = cut(t, "up", em.outputs[0]); b, v2 = cut(t, "lo", a, False); o = t.n("ShaderNodeOutputMaterial"); t.l.new(b, o.inputs[0]); mats = {}
    f1 = f0 + int(wire_d * fps); f2 = f1 + int(hold * fps); f3 = f2 + int(solid_d * fps); vs = []
    for p in parts:
        w = p.copy(); w.data = p.data.copy(); bpy.context.scene.collection.objects.link(w); w.animation_data_clear(); w.data.materials.clear(); w.data.materials.append(WM); [w.modifiers.remove(q) for q in list(w.modifiers)]; dc = w.modifiers.new("d", "DECIMATE"); dc.decimate_type = "DISSOLVE"; dc.angle_limit = math.radians(9); wi = w.modifiers.new("w", "WIREFRAME"); wi.thickness = thick; wi.use_even_offset = False
        src = p.data.materials[0]
        if src.name not in mats: c = src.copy(); c.blend_method = "CLIP"; c.shadow_method = "CLIP"; tt = N(c.node_tree); on = [n for n in c.node_tree.nodes if n.type == "OUTPUT_MATERIAL"][0]; q, v = cut(tt, "solid", on.inputs[0].links[0].from_socket); tt.l.new(q, on.inputs[0]); mats[src.name] = c; vs.append(v)
        p.data.materials[0] = mats[src.name]
        for fr, h in ((-1, True), (f0, False), (f3 + 1, True)): w.hide_render = h; w.keyframe_insert("hide_render", frame=fr)
    def ky(v, seq):
        for fr, q in seq: v.outputs[0].default_value = q; v.outputs[0].keyframe_insert("default_value", frame=fr)
    ky(v1, ((f0, z0), (f1, z1))); ky(v2, ((f2, z0), (f3, z1))); [ky(v, ((f0 - 1, z0 - 9), (f2 - 1, z0 - 9), (f2, z0), (f3, z1))) for v in vs]; return f3
def minjerk(u): u = min(1., max(0., u)); return u * u * u * (10 - 15 * u + 6 * u * u)          # the smoothest possible start and stop
def spring_to(t, hz=3.2, z=.62):                                                            # 0 -> 1 with weight: quick, one small soft overshoot, no buzzing
    if t <= 0: return 0.
    w = TAU * hz; wd = w * math.sqrt(1 - z * z); return 1 - math.exp(-z * w * t) * (math.cos(wd * t) + z * w / wd * math.sin(wd * t))
def path_cam(cam, keys, fps=30, total=None, shake=(), soft=.11):                            # keys = [(t, camera, target, lens)]; two keys close together = whip
    """one continuous curve through all keys (velocity never drops to zero at a key), then a Gaussian of `soft` seconds. shake = [(t, amount)]: a slow soft nudge."""
    T = [k[0] for k in keys]; Y = [[*k[1], *k[2], k[3]] for k in keys]; n = len(T); q_ = 7; S = [[(Y[i + 1][c] - Y[i][c]) / (T[i + 1] - T[i]) for c in range(q_)] for i in range(n - 1)]; V = [[0.] * q_ for _ in range(n)]
    for i in range(1, n - 1):
        h0, h1 = T[i] - T[i - 1], T[i + 1] - T[i]
        for c in range(q_):
            a, b = S[i - 1][c], S[i][c]; V[i][c] = 0. if a * b <= 0 else 3 * (h0 + h1) / ((2 * h1 + h0) / a + (h1 + 2 * h0) / b)   # no overshoot
    V[0] = [.6 * x for x in S[0]]; V[-1] = [.35 * x for x in S[-1]]                         # starts moving, ends still drifting: loops well
    def at(t):
        if t <= T[0]: return [y + v * (t - T[0]) for y, v in zip(Y[0], V[0])]
        if t >= T[-1]: return [y + v * (t - T[-1]) for y, v in zip(Y[-1], V[-1])]
        i = max(j for j in range(n - 1) if T[j] <= t); h = T[i + 1] - T[i]; u = (t - T[i]) / h; a, b, c, e = 2 * u ** 3 - 3 * u * u + 1, u ** 3 - 2 * u * u + u, -2 * u ** 3 + 3 * u * u, u ** 3 - u * u
        return [a * Y[i][k] + b * h * V[i][k] + c * Y[i + 1][k] + e * h * V[i + 1][k] for k in range(q_)]
    W = [(o / 60, math.exp(-.5 * (o / 60 / soft) ** 2)) for o in range(-int(soft * 180), int(soft * 180) + 1)]; sw = sum(w for _, w in W); cam.rotation_mode = "QUATERNION"; pq = None
    for f in range(-1, int((total or T[-1]) * fps) + 2):
        t = f / fps; P = [0.] * q_
        for o, w in W: y = at(t + o); P = [p + w * v / sw for p, v in zip(P, y)]
        c, g, ln = Vector(P[:3]), Vector(P[3:6]), P[6]
        for ts, am in shake: x = t - ts; c = c + Vector((0, 0, -.6 * am)) * math.sin(TAU * 1.9 * x) * math.exp(-x * 5) * minjerk(x / .12) if x > 0 else c
        q = (g - c).to_track_quat("-Z", "Y"); q = -q if pq and q.dot(pq) < 0 else q; pq = q; kf(cam, "location", c, f); kf(cam, "rotation_quaternion", q, f); cam.data.lens = ln; cam.data.keyframe_insert("lens", frame=f)
def linear():
    for a in bpy.data.actions:
        for c in a.fcurves:
            for k in c.keyframe_points: k.interpolation = "LINEAR"
def colour_render(): v = bpy.context.scene.view_settings; v.view_transform = "Standard"; v.look = "None"; v.exposure = 0.; e = bpy.context.scene.eevee; e.motion_blur_shutter = .75; e.motion_blur_max = 90; e.bloom_threshold = .95; e.bloom_intensity = .05; e.use_ssr_halfres = True; e.ssr_max_roughness = .35
