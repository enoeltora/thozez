# world colours per scene (linear): orange, red, yellow, coral, orange, red, plum
# (floor colour, colour high on the wall): red dominant, fading into black
C_OR, C_RD, C_YE, C_CO, C_BL, C_PL = ((0.62, 0.008, 0.014), (0.10, 0.002, 0.004)), ((0.055, 0.004, 0.006), (0.42, 0.004, 0.010)), ((0.70, 0.010, 0.016), (0.30, 0.003, 0.007)), None, ((0.05, 0.004, 0.006), (0.36, 0.004, 0.009)), ((0.30, 0.004, 0.009), (0.012, 0.002, 0.003))
C_TU = ((0.42, 0.005, 0.010), (0.06, 0.002, 0.003)); C_PC = ((0.60, 0.008, 0.014), (0.07, 0.002, 0.003))
W2 = 2.32; W3 = 4.45; W4 = 6.72; W5 = 9.25; W6 = 12.5; W7 = 16.95; W8 = 19.75; W9 = 22.3
SHOTS = [
 (0.0, "CEN", (0.35, -5.3, 1.75), (0.15, -4.75, 1.7), (0, 0, 1.62), (0, 0, 1.6), 40, 5.0, C_OR),
 (W2, "Z1", (-0.5, -5.2, 1.5), (0.3, -4.7, 1.5), (0, 0, 1.55), (0, 0, 1.55), 40, 4.5, C_RD),
 (W3, "Z2", (0.7, -5.6, 1.9), (0.2, -5.1, 1.75), (0, 0, 1.5), (0, 0, 1.5), 40, 5.0, C_YE),
 (W4, "Z2", (-1.7, -4.7, 1.3), (-0.8, -4.9, 1.5), (0, 0, 1.5), (0, 0, 1.5), 40, 5.0, C_YE),
 (W5, "Z3", (0.0, -4.6, 1.9), (0.0, 2.7, 1.75), (0, 0.2, 1.75), (0, 7.2, 1.68), 34, 5.0, C_TU),
 (W6, "Z4", (0.9, -5.2, 1.6), (-0.3, -4.8, 1.6), (0, 0, 1.55), (0, 0, 1.6), 40, 5.0, C_BL),
 (W7, "Z5", (-0.9, -5.4, 1.5), (-0.3, -5.1, 1.5), (0, 0, 1.4), (0, 0, 1.4), 40, 5.0, C_PC),
 (W8, "Z5", (0.9, -3.3, 1.1), (0.8, -2.9, 1.05), (0.66, -0.92, 0.78), (0.68, -0.92, 0.76), 40, 3.6, C_PC),
 (W9, "CEN", (-2.0, -5.0, 2.0), (-0.2, -4.7, 1.7), (0, 0, 1.6), (0, 0, 1.6), 40, 5.0, C_PL),
]
for _i, _s in enumerate(SHOTS):   # lift everything clear of the app buttons at the bottom
    if _s[1] == "Z3": continue
    _l = list(_s); dz = {1: 0.1, 2: 0.16, 3: 0.16, 5: 0.08, 7: 0.18}.get(_i, 0.3); ZF = 1.16 if _i in (1, 5) else 1.08
    for _k in (4, 5): _l[_k] = (_l[_k][0], _l[_k][1], _l[_k][2] - dz)
    for _k in (2, 3): _l[_k] = tuple(ZF * v if j < 2 else v for j, v in enumerate(_l[_k]))
    SHOTS[_i] = tuple(_l)
ROOTS = {"CEN": CEN, "Z1": Z1, "Z2": Z2, "Z3": Z3, "Z4": Z4, "Z5": Z5}
KIDS = {k: list(r.children_recursive) for k, r in ROOTS.items()}
TR = 0.62   # fast whip glide between scenes, never a cut
def _pose_at(i, t):
    s = SHOTS[i]; t1 = SHOTS[i + 1][0] if i + 1 < len(SHOTS) else TOTAL
    u = clamp((t - s[0]) / max(0.01, t1 - s[0])); u = 1 - (1 - u) ** 1.7 if s[1] != "Z3" else u * u * (3 - 2 * u)
    R = ROOTS[s[1]].matrix_world
    return R @ Vector(s[2]).lerp(Vector(s[3]), u), R @ Vector(s[4]).lerp(Vector(s[5]), u), s[6], s[7], s[1]
def shot(t):
    i = max(k for k in range(len(SHOTS)) if SHOTS[k][0] <= t); c, g, lens, fst, z = _pose_at(i, t); zs = {z}; w = 1.0
    if i > 0 and t < SHOTS[i][0] + TR:
        w = ease((t - SHOTS[i][0]) / TR) ; c0, g0, l0, f0, z0 = _pose_at(i - 1, SHOTS[i][0] - 1e-3)
        arc = math.sin(math.pi * w); c = c0.lerp(c, w); g = g0.lerp(g, w)
        if z0 != z: c = c + Vector((c.x, c.y, 0)).normalized() * (1.6 * arc) + Vector((0, 0, 0.5 * arc))
        lens = l0 + (lens - l0) * w; fst = max(f0, fst); zs.add(z0)
    k0 = SHOTS[max(0, i - 1)][8]; k1 = SHOTS[i][8]
    col = tuple(tuple(a + (b - a) * w for a, b in zip(p, q)) for p, q in zip(k0, k1)) if i > 0 else k1
    return c, g, lens, fst, zs, col
def blur_vec(t):
    """screen motion of the aim point between two frames, in 1080x1920 px (for motion blur in the comp)"""
    if t < 0.05 or t + 1 / FPS >= TOTAL: return (0.0, 0.0)
    c, g, lens, *_ = shot(t); c2, g2, l2, *_ = shot(t + 1 / FPS); q = (g2 - c2).to_track_quat("-Z", "Y").to_matrix().transposed()
    p = q @ (g - c2); f = l2 / 36 * 1920; z = max(0.3, -p.z); return (round(f * p.x / z, 1), round(-f * p.y / z, 1))
def punch(t, t0, d=0.45): u = (t - t0) / d; return 0.0 if u <= 0 else back(u)
def pose(t):
    ANCH.clear(); c, g, lens, fst, zs, col = shot(t); bpy.context.view_layer.update()
    for g_ in GRADS: g_.inputs[1].default_value = (*col[0], 1); g_.inputs[2].default_value = (*col[1], 1)
    bg.inputs[1].default_value = 0.62
    late = t > 21
    # ---- brain hero
    BR0.rotation_euler.z = math.radians(62) + 0.22 * t if not late else math.radians(40) + 0.3 * (t - 22)
    BR0.location.z = 1.12 + 0.02 * math.sin(t * 2.4); pl = 0.5 + 0.5 * math.sin(t * 5.0)
    emis(PINK, (0.05 + 0.05 * pl) if not late else (0.28 + 0.3 * pl))
    for o, ph, sp in SPK:
        v = max(0.0, math.sin(t * sp + ph)) ** 6; o.scale = (0.3 + v,) * 3; o.hide_render = v < 0.05
    T20.show(t, -1, 20, instant=not late); TWA.show(t, -1, 20, instant=not late)
    TAL.show(t, wt("never") - 0.3); TON.show(t, wt("switches") - 0.05, st=0.12)
    if late:
        for T_ in (T20, TWA):
            for o, _ in T_.ch: o.hide_render = True
    # ---- bulb
    fl = 1.0 if t > W2 + 0.55 else (0.15 if int(t * 17) % 3 else 0.9)
    emis(FIRE, 7.0 * (fl if t < 5 else 1)); BL.data.energy = 55 * fl if "Z1" in zs else 0; emis(AMBER, 0.6 * fl)
    BU.rotation_euler.z = 0.5 * t
    rb = punch(t, W2 + 0.55)
    for k, (o, a) in enumerate(RAYS):
        R_ = 0.55 + 0.27 * rb + 0.05 * math.sin(t * 9 + k * math.pi); a2 = a + 0.35 * (t - W2)
        o.location = (R_ * math.sin(a2), 0.3, 1.38 + R_ * math.cos(a2)); o.rotation_euler = (0, a2, 0); s_ = max(0.001, rb); o.scale = (s_, s_, s_)
    T60.show(t, wt("old") - 0.35); TOB.show(t, wt("light") - 0.3, st=0.03)
    # ---- cubes
    en = t >= wt("20%") - 0.15 and True
    for k, (o, home, far, dl) in enumerate(CUBES):
        u = eout((t - (W3 - 0.35) - dl) / 0.75); o.location = far.lerp(home, u); o.rotation_euler = ((1 - u) * 5, (1 - u) * 4, 0)
        n = LIT.index(k) if k in LIT else -1; t0 = 99
        if n in (0, 1): t0 = wt("2%") - 0.05 + 0.1 * n
        elif n >= 2: t0 = wt("20%") - 0.1 + 0.045 * n
        p = punch(t, t0, 0.35); o.location.y -= 0.17 * p; omat(o, (LITC) if p > 0.02 else CREAM); s_ = 1 + 0.12 * p; o.scale = (s_, s_, s_)
    T2.show(t, wt("2%") - 0.25, wt("20%") - 0.45); TWE.show(t, wt("your", 1) - 0.35, wt("20%") - 0.45, fall=0.8, st=0.015)
    T20P.show(t, wt("20%") - 0.25); TEN.show(t, wt("your", 2) - 0.35, fall=0.8, st=0.015)
    # ---- tunnel
    if "Z3" in zs:
        for o, i, j in TILES:
            h = (i * 7 + j * 13) % 11; wv = (t * 9 - i) % 9
            omat(o, RIM if wv < 1.0 and h < 4 else (GLS if h in (0, 5, 9) else (TYPER if h in (3, 8) else (SILV if h in (1, 6, 10) else CREAM))))
        for k, n in enumerate(NEU): n.rotation_euler = (0.4 * t + k, 0.3 * t, 0.5 * t)
    T86.show(t, wt("86") - 0.25, st=0.1); TBI.show(t, wt("billion") - 0.25, st=0.04)
    # ---- stopwatch
    HANDP.rotation_euler.y = (t - W6) * 2.2 + 26 * clamp((t - 13.8) / 2.6) ** 2
    SW.rotation_euler.z = 0.25 * math.sin((t - W6) * 1.3); SW.location.z = 1.12 + 0.03 * math.sin(t * 3)
    v = int(2725 * ease((t - 13.5) / 2.5)) if t > 13.5 else int(clamp(t - W6, 0, 1) * 3)
    s_txt = f"{min(v, 2700):,}" + ("+" if v >= 2700 else "")
    if CNT.data.body != s_txt: CNT.data.body = s_txt
    p = 1 + 0.12 * math.exp(-max(0, t - 16.0) * 6) * (t > 16.0); q = eout((t - W6 - 0.2) / 0.3); CNT.scale = (p * q + 0.001,) * 3; CNT.hide_render = q <= 0
    TYE.show(t, wt("years") - 0.75)
    # ---- PC vs brain
    for k, f in enumerate(FANS): f.rotation_euler.y = t * (9 + k)
    d = eout((t - W7 - 0.1) / 0.5); PC.location.z = 0.26 + 1.6 * (1 - d) if t < W7 + 0.6 else 0.26
    T500.show(t, wt("500") - 0.25); a = punch(t, wt("your", 3) - 0.35, 0.5); SM.scale = (max(0.001, a),) * 3
    BR5.rotation_euler.z = math.radians(60) + 0.6 * (t - 19); T20W.show(t, wt("20", 1) - 0.6, st=0.08)
    # ---- only the active scene is visible (clean studio)
    for k, kids in KIDS.items():
        if k not in zs:
            for o in kids: o.hide_render = True
        else:
            for o in kids:
                if o.type != "FONT" and not o.name.startswith("sp"): o.hide_render = False
    side = (g - c).cross(Vector((0, 0, 1))).normalized(); KEY.location = c - side * 1.6 + Vector((0, 0, 1.9)); kd = g - KEY.location
    KEY.rotation_euler = kd.to_track_quat("-Z", "Y").to_euler(); KEY.data.energy = 4.6 * max(4.0, kd.length) ** 2
    look(c, g); CAM.data.lens = lens; CAM.data.dof.aperture_fstop = fst; ANCH["_c"] = tuple(g)
