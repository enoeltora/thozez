"""real.py: photo-real machines (person, Dec 29: "make 3d modeling more realistic", @anatomy.of.objects engine and car). exec look.py, motion.py, mech.py, then this.
Bare metal in a dark blue room: the realism comes from machining marks, casting grain, dirt in corners, worn edges and long studio strips in the reflections, not from colour."""
import math, random, numpy as np
def real(name, base, rough=.3, kind="lathe", metal=1., wear=.8, grime=.8, bump=1., tint=None, coat=0., spec=.5, edge=.05):
    """kind: lathe (turned/ground grooves around local z), brushed (long lines on local x), cast (sand-cast grain), polish (chrome with faint smears), paint (enamel over cast metal), rubber.
    tint = [(z0, hex), (z1, hex) ...] colour along local z, for heat-tinted pipes. Object property hi = 1 turns the part red."""
    M = bpy.data.materials.new(name); M.use_nodes = True; t = N(M.node_tree); b = M.node_tree.nodes["Principled BSDF"]; tc = t.n("ShaderNodeTexCoord").outputs["Object"]; sx = t.n("ShaderNodeSeparateXYZ"); t.l.new(tc, sx.inputs[0]); x, y, z = sx.outputs
    def noise(vec, sc, det=3., ro=.55): q = t.n("ShaderNodeTexNoise"); q.inputs["Scale"].default_value = sc; q.inputs["Detail"].default_value = det; q.inputs["Roughness"].default_value = ro; t.l.new(vec, q.inputs["Vector"]); return q.outputs[0]
    def vec(a, c, d): q = t.n("ShaderNodeCombineXYZ"); [t.put(q.inputs[i], v) for i, v in enumerate((a, c, d))]; return q.outputs[0]
    big = noise(tc, 2.1, 6., .62); mid = noise(tc, 11., 4.)
    if kind == "lathe":
        r = t.m("SQRT", t.m("ADD", t.m("MULTIPLY", x, x), t.m("MULTIPLY", y, y))); fine = t.m("ADD", t.m("MULTIPLY", noise(vec(t.m("MULTIPLY", x, 1.5), t.m("MULTIPLY", y, 1.5), t.m("MULTIPLY", z, 95.)), 1., 3.), .5), t.m("MULTIPLY", noise(vec(t.m("MULTIPLY", r, 95.), 0., t.m("MULTIPLY", z, .5)), 1., 3.), .5)); bs, dist, rv = .22, .006, .16
    elif kind == "brushed": fine = noise(vec(t.m("MULTIPLY", x, 2.), t.m("MULTIPLY", y, 120.), t.m("MULTIPLY", z, 120.)), 1., 3.); bs, dist, rv = .18, .005, .16
    elif kind in ("cast", "paint"): fine = noise(tc, 46., 5., .7); bs, dist, rv = (.55 if kind == "cast" else .22), .012, .14
    elif kind == "rubber": fine = noise(tc, 70., 3.); bs, dist, rv = .3, .01, .1
    else: fine = noise(vec(t.m("MULTIPLY", x, 5.), t.m("MULTIPLY", y, 5.), t.m("MULTIPLY", z, 26.)), 1., 4.); bs, dist, rv = .03, .004, .07
    ao = t.n("ShaderNodeAmbientOcclusion", samples=8); ao.inputs["Distance"].default_value = .22; dirt = t.m("MULTIPLY", t.rng(ao.outputs["AO"], .35, .95, 1., 0.), grime)
    ei = t.n("ShaderNodeAmbientOcclusion", samples=8, inside=True); ei.inputs["Distance"].default_value = edge; ed = t.m("MULTIPLY", t.m("MULTIPLY", t.rng(ei.outputs["AO"], .50, .88, 1., 0.), t.rng(mid, .30, .62)), wear)
    col = lin(base)
    if tint:
        cr = t.n("ShaderNodeValToRGB"); e = cr.color_ramp.elements; z0, z1 = tint[0][0], tint[-1][0]
        while len(e) < len(tint): e.new(.5)
        for q, (zz, h) in zip(e, tint): q.position = (zz - z0) / (z1 - z0); q.color = (*lin(h), 1)
        t.l.new(t.m("ADD", t.m("DIVIDE", t.m("SUBTRACT", z, z0), z1 - z0), t.m("MULTIPLY", t.m("SUBTRACT", big, .5), .16), clamp=True), cr.inputs[0]); col = cr.outputs[0]
    dk = lambda f, c: t.mix(f, c, (.018, .015, .013))
    c = t.mix(t.m("MULTIPLY", t.rng(big, .38, .72), .22), col, tuple(v * .55 for v in lin(base))); c = dk(t.m("MULTIPLY", dirt, .82), c); c = t.mix(ed, c, (.80, .82, .86)); hi = t.n("ShaderNodeAttribute", attribute_type="OBJECT", attribute_name="hi").outputs["Fac"]
    t.put(b.inputs["Base Color"], t.mix(hi, c, lin(RED))); t.put(b.inputs["Metallic"], t.mixf(hi, t.mixf(ed, t.mixf(dirt, metal, metal * .35), 1.), .4))
    r = t.m("ADD", rough, t.m("ADD", t.m("MULTIPLY", t.m("SUBTRACT", big, .5), .30), t.m("MULTIPLY", t.m("SUBTRACT", fine, .5), rv))); t.put(b.inputs["Roughness"], t.m("MAXIMUM", t.mixf(ed, t.mixf(dirt, r, .78), .20), .06))
    b.inputs["Specular IOR Level"].default_value = spec; b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = .10; t.put(b.inputs["Emission Color"], lin(RED)); t.put(b.inputs["Emission Strength"], t.m("MULTIPLY", hi, .12))
    bp = t.n("ShaderNodeBump"); bp.inputs["Strength"].default_value = bs * bump; bp.inputs["Distance"].default_value = dist; t.l.new(fine, bp.inputs["Height"]); t.l.new(bp.outputs[0], b.inputs["Normal"]); return M
def metals(): return dict(
    steel=real("Rsteel", "#A9AEB8", .24), ground=real("Rground", "#C3C8D2", .15, wear=.5, grime=.6), forged=real("Rforged", "#8A909B", .34, "cast", bump=.35, wear=.6), alu=real("Ralu", "#A2A8B3", .42, "cast", bump=.45, wear=.5), dark=real("Rdark", "#2B2E35", .36, "cast", bump=.5),
    chrome=real("Rchrome", "#D9DDE4", .09, "polish", wear=.3, grime=.5), black=real("Rblack", "#0E0F13", .30, "paint", metal=.25, wear=1., coat=.5), red=real("Rred", "#A3060D", .30, "paint", metal=.15, wear=.7, coat=.7), copper=real("Rcopper", "#B4622F", .28), brass=real("Rbrass", "#B98A3E", .26),
    ceramic=real("Rceramic", "#E4E2DC", .16, "polish", metal=0., wear=0., grime=.6, coat=.8), rubber=real("Rrubber", "#0B0B0C", .72, "rubber", metal=0., wear=0., grime=.5), heat=real("Rheat", "#B8B4AE", .16, "polish", tint=[(0, "#5A4FA0"), (.5, "#A8713C"), (1.2, "#C9B27A"), (2.2, "#C4C6CC")]))
def darkroom(power=.42, accent=(1., .10, .06), fps=30):
    """painted studio panorama: tall strip lights with soft ends, an overhead bank, a small red kicker; the camera sees a dark blue glow. Two real strips give near reflections and shadows."""
    W, H = 1024, 512; u, v = np.meshgrid((np.arange(W) + .5) / W, (np.arange(H) + .5) / H); az = (u - .5) * 360; el = (v - .5) * 180; img = np.zeros((H, W, 3), np.float32); sm = lambda a, lo, hi: np.clip((a - lo) / (hi - lo), 0, 1) ** 2 * (3 - 2 * np.clip((a - lo) / (hi - lo), 0, 1))
    def soft(ca, ce, wa, we, e, col, fa=3., fe=12., grid=0):
        d = np.abs((az - ca + 180) % 360 - 180); k = sm(-d, -wa / 2 - fa, -wa / 2) * sm(-np.abs(el - ce), -we / 2 - fe, -we / 2); k = k * (.72 + .28 * np.cos((el - ce) / we * 3))
        if grid: k = k * (.55 + .45 * (np.abs((el / grid) % 1 - .5) < .42))
        img[...] += (k * e)[..., None] * np.array(col, np.float32)
    img += (.010 + .018 * sm(el, -40, 80))[..., None] * np.array([.55, .75, 1.25], np.float32)
    # azimuth in this panorama: camera side (-y) = 90, right (+x) = 0 ... measured with soft(): left strip, right strip, back rim, overhead, low red kicker
    soft(160, 12, 13, 92, 7.5, (.80, .90, 1.), grid=11); soft(196, 5, 4, 80, 4., (.7, .85, 1.)); soft(18, 10, 8, 84, 9., (.86, .94, 1.)); soft(-40, 18, 26, 44, 1.5, (.55, .75, 1.)); soft(-118, 14, 7, 70, 8., (.75, .88, 1.)); soft(90, 74, 170, 14, 3.4, (.92, .96, 1.), 20, 8); soft(62, -34, 24, 12, 1.5, accent, 8, 8); soft(112, 16, 34, 46, .95, (.78, .88, 1.), 26, 26); soft(66, -4, 14, 40, .55, (.75, .86, 1.), 14, 20)
    im = bpy.data.images.new("pano", W, H, float_buffer=True); a = np.ones((H, W, 4), np.float32); a[..., :3] = img * power; im.pixels.foreach_set(a.ravel()); im.pack()
    sc = bpy.context.scene; w = bpy.data.worlds.new("room"); sc.world = w; w.use_nodes = True; w.node_tree.nodes.clear(); t = N(w.node_tree); en = t.n("ShaderNodeTexEnvironment", image=im); b1 = t.n("ShaderNodeBackground"); t.l.new(en.outputs[0], b1.inputs[0]); win = t.n("ShaderNodeSeparateXYZ"); t.l.new(t.n("ShaderNodeTexCoord").outputs["Window"], win.inputs[0]); X, Y, _ = win.outputs
    d = t.m("SQRT", t.m("ADD", t.m("POWER", t.m("DIVIDE", t.m("SUBTRACT", X, .5), .62), 2.), t.m("POWER", t.m("DIVIDE", t.m("SUBTRACT", Y, .56), .50), 2.))); g = t.rng(d, 0., 1.05, 1., 0.); d2 = t.m("SQRT", t.m("ADD", t.m("POWER", t.m("SUBTRACT", X, .95), 2.), t.m("POWER", t.m("SUBTRACT", Y, .18), 2.))); g2 = t.rng(d2, 0., .75, 1., 0.)
    c = t.mix(g, (.0012, .0014, .0024), (.011, .018, .034)); c = t.mix(t.m("MULTIPLY", g2, .5), c, (.022, .004, .004)); b2 = t.n("ShaderNodeBackground"); t.l.new(c, b2.inputs[0]); mx = t.n("ShaderNodeMixShader"); t.l.new(t.n("ShaderNodeLightPath").outputs["Is Camera Ray"], mx.inputs[0]); t.l.new(b1.outputs[0], mx.inputs[1]); t.l.new(b2.outputs[0], mx.inputs[2]); o = t.n("ShaderNodeOutputWorld"); t.l.new(mx.outputs[0], o.inputs[0])
    for n, loc, sx, sy, e, col, sh in (("stripL", (-4.2, -3.4, 3.6), .5, 5.5, 520, (.86, .93, 1.), True), ("stripR", (4.8, 1.6, 3.0), .35, 5.5, 420, (.70, .85, 1.), False), ("kick", (3.0, -2.6, -2.2), 1.6, .4, 26, accent, False)):
        L = bpy.data.lights.new(n, "AREA"); L.shape = "RECTANGLE"; L.size = sx; L.size_y = sy; L.energy = e * power; L.color = col; L.use_shadow = sh; L.use_contact_shadow = False; q = bpy.data.objects.new(n, L); sc.collection.objects.link(q); q.location = loc; q.rotation_euler = (Vector((0, 0, 1.2)) - q.location).to_track_quat("-Z", "Y").to_euler()
    e = sc.eevee; e.use_gtao = True; e.gtao_distance = .35; e.gtao_factor = 1.3; e.use_ssr = True; e.use_ssr_halfres = True
def pipe(name, pts, r, m, parent=None, wall=.12, res=10): o = tube(name, pts, r, m, parent, res=res); return o
def fins(r0, r1, z0, z1, n, t=.045):                                               # closed profile of a finned barrel for cutturn: inner wall straight, fins outside
    p = [(r0, z0)]; s = (z1 - z0) / n
    for i in range(n): z = z0 + i * s; p += [(r0 + .10, z + .01), (r0 + .10, z + s * .5 - t / 2 - .012), (r0 + .115, z + s * .5 - t / 2), (r1 - .012, z + s * .5 - t / 2), (r1, z + s * .5 - t / 2 + .012), (r1, z + s * .5 + t / 2 - .012), (r1 - .012, z + s * .5 + t / 2), (r0 + .115, z + s * .5 + t / 2), (r0 + .10, z + s * .5 + t / 2 + .012)]
    return p + [(r0 + .10, z1 - .01), (r0, z1)]
