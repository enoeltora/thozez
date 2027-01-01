exec(open("/home/claude/kedut/eye.py").read())
from dyn import NU, NBU
def attrs(o, **k):
    for n, v in k.items(): a = o.data.attributes.new(n, "FLOAT", "POINT"); a.data.foreach_set("value", np.asarray(v, np.float32).ravel())
def grid(nm, ss, m, fn):
    u, s = np.meshgrid(np.linspace(0, 1, NU + 1), ss); u, s = u.ravel(), s.ravel(); x, z, d = fn(u, s)[:3]; n = NU + 1; me = bpy.data.meshes.new(nm)
    me.from_pydata(np.stack([x, -d, z], 1).tolist(), [], [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(len(ss) - 1) for i in range(NU)]); o = _add(nm, me, m, None, (0, 0, Z0), (0, 0, 0), 180); return o, u, s
def att(t, n): x = t.n("ShaderNodeAttribute"); x.attribute_name = n; return x.outputs["Fac"]
def val(t, n, keys):
    x = t.n("ShaderNodeValue", name=n); s = x.outputs[0]
    for f in F: s.default_value = float(keys(max(0, f / FPS))); s.keyframe_insert("default_value", frame=f)
    return s
# pink wet tissue that fills the corners of the eye
fil = turn("fil", [(1.0 * math.sin(math.pi * j / 24), -math.cos(math.pi * j / 24)) for j in range(25)], surface("conj", "#B8605C", .25, 0., grain=.3, coat=.8), None, (0, 0, Z0), n=64); cj = fil.data.materials[0]; tq = N(cj.node_tree); sx_ = tq.n("ShaderNodeSeparateXYZ"); tq.l.new(tq.n("ShaderNodeTexCoord").outputs["Object"], sx_.inputs[0]); cb_ = base(cj); tq.l.new(tq.mix(tq.rng(tq.m("ABSOLUTE", sx_.outputs[0]), .62, .80), lin("#D9CDC2"), lin("#B8605C")), cb_.inputs["Base Color"]); fil.scale = (1.97, 1.05, 1.40)
# ---------- skin with a window that opens along the muscle ring ----------
sk = surface("skin", "#A07462", .50, 0., grain=.55, coat=.04); b = unl(sk); t = N(sk.node_tree); u_, s_, lp, r_ = (att(t, n) for n in ("u", "s", "lip", "r")); tc = t.n("ShaderNodeTexCoord").outputs["Object"]
nz = t.n("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.2; nz.inputs["Detail"].default_value = 4; t.l.new(tc, nz.inputs["Vector"]); wn = t.m("MULTIPLY", t.m("SUBTRACT", nz.outputs[0], .5), .10); K = val(t, "K", dyn.wipe)
ina = t.m("SUBTRACT", K, t.m("ADD", u_, t.m("ADD", wn, .05))); inb = t.m("SUBTRACT", t.m("ADD", .90, t.m("MULTIPLY", wn, .9)), s_); inc = t.m("SUBTRACT", s_, .018); ins = t.m("MINIMUM", t.m("MINIMUM", t.m("MULTIPLY", ina, 6.), inb), t.m("MULTIPLY", inc, 3.))
t.l.new(t.m("LESS_THAN", ins, 0.), b.inputs["Alpha"]); sk.blend_method = "CLIP"; sk.shadow_method = "CLIP"
src = b.inputs["Base Color"].links[0].from_socket; col = t.mix(t.m("MULTIPLY", t.rng(nz.outputs[0], .35, .7), .30), src, lin("#8A4A3C")); col = t.mix(lp, col, lin("#B4524A")); col = t.mix(t.m("MULTIPLY", t.rng(ins, -.07, -.012), t.m("GREATER_THAN", K, .01)), col, lin("#8C0E12")); t.l.new(col, b.inputs["Base Color"])
H = val(t, "hot", lambda q: dyn.hot(q) * (.25 + .75 * dyn.q(q))); b.inputs["Emission Color"].default_value = (1, .035, .03, 1); t.l.new(t.m("MULTIPLY", t.m("MULTIPLY", r_, H), .38), b.inputs["Emission Strength"])
vo = t.n("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 26; t.l.new(tc, vo.inputs["Vector"]); bp = t.n("ShaderNodeBump"); bp.inputs["Strength"].default_value = .32; bp.inputs["Distance"].default_value = .012; fn_ = t.n("ShaderNodeTexNoise"); fn_.inputs["Scale"].default_value = 42; fn_.inputs["Detail"].default_value = 3; t.l.new(tc, fn_.inputs["Vector"]); t.l.new(t.m("ADD", t.rng(vo.outputs[0], .0, .35), t.m("MULTIPLY", fn_.outputs[0], 1.2)), bp.inputs["Height"]); t.l.new(bp.outputs[0], b.inputs["Normal"])
SS = np.r_[-.34, -.24, -.14, -.07, -.02, 0, .006, .014, np.linspace(.025, .55, 46), np.linspace(.565, 1, 26), 1 + np.linspace(.03, 1, 30) ** 1.1]
SKIN, su, ss_ = grid("SKIN", SS, sk, lambda u, s: dyn.skin(u, s, 1.2)); G_ = dyn.twd(su, ss_)[1]; attrs(SKIN, u=su, s=ss_, lip=np.exp(-np.maximum(ss_, 0) / .03) * .85 + .22 * np.exp(-((ss_ - .12) / .12) ** 2), r=G_)
# ---------- the ring muscle: 24 bundles, one small group in the lower lid is the hero ----------
mm = surface("musc", "#9A1A1C", .42, 0., grain=.35, coat=.28); b = unl(mm); t = N(mm.node_tree); u_, s_, gr, tn, ca = (att(t, n) for n in ("u", "s", "grp", "ten", "cav")); cb = t.n("ShaderNodeCombineXYZ"); t.l.new(t.m("MULTIPLY", u_, 26.), cb.inputs[0]); t.l.new(t.m("MULTIPLY", s_, 330.), cb.inputs[1]); fn_ = t.n("ShaderNodeTexNoise"); fn_.inputs["Scale"].default_value = 1.; fn_.inputs["Detail"].default_value = 2; t.l.new(cb.outputs[0], fn_.inputs["Vector"])
cb2 = t.n("ShaderNodeCombineXYZ"); t.l.new(t.m("MULTIPLY", u_, 9.), cb2.inputs[0]); t.l.new(t.m("MULTIPLY", s_, 60.), cb2.inputs[1]); n2 = t.n("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 1.; t.l.new(cb2.outputs[0], n2.inputs["Vector"])
col = t.mix(t.rng(fn_.outputs[0], .34, .68), lin("#5A070B"), lin("#C2302A")); col = t.mix(t.m("MULTIPLY", t.rng(n2.outputs[0], .42, .7), .45), col, lin("#D8735C")); col = t.mix(t.m("MULTIPLY", ca, .85), col, lin("#26030A")); col = t.mix(tn, col, lin("#D9C3AE")); W_ = val(t, "W", dyn.work); GY = val(t, "gray", dyn.gray); HT = val(t, "hot", lambda q: dyn.gray(q) * (.35 + .65 * dyn.q(q)))
gcol = t.mix(t.rng(fn_.outputs[0], .34, .68), lin("#1A1B20"), lin("#4A4C55")); gcol = t.mix(ca, gcol, lin("#08080B")); ng = t.m("MULTIPLY", GY, t.m("SUBTRACT", 1., gr)); rc = t.mix(t.rng(fn_.outputs[0], .34, .68), lin("#8E060C"), lin("#FF3A34")); col = t.mix(t.m("MULTIPLY", GY, gr), col, rc); t.l.new(t.mix(ng, col, gcol), b.inputs["Base Color"])
hi_ = t.m("SUBTRACT", 1., ca); b.inputs["Emission Color"].default_value = (1, .06, .035, 1); t.l.new(t.m("MULTIPLY", hi_, t.m("ADD", t.m("MULTIPLY", W_, .10), t.m("MULTIPLY", t.m("MULTIPLY", HT, gr), .50))), b.inputs["Emission Strength"])
bp = t.n("ShaderNodeBump"); bp.inputs["Strength"].default_value = .55; bp.inputs["Distance"].default_value = .012; t.l.new(fn_.outputs[0], bp.inputs["Height"]); t.l.new(bp.outputs[0], b.inputs["Normal"])
MS = np.linspace(.012, 1.06, NBU * 6 + 1); uu, mm_ = np.meshgrid(np.linspace(0, 1, NU + 1), MS); uu, mm_ = uu.ravel(), mm_.ravel(); wb = mm_ * NBU + .30 * np.sin(TAU * (2 * uu) + mm_ * 9) * np.sin(mm_ * 3) + .16 * np.sin(TAU * 7 * uu + mm_ * 31); ph = np.abs(np.sin(math.pi * wb)); REL = ph ** .55
GRP = dyn.mj((wb - 2.0) / .15) * (1 - dyn.mj((wb - 7.0) / .15)) * dyn.mj((uu - dyn.U0 + .115) / .05) * (1 - dyn.mj((uu - dyn.U0 - .105) / .05)); TEN = .9 * np.exp(-((uu - .5) / .022) ** 2) * (1 - dyn.mj((mm_ - .25) / .5)) + .6 * np.exp(-(np.minimum(uu, 1 - uu) / .012) ** 2) * (1 - dyn.mj((mm_ - .2) / .4))
MUS, _, _ = grid("MUS", MS, mm, lambda u, s: dyn.musc(u, s, REL, 1.2)); attrs(MUS, u=uu, s=mm_, grp=GRP, ten=TEN, cav=np.clip(1 - ph / .45, 0, 1) ** 1.3)
# ---------- lashes and brow ----------
hr = np.random.default_rng(8); HV, HF, HU, HK = [], [], [], []; nv = 0; v = np.linspace(0, 1, 8)[:, None]
def hair(P, r, u, k):
    global nv
    n = len(P); tg = np.gradient(P, axis=0); a = np.cross(tg, [0, 1, .01]); a /= np.linalg.norm(a, axis=1)[:, None] + 1e-9; c = np.cross(tg, a); c /= np.linalg.norm(c, axis=1)[:, None] + 1e-9; rr = r * (1 - .93 * np.linspace(0, 1, n) ** 1.3)
    HV.append(np.stack([P + rr[:, None] * (math.cos(h * TAU / 4) * a + math.sin(h * TAU / 4) * c) for h in range(4)], 1).reshape(-1, 3)); HU.append(np.full(4 * n, u)); HK.append(np.full(4 * n, k)); HF.extend([(nv + i * 4 + h, nv + i * 4 + (h + 1) % 4, nv + (i + 1) * 4 + (h + 1) % 4, nv + (i + 1) * 4 + h) for i in range(n - 1) for h in range(4)]); nv += 4 * n
for i, a in enumerate(np.linspace(11, 163, 84)):
    a = math.radians(a + hr.uniform(-1, 1)); c = math.cos(a); ln = .62 * hr.uniform(.78, 1.1) * (.62 + .38 * math.sin(a)) * (1 + .2 * c); o = np.array([.55 * c + hr.uniform(-.1, .1), -.72, .10]); hair(ln * (v * o + v ** 2 * np.array([.16 * c, .10, .62])), .0165, a / TAU, 1)
for i, a in enumerate(np.linspace(200, 348, 50)):
    a = math.radians(a + hr.uniform(-1.3, 1.3)); c = math.cos(a); ln = .30 * hr.uniform(.7, 1.15); o = np.array([.55 * c + hr.uniform(-.14, .14), -.66, -.34]); hair(ln * (v * o + v ** 2 * np.array([.1 * c, .12, -.25])), .0105, a / TAU, 2)
for _ in range(1000):
    w = hr.beta(1.15, 1.35); x = -1.85 + 4.0 * w; mid = 2.38 + .40 * math.sin(math.pi * (.15 + .72 * w)) - .10 * w; th_ = .30 * (1 - .80 * w ** 1.6) * min(1, .55 + w * 4); z = mid + hr.uniform(-1, 1) * th_; an = math.radians(78 - 78 * min(1, w * 1.9) - 16 * w) + hr.normal(0, .13) - .28 * (z - mid) / th_; ln = hr.uniform(.32, .52); q = np.array([x, 0, z]) + ln * v * np.array([math.cos(an), 0, math.sin(an)]); q[:, 1] = -dyn.depth(q[:, 0], q[:, 2]) - .05 * np.sin(np.pi * v[:, 0] * .8) - .005; hair(q, .013, 0, 0)
HV = np.concatenate(HV); me = bpy.data.meshes.new("HAIR"); me.from_pydata(HV.tolist(), [], HF); HAIR = _add("HAIR", me, surface("lash", "#07070A", .7, 0., grain=.1, spec=.15), None, (0, 0, Z0), (0, 0, 0), 180)
np.savez(LOOK_DIR + "/geo.npz", su=su, ss=ss_, mu=uu, ms=mm_, rel=REL, hv=HV, hu=np.concatenate(HU), hk=np.concatenate(HK)); vis([MUS], [(2.3, 15.0)])
# ---------- gaze, pupil ----------
for f in F: y_, p_ = dyn.gaze(max(0, f / FPS)); kf(E, "rotation_euler", (math.radians(90 + p_), 0, math.radians(y_)), f)
pb = base(blk); pb.inputs["Emission Color"].default_value = (1, .028, .012, 1); anim(pb.inputs["Emission Strength"], [(-1, 0), (25.72, 0), (25.86, 1.5), (27.2, 1.35), (27.7, 0)])
G.location = (0, 0, Z0)
# ---------- three triggers ----------
def put(o, t0, x, z, t1=20.95):
    for f in range(int((t0 - .2) * 30), int((t1 + 1) * 30)):
        t = f / FPS; e = spring_to(t - t0, 1.15, .78); k = mj((t - t1 - .1 * x) / .7); kf(o, "location", (x, -3.3, Z0 + z - 2.6 * (1 - e) - 3.2 * k + .035 * math.sin(2.2 * t + x)), f); kf(o, "scale", (max(.001, .35 + .65 * min(1, e)),) * 3, f); kf(o, "rotation_euler", (0, 0, .30 * math.sin(1.1 * (t - t0) + x) + .9 * (1 - e)), f)
    vis([o_ for o_ in family(o) if o_.type == "MESH"], [(t0 - .02, t1 + .85)])
mo = emp("moon"); R, r, dx = .50, .43, .24; a0 = math.acos((R * R + dx * dx - r * r) / (2 * R * dx)); pO = [(R * math.cos(a), R * math.sin(a)) for a in np.linspace(a0 + .03, TAU - a0 - .03, 60)]; b0 = math.atan2(R * math.sin(a0), R * math.cos(a0) - dx); pI = [(dx + r * math.cos(a), r * math.sin(a)) for a in np.linspace(TAU - b0 - .03, b0 + .03, 60)]; im = surface("moon", "#EAF0FA", .30, .25, grain=.5, coat=.5); unl(im, (.62, .76, 1.), .22); pm = plate("moonp", pO + pI, .20, im, mo, (.06, 0, 0), (math.pi / 2, .35, 0), .05)
kn = emp("knot"); rk = np.random.default_rng(3); ks = np.linspace(0, TAU, 260)[:-1]; co3 = sum(np.outer(np.sin(k * ks + rk.uniform(0, 6.3)), rk.normal(0, 1, 3)) / k ** .25 for k in range(2, 12)); co3 = co3 / (np.linalg.norm(co3, axis=1)[:, None] + .7) * .74; rp = pal("red", .25); tube("knotc", [tuple(p) for p in co3], .034, rp[0], kn, cyc=True, res=4)
cu = emp("cup"); ct = emp("cupt", (0, 0, 0), cu, (math.radians(24), 0, 0)); cw = surface("cer", "#EFE9E2", .18, 0., grain=.15, coat=.9); co_ = surface("cof", "#2A0F06", .06, 0., grain=.1, coat=1.)
turn("cupb", [(0, -.34), (.20, -.34), (.22, -.31), (.30, -.22), (.38, .02), (.415, .30), (.40, .32), (.385, .30), (.35, .03), (.27, -.18), (0, -.24)], cw, ct, n=96); turn("cupr", [(.372, -.06), (.382, -.06), (.402, .09), (.394, .09)], rp[0], ct, n=96); disc("cofd", .378, .012, co_, ct, (0, 0, .24), n=96); tube("cuph", [(.36, 0, .17), (.50, 0, .19), (.58, 0, .07), (.53, 0, -.07), (.33, 0, -.12)], .038, cw, ct, res=6); turn("sau", [(0, -.37), (.34, -.37), (.56, -.29), (.58, -.275), (.55, -.27), (.33, -.34), (0, -.34)], cw, ct, n=96)
stm = addmat("steam", "#CFE0F5", .0, .0, extra=None); ste = stm.node_tree.nodes  # soft steam: facing-based glow
for nd in ste:
    if nd.type == "MATH" and nd.operation == "ADD": nd.inputs[0].default_value = .0
ST = []
put(mo, 17.95, -1.28, -2.15); put(kn, 19.0, 0., -2.25); put(cu, 19.75, 1.22, -2.2)
# ---------- penlight of the doctor ----------
pe = emp("pen"); tgp = Vector((-.2, -2.6, Z0 + .1)); bd = surface("pbody", "#C9CED8", .22, 1., brush=.3); turn("pb", [(0, 0), (.13, 0), (.155, .03), (.155, .30), (.135, .34), (.135, .42), (.15, .45), (.15, 2.6), (.10, 2.7), (0, 2.7)], bd, pe, n=64); turn("pg", [(.157, .60), (.166, .62), (.166, 1.3), (.157, 1.32)], rp[0], pe, n=64); ln_ = surface("plens", "#FFFFFF", .1, 0.); unl(ln_, (1., .93, .8), 3.); disc("pl", .115, .02, ln_, pe, (0, 0, -.008), n=48)
spt = bpy.data.lights.new("pspot", "SPOT"); spt.color = (1, .93, .82); spt.spot_size = math.radians(40); spt.spot_blend = .8; spt.use_shadow = False; so = bpy.data.objects.new("pspot", spt); bpy.context.scene.collection.objects.link(so); 
for f in range(int(22.3 * 30), int(25.4 * 30)):
    t = f / FPS; e = mj((t - 22.45) / .95) * (1 - mj((t - 24.45) / .7)); p = Vector((.72 + .22 * math.sin(1.5 * (t - 23.3)) + 3.2 * (1 - e), -3.0, Z0 - 1.0 - 2.4 * (1 - e))); d = (p - tgp).normalized(); kf(pe, "location", p, f); kf(pe, "rotation_euler", d.to_track_quat("Z", "Y").to_euler(), f); kf(so, "location", p - d * .05, f); kf(so, "rotation_euler", (Vector((.05, -1.6, Z0 + .05)) - p).to_track_quat("-Z", "Y").to_euler(), f); spt.energy = 420 * mj((t - 23.15) / .25) * (1 - mj((t - 24.4) / .25)); spt.keyframe_insert("energy", frame=f)
vis([o for o in family(pe) if o.type == "MESH"], [(22.35, 25.3)])
fl_ = bpy.data.lights.new("flash", "POINT"); fl_.use_shadow = False; fl_.shadow_soft_size = .2; fo = bpy.data.objects.new("flash", fl_); bpy.context.scene.collection.objects.link(fo); fo.location = (.5, -7, Z0 + .8)
for t_, v_ in ((0, 0), (25.66, 0), (25.73, 5200), (25.9, 2600), (26.25, 700), (27.3, 500), (27.7, 0)): fl_.energy = v_; fl_.keyframe_insert("energy", frame=t_ * FPS)
# ---------- stage, camera ----------
fl = stage(dark=[(-1, -.5, .035)]); fl.location.z = -6.5; bpy.data.lights["rimR"].specular_factor = 0; bpy.data.lights["rimR"].diffuse_factor = .3
for n_, loc, e, c_, tg in (("frL", (-3.6, -2.2, Z0 + 2.4), 46, (.45, .72, 1), (0, 0, Z0)), ("frR", (3.8, -1.6, Z0 - 1.2), 40, (1, .18, .07), (0, 0, Z0)), ("prop", (-2.5, -7.5, Z0 + .5), 60, (1, .93, .86), (0, -3.3, Z0 - 2.2))):
    L = bpy.data.lights.new(n_, "AREA"); L.energy = e; L.size = 1.6; L.color = c_; L.use_shadow = False; q = bpy.data.objects.new(n_, L); bpy.context.scene.collection.objects.link(q); q.location = loc; q.rotation_euler = (Vector(tg) - q.location).to_track_quat("-Z", "Y").to_euler()
T = emp("tg"); c = camera(50, None, T); colour_render(); fast(8); Z = Z0
KEY0 = ((.45, -10.2, Z + .12), (.05, 0, Z + .22), 50)
CK = [(0, *KEY0), (2.1, (.1, -9.5, Z + .05), (.06, 0, Z + .18), 50), (4.0, (-1.5, -12.0, Z + .5), (0, 0, Z + .25), 50), (6.2, (-.7, -11.4, Z + .3), (0, 0, Z + .25), 50), (8.5, (.3, -11.0, Z + .1), (.05, 0, Z + .2), 50), (10.3, (1.55, -6.1, Z - .55), (.70, -1.3, Z - .45), 50), (13.2, (.35, -5.7, Z - .95), (.66, -1.3, Z - .42), 50), (14.9, (-.5, -10.2, Z + .1), (.03, 0, Z + .15), 50), (16.7, (-.1, -9.7, Z), (.05, 0, Z + .15), 50), (18.3, (.25, -13.4, Z - .1), (0, 0, Z - .55), 50), (20.7, (-.25, -13.0, Z - .1), (0, 0, Z - .55), 50), (22.5, (-.8, -11.2, Z + .1), (.1, 0, Z + .05), 50), (24.4, (-.2, -10.8, Z), (.1, 0, Z + .05), 50), (25.9, (0, -8.7, Z + .1), (0, 0, Z + .2), 50), (27.3, (.15, -8.9, Z + .1), (0, 0, Z + .2), 50), (TOTAL, *KEY0)]
path_cam(c, CK, FPS, TOTAL); linear(); sc = bpy.context.scene; sc.render.fps = FPS; sc.frame_start = 0; sc.frame_end = N_ - 1; sc.view_settings.view_transform = "Standard"
for a in bpy.data.actions:
    for fc in a.fcurves:
        if fc.data_path == "hide_render":
            for k in fc.keyframe_points: k.interpolation = "CONSTANT"
from bpy_extras.object_utils import world_to_camera_view as w2c
LAB = {k: [] for k in ("mus", "grp")}; PT = dict(mus=Vector((-.9, -1.2, Z0 + 1.2)), grp=Vector((.78, -1.5, Z0 - .74)))
for f in range(N_):
    sc.frame_set(f)
    for k, p in PT.items(): v = w2c(sc, c, p); LAB[k].append((round(v.x * 1080, 1), round((1 - v.y) * 1920, 1)))
json.dump(LAB, open(LOOK_DIR + "/lab.json", "w")); bpy.ops.wm.save_as_mainfile(filepath=LOOK_DIR + "/film.blend"); print("SAVED")
