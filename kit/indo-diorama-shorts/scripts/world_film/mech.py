"""mech.py: hero machines in the quality of the person's Dec 28 references (impact wrench, truck build, helicopter).
exec look.py, motion.py, then this. Painted metal with bright edges, real cutaways, parts that fly in and snap, one stage that goes from white to black."""
import math, random
def paint(name, color, edge=None, rough=.32, metal=0., coat=.7, grain=.35):   # enamel + a lighter worn edge, returns (face, edge, cut)
    c = lin(color); h = lambda k: "#" + "".join(f"{int(max(0, min(1, (v * k + (1 - k) * 1. if k < 1 else v / k) ** (1 / 2.2))) * 255):02X}" for v in c)
    return (surface(name, color, rough, metal, grain=grain, coat=coat), surface(name + "E", edge or h(.55), .25, metal, grain=.1, coat=coat), surface(name + "C", edge or h(.8), .5, 0., grain=.1))
def edged(o, w, mats, seg=2):                                                  # bevel whose strip uses the edge paint: this gives the crisp drawn outline
    o.data.materials.clear(); [o.data.materials.append(m) for m in mats[:2]]; [o.modifiers.remove(m) for m in list(o.modifiers)]; b = o.modifiers.new("b", "BEVEL"); b.width = w; b.segments = seg; b.limit_method = "ANGLE"; b.angle_limit = math.radians(30); b.harden_normals = True; b.material = 1; return o
def cutturn(name, prof, mats, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), keep=(-45, 225), n=96, small=.075):
    """lathe of a CLOSED profile [(r, z)...], only over the angles kept: a true cutaway with solid cut faces. Short profile segments become bright edges."""
    a0, a1 = map(math.radians, keep); k = len(prof); full = keep[1] - keep[0] >= 360; m = n if full else n + 1
    vs = [(r * math.cos(a0 + (a1 - a0) * i / n), r * math.sin(a0 + (a1 - a0) * i / n), z) for i in range(m) for r, z in prof]; fs = []; mi = []
    for i in range(n):
        for j in range(k):
            q = (j + 1) % k
            if prof[j][0] < 1e-6 and prof[q][0] < 1e-6: continue
            fs.append((i * k + j, ((i + 1) % m) * k + j, ((i + 1) % m) * k + q, i * k + q)); mi.append(1 if math.dist(prof[j], prof[q]) < small else 0)
    if not full: fs += [tuple(range(k)), tuple(n * k + j for j in reversed(range(k)))]; mi += [2, 2]
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); o = _add(name, me, mats[0], parent, loc, rot, 32); me.materials.clear(); [me.materials.append(x) for x in mats]
    for p, x in zip(me.polygons, mi): p.material_index = x; p.use_smooth = x != 2
    import bmesh; b = bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free(); return o
def assemble(items, fps=30, d=.42, far=5.5, seed=3):
    """items = [(object, t_land, direction or None)]: the part flies in fast (motion blur), overshoots a little and snaps. Every landing is a sound cue; returns the times."""
    g = random.Random(seed); out = []
    for o, t, v in items:
        v = Vector(v or (g.uniform(-1, 1), g.uniform(-.6, .4), 1.1)).normalized(); L = o.location.copy(); R = o.rotation_euler.copy(); w = [g.uniform(-1.1, 1.1) for _ in range(3)]
        for f in range(int((t - d) * fps) - 1, int((t + .24) * fps) + 1):
            u = min(1, max(0, (f / fps - (t - d)) / d)); e = 1 - u ** 1.7 if u < 1 else 0; s = max(0, f / fps - t); r = -.035 * math.sin(s * 26) * math.exp(-s * 15) if u >= 1 else 0
            o.location = L + v * (far * e + r); o.rotation_euler = [a + b * e for a, b in zip(R, w)]; o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
        for q in [x for x in family(o)]:
            for f, h in ((0, True), (int((t - d) * fps), False)): q.hide_render = h; q.keyframe_insert("hide_render", frame=f)
        o.location = L; o.rotation_euler = R; out.append(t)
    return out
def stage(floor="#A9ABB1", dark=(), fps=30, warm=(1., .96, .92), key=2.1, night="#08080B"):
    """curved photo studio. dark = [(t0, t1, level)]: the light fades between t0 and t1 (white world -> black X-ray world) with red and cool rims staying on."""
    sc = bpy.context.scene; w = bpy.data.worlds.new("st"); sc.world = w; w.use_nodes = True; w.node_tree.nodes.clear(); t = N(w.node_tree); g = t.n("ShaderNodeTexCoord").outputs["Generated"]; s = t.n("ShaderNodeSeparateXYZ"); t.l.new(g, s.inputs[0]); x, y, z = s.outputs; az = t.m("DIVIDE", t.m("ARCTAN2", y, x), TAU)
    sb = lambda lo, hi, zl, zh, e: t.m("MULTIPLY", t.m("MULTIPLY", t.m("MULTIPLY", t.rng(az, lo - .02, lo + .02), t.rng(az, hi - .02, hi + .02, 1., 0.)), t.m("MULTIPLY", t.rng(z, zl - .06, zl + .06), t.rng(z, zh - .06, zh + .06, 1., 0.))), e)
    E = t.m("ADD", t.m("ADD", sb(-.44, -.33, -.05, .8, 3.2), sb(-.14, -.08, -.2, .85, 2.4)), t.m("ADD", sb(.12, .36, .25, .7, 1.4), t.m("MULTIPLY", t.rng(z, .7, .97), 1.8))); b = t.n("ShaderNodeBackground"); t.l.new(t.m("ADD", E, .16), b.inputs[1]); b.inputs[0].default_value = (*warm, 1); mul = t.n("ShaderNodeValue", name="amb"); mul.outputs[0].default_value = 1.; t.l.new(t.m("MULTIPLY", t.m("ADD", E, .16), mul.outputs[0]), b.inputs[1]); o = t.n("ShaderNodeOutputWorld"); t.l.new(b.outputs[0], o.inputs[0])
    pr = [(-14, 0), (7, 0)] + [(7 + 5 * math.sin(math.radians(q)), 5 - 5 * math.cos(math.radians(q))) for q in range(6, 91, 6)] + [(12, 26)]; me = bpy.data.meshes.new("cyc"); me.from_pydata([(X, yy, zz) for X in (-40, 40) for yy, zz in pr], [], [(i, i + 1, len(pr) + i + 1, len(pr) + i) for i in range(len(pr) - 1)]); fl = _add("cyc", me, surface("cyc", floor, .42, 0., grain=.12, spec=.3), None, (0, 0, 0), (0, 0, 0), 60)
    ft = fl.data.materials[0].node_tree; fb = ft.nodes["Principled BSDF"]; src = fb.inputs["Base Color"].links[0].from_socket; F = N(ft); nv = F.n("ShaderNodeValue", name="night"); F.l.new(F.mix(nv.outputs[0], src, lin(night)), fb.inputs["Base Color"]); nv = nv.outputs[0]; nv.default_value = 0.   # only the room goes black, the machine stays lit
    ls = []
    for n, loc, e, ang, c, sh in (("key", (-5, -5, 8), key, 7, warm, True), ("fill", (6, -7, 3), key * .22, 25, (.9, .94, 1), False)):
        L = bpy.data.lights.new(n, "SUN"); L.energy = e; L.angle = math.radians(ang); L.color = c; L.use_shadow = sh; L.use_contact_shadow = sh; L.shadow_cascade_max_distance = 45; q = bpy.data.objects.new(n, L); sc.collection.objects.link(q); q.rotation_euler = (-Vector(loc)).to_track_quat("-Z", "Y").to_euler(); ls.append((L, e))
    for n, loc, e, c in (("rimR", (4.5, 3.2, 3.4), 170, (1, .10, .10)), ("rimW", (-4.4, 2.8, 4.2), 260, (.80, .90, 1))):
        L = bpy.data.lights.new(n, "AREA"); L.energy = 0; L.size = 2.2; L.color = c; q = bpy.data.objects.new(n, L); sc.collection.objects.link(q); q.location = loc; q.rotation_euler = (Vector((0, 0, 1)) - q.location).to_track_quat("-Z", "Y").to_euler(); ls.append((L, -e))
    v = mul.outputs[0]
    for t0, t1, lv in dark:
        for tt_, a in ((t0, 0.), (t1, 1.)):
            k = 1 - (1 - lv) * a; nv.default_value = a; nv.keyframe_insert("default_value", frame=tt_ * fps); v.default_value = .55 + .45 * k; v.keyframe_insert("default_value", frame=tt_ * fps)
            for L, e in ls: L.energy = e * (.78 + .22 * k) if e > 0 else -e * a; L.keyframe_insert("energy", frame=tt_ * fps)
    return fl
def grains(name, n, m, parent, r, z, keep=(-45, 225), s=.045, seed=1, face=None):            # rice, coins, sand: one joined mesh of small ellipsoids
    g = random.Random(seed); vs, fs = [], []
    for i in range(n):
        a = math.radians(g.uniform(*keep)); R = r * math.sqrt(g.random()); P = Vector((R * math.cos(a), R * math.sin(a), z + g.uniform(-.02, .03)))
        if face: P = Vector(face(g))
        q = Vector((g.gauss(0, 1), g.gauss(0, 1), g.gauss(0, .45))).normalized().to_track_quat("Z", "Y"); b = len(vs)
        for j in range(1, 6):
            for k in range(8): th = math.pi * j / 6; ph = TAU * k / 8; vs.append(P + q @ Vector((s * .42 * math.sin(th) * math.cos(ph), s * .42 * math.sin(th) * math.sin(ph), s * 1.25 * math.cos(th))))
        fs += [(b + j * 8 + k, b + j * 8 + (k + 1) % 8, b + (j + 1) * 8 + (k + 1) % 8, b + (j + 1) * 8 + k) for j in range(4) for k in range(8)] + [tuple(b + k for k in range(8)), tuple(b + 32 + k for k in reversed(range(8)))]
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); return _add(name, me, m, parent, (0, 0, 0), (0, 0, 0), 80)
