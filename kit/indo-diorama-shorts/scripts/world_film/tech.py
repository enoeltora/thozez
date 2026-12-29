"""tech.py: high-tech worlds (person, Dec 29 18:34: "let's add more high tech"). exec look, motion, mech, real, then this.
Circuit boards with light signals that travel along every trace, dense real components, a processor that opens to its silicon, scan lines."""
import math, random
CLOCK = []                                                                                    # value nodes that hold the time; run(total) animates them all
def _time(t): v = t.n("ShaderNodeValue", name="clock"); v.outputs[0].default_value = 0.; CLOCK.append(v); return v.outputs[0]
def run(total, fps=30):
    for v in CLOCK:
        for f in (0, int(total * fps)): v.outputs[0].default_value = f / fps; v.outputs[0].keyframe_insert("default_value", frame=f)
        for fc in v.id_data.animation_data.action.fcurves:
            for k in fc.keyframe_points: k.interpolation = "LINEAR"
def signal(name="signal", base="#A8662E", glow="#FF1420", glow2="#CFEFFF", speed=2.6, gap=5.5, tail=1.5, power=9.):
    """copper trace: mesh attributes `len` (distance along the trace) and `rnd`. A pulse with a tail runs along it. Object property `on` 0-1 switches the current on."""
    M = bpy.data.materials.new(name); M.use_nodes = True; t = N(M.node_tree); b = M.node_tree.nodes["Principled BSDF"]; A = lambda a, ty="GEOMETRY": t.n("ShaderNodeAttribute", attribute_type=ty, attribute_name=a).outputs["Fac"]
    ln, rn, on = A("len"), A("rnd"), A("on", "OBJECT"); tm = _time(t); ph = t.m("FRACT", t.m("SUBTRACT", t.m("ADD", t.m("DIVIDE", t.m("MULTIPLY", tm, t.m("ADD", speed * .7, t.m("MULTIPLY", rn, speed * .7))), gap), t.m("MULTIPLY", rn, 7.3)), t.m("DIVIDE", ln, gap)))
    p = t.m("MULTIPLY", t.rng(ph, 0., tail / gap, 1., 0.), t.rng(ph, 0., .02, 0., 1.)); p = t.m("MULTIPLY", t.m("POWER", p, 1.6), on); col = t.mix(t.rng(rn, .74, .76), lin(glow), lin(glow2))
    b.inputs["Base Color"].default_value = (*lin(base), 1); b.inputs["Metallic"].default_value = 1.; b.inputs["Roughness"].default_value = .30; t.put(b.inputs["Emission Color"], col); t.put(b.inputs["Emission Strength"], t.m("ADD", t.m("MULTIPLY", p, power), t.m("MULTIPLY", on, .05))); return M
def traces(name, paths, w, z, m, parent=None, h=.012):
    """flat copper strips with mitred corners. paths = [[(x, y), ...], ...]"""
    vs, fs, L, Rn = [], [], [], []; g = random.Random(5)
    for P in paths:
        P = [Vector((*p, 0)) for p in P]; s = 0.; r = g.random(); b0 = len(vs); n = len(P)
        for i, p in enumerate(P):
            if i: s += (p - P[i - 1]).length
            a = (P[i] - P[i - 1]).normalized() if i else (P[1] - P[0]).normalized(); c = (P[i + 1] - P[i]).normalized() if i < n - 1 else a; d = (a + c).normalized(); k = 1 / max(.5, d.dot(c)); q = Vector((-d.y, d.x, 0)) * w / 2 * k
            for sg, zz in ((1, z), (-1, z), (1, z + h), (-1, z + h)): v = p + q * sg; vs.append((v.x, v.y, zz)); L.append(s); Rn.append(r)
            if i: o = b0 + 4 * (i - 1); fs += [(o + 2, o + 3, o + 7, o + 6), (o, o + 2, o + 6, o + 4), (o + 3, o + 1, o + 5, o + 7)]
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs)
    for a, d in (("len", L), ("rnd", Rn)): me.attributes.new(a, "FLOAT", "POINT").data.foreach_set("value", d)
    o = _add(name, me, m, parent, (0, 0, 0), (0, 0, 0), 30); o["on"] = 0.; return o
def power(o, keys, fps=30):
    for t, v in keys: o["on"] = float(v); o.keyframe_insert('["on"]', frame=t * fps)
def bus(x0, y0, dx, dy, n, pitch, L1, turn, L2, L3=0.):                                        # n parallel traces leaving a chip edge: straight, 45 degrees, straight again
    """(dx, dy) = direction away from the chip; turn = signed 45-degree offset; the bundle keeps its spacing"""
    out = []; px, py = -dy, dx
    for i in range(n):
        o = (i - (n - 1) / 2) * pitch; a = L1 + (o if turn > 0 else -o) * -.414; p = [(x0 + px * o, y0 + py * o)]; q = (p[0][0] + dx * a, p[0][1] + dy * a); r = (q[0] + (dx * abs(turn) + px * turn), q[1] + (dy * abs(turn) + py * turn)); p += [q, r, (r[0] + dx * (L2 + L3 * (i % 3) / 2), r[1] + dy * (L2 + L3 * (i % 3) / 2))]; out.append(p)
    return out
def _joined(name, boxes, m, parent, bev=.006):                                                 # many small boxes in one mesh: (x, y, z centre, sx, sy, sz)
    vs, fs = [], []
    for x, y, z, a, b, c in boxes: k = len(vs); vs += [(x + sx * a / 2, y + sy * b / 2, z + sz * c / 2) for sz in (-1, 1) for sy in (-1, 1) for sx in (-1, 1)]; fs += [(k, k + 2, k + 3, k + 1), (k + 4, k + 5, k + 7, k + 6), (k, k + 1, k + 5, k + 4), (k + 2, k + 6, k + 7, k + 3), (k, k + 4, k + 6, k + 2), (k + 1, k + 3, k + 7, k + 5)]
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); o = _add(name, me, m, parent, (0, 0, 0), (0, 0, 0), 30); _bevel(o, bev, 2); return o
def smd(name, spots, R, parent, z=0., tan="#8A6B4A"):                                          # ceramic capacitors: [(x, y, rotated, size)] -> body + two tinned ends
    B, E = [], []
    for x, y, r, s in spots:
        l, w, h = .16 * s, .085 * s, .075 * s; f = lambda dx, a, b: (x, y + dx, z + h / 2, b, a, h) if r else (x + dx, y, z + h / 2, a, b, h); B.append(f(0, l * .62, w * .97)); E += [f(sg * l * .4, l * .24, w) for sg in (-1, 1)]
    return _joined(name + "B", B, real(name + "m", tan, .45, "cast", metal=0., wear=.2, bump=.3), parent), _joined(name + "E", E, R["steel"], parent)
def package(name, x, y, sx, sy, R, parent, z=0., pins=14, h=.13, mark=True):                   # black IC with gull-wing pins and a laser mark
    o = box(name, (sx, sy, h), R["black"], parent, (x, y, z + .05 + h / 2), bev=.018); P = [(x + (i - (pins - 1) / 2) * sx * .9 / pins, y + s * (sy / 2 + .035), z + .035, sx * .45 / pins, .09, .035) for i in range(pins) for s in (-1, 1)]; _joined(name + "P", P, R["steel"], parent, .004)
    if mark: disc(name + "d", .022, .004, R["dark"], parent, (x - sx * .4, y - sy * .36, z + .051 + h), n=24, ch=.001)
    return o
def silicon(name="silicon", glow="#FF1420", n=2048, seed=4):
    """bare die drawn like a real floor plan: rectangular blocks (memory arrays, logic, cores) with fine wiring, thin-film colours that shift with the angle. Object property `on` wakes the blocks one by one; data pulses run in the wiring."""
    g = np.random.default_rng(seed); C = np.zeros((n, n, 4), np.float32); E = np.zeros((n, n, 4), np.float32); C[..., :3] = (.30, .22, .12); C[..., 3] = 1; E[..., 3] = 1; Bk = []
    def split(x, y, w, h, d):
        if d == 0 or (d < 4 and g.random() < .20) or min(w, h) < 90: Bk.append((x, y, w, h)); return
        k = g.choice((.33, .5, .5, .62)); (split(x, y, int(w * k), h, d - 1), split(x + int(w * k), y, w - int(w * k), h, d - 1)) if w * g.uniform(.8, 1.25) > h else (split(x, y, w, int(h * k), d - 1), split(x, y + int(h * k), w, h - int(h * k), d - 1))
    split(40, 40, n - 80, n - 80, 6); film = [lin(q) for q in ("#2A2350", "#5B2140", "#7A4A22", "#1F5A58", "#27407A", "#3A3D48", "#4A1A24")]
    for x, y, w, h in Bk:
        x, y, w, h = x + 5, y + 5, w - 10, h - 10; yy, xx = np.mgrid[0:h, 0:w]; c = np.array(film[g.integers(len(film))]) * g.uniform(.7, 1.3); r = g.random(); kind = g.integers(3); L = np.zeros((h, w), np.float32)
        if kind == 0: bw, bh = g.integers(34, 60), g.integers(60, 120); cell = ((xx % bw) > 3) & ((yy % bh) > 4); tx = np.where(cell, .75 + .25 * ((yy % 6) < 3), 1.7); L[(yy % bh) < 3] = .7; L[(xx % bw) < 2] = .35                       # memory array
        elif kind == 1:                                                                                                            # logic: rows of random gates
            row = g.random((h // 8 + 1, w // 14 + 1)); row = np.kron(row, np.ones((8, 14)))[:h, :w]; tx = .55 + .9 * row; L = ((row > .90) * 1.).astype(np.float32); L[(yy % 64) < 2] = .5
        else: per = g.integers(9, 16); q = (xx if w < h else yy); tx = np.where((q % per) < per * .55, 1.35, .55); L = ((q % (per * 4)) < 2) * .9                                                      # bus
        C[y:y + h, x:x + w, :3] = c * tx[..., None]; E[y:y + h, x:x + w, 0] = L; E[y:y + h, x:x + w, 1] = r; E[y:y + h, x:x + w, 2] = (xx if w > h else yy) / 260. % 1.
    ims = []
    for q, A, sp in (("dieC", C, "Linear Rec.709"), ("dieE", E, "Non-Color")): im = bpy.data.images.new(name + q, n, n, float_buffer=True); im.colorspace_settings.name = sp; im.pixels.foreach_set(np.clip(A, 0, 1).ravel()); im.pack(); ims.append(im)
    M = bpy.data.materials.new(name); M.use_nodes = True; t = N(M.node_tree); b = M.node_tree.nodes["Principled BSDF"]; uv = t.n("ShaderNodeTexCoord").outputs["Generated"]; tm = _time(t); a, e = (t.n("ShaderNodeTexImage", image=im, interpolation="Smart") for im in ims); [t.l.new(uv, q.inputs[0]) for q in (a, e)]; s = t.n("ShaderNodeSeparateColor"); t.l.new(e.outputs[0], s.inputs[0]); line, rid, along = s.outputs
    lw = t.n("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .4; hs = t.n("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = 1.15; t.l.new(a.outputs[0], hs.inputs["Color"]); t.l.new(t.m("ADD", .38, t.m("MULTIPLY", lw.outputs["Facing"], .3)), hs.inputs["Hue"])
    t.l.new(hs.outputs[0], b.inputs["Base Color"]); b.inputs["Metallic"].default_value = .9; t.put(b.inputs["Roughness"], t.m("ADD", .20, t.m("MULTIPLY", rid, .16)))
    on = t.n("ShaderNodeAttribute", attribute_type="OBJECT", attribute_name="on").outputs["Fac"]; wake = t.rng(on, t.m("MULTIPLY", rid, .75), t.m("ADD", t.m("MULTIPLY", rid, .75), .25)); p = t.m("POWER", t.m("FRACT", t.m("SUBTRACT", t.m("ADD", along, rid), t.m("MULTIPLY", tm, t.m("ADD", .5, rid)))), 3.); t.put(b.inputs["Emission Color"], t.mix(t.rng(rid, .80, .81), lin(glow), (.55, .82, 1.)))
    t.put(b.inputs["Emission Strength"], t.m("MULTIPLY", wake, t.m("ADD", t.m("MULTIPLY", line, t.m("ADD", .35, t.m("MULTIPLY", p, 7.))), .02))); return M
def board(name, w, h, parent=None, color="#0B0C10"):
    m = real(name + "m", color, .38, "brushed", metal=.1, wear=0., grime=.7, bump=.4, coat=.35); o = plate(name, rounded(w, h, .15), .10, m, parent, (0, 0, -.05), (0, 0, 0), .015); return o
