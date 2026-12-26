C_A = ((0.30, 0.004, 0.008), (0.05, 0.002, 0.003)); C_B = ((0.05, 0.003, 0.005), (0.34, 0.004, 0.009)); C_C = ((0.50, 0.006, 0.011), (0.06, 0.002, 0.003)); C_D = ((0.12, 0.003, 0.006), (0.20, 0.003, 0.006))
w_ = wt
S2 = w_("invisible") - 0.15; S3 = w_("a") - 0.2; S4 = w_("builds") - 0.2; S5 = w_("then") - 0.1; S6 = w_("match") - 0.3; S7 = w_("a", 2) if False else w_("photo") - 0.45; S8 = w_("random") - 0.45; S9 = w_("so", 1) - 0.25
print("CUES", S2, S3, S4, S5, S6, S7, S8, S9)
FRONT = ((0.35, -6.3, 1.75), (-0.17, 0, 1.5))
SHOTS = [
 (0.0, FRONT[0], (0.1, -6.0, 1.7), FRONT[1], (-0.14, 0, 1.5), 40, 5.6, C_A),
 (S2, (-3.9, -4.4, 1.9), (-4.6, -3.6, 1.75), (-0.42, -0.75, 1.35), (-0.4, -0.7, 1.35), 40, 5.6, C_B),
 (S3, (-1.0, -2.75, 1.75), (0.15, -2.7, 1.7), (-0.1, -0.3, 1.84), (0.0, -0.3, 1.8), 44, 4.0, C_B),
 (S4, (2.6, -5.2, 1.9), (0.6, -5.7, 1.75), (0, 0, 1.55), (0, 0, 1.55), 40, 5.6, C_A),
 (S5, (-1.5, -5.5, 1.6), (0.7, -5.6, 1.6), (0, 0, 1.5), (0, 0, 1.5), 40, 5.6, C_D),
 (S6, (0.9, -5.6, 1.75), (0.2, -5.3, 1.65), (0, 0, 1.3), (0, 0, 1.35), 40, 5.6, C_C),
 (S7, (-0.6, -5.9, 1.7), (0.4, -5.6, 1.6), (0, 0, 1.35), (0, 0, 1.35), 40, 5.6, C_B),
 (S8, (1.0, -6.1, 1.7), (0.0, -5.7, 1.65), (0, 0, 1.5), (0, 0, 1.5), 40, 5.6, C_C),
 (S9, (-1.6, -5.7, 1.9), FRONT[0], (0, 0, 1.52), FRONT[1], 40, 5.6, C_A),
]
TR = 0.7
def _pose_at(i, t):
    s = SHOTS[i]; t1 = SHOTS[i + 1][0] if i + 1 < len(SHOTS) else TOTAL; u = clamp((t - s[0]) / max(0.01, t1 - s[0])); u = 1 - (1 - u) ** 1.6
    return Vector(s[1]).lerp(Vector(s[2]), u), Vector(s[3]).lerp(Vector(s[4]), u), s[5], s[6]
def shot(t):
    i = max(k for k in range(len(SHOTS)) if SHOTS[k][0] <= t); c, g, lens, fst = _pose_at(i, t); w = 1.0
    if i > 0 and t < SHOTS[i][0] + TR:
        w = ease((t - SHOTS[i][0]) / TR); c0, g0, l0, f0 = _pose_at(i - 1, SHOTS[i][0] - 1e-3)
        r0, r1 = math.hypot(c0.x, c0.y), math.hypot(c.x, c.y); a0, a1 = math.atan2(c0.y, c0.x), math.atan2(c.y, c.x); r = r0 + (r1 - r0) * w; a = a0 + (a1 - a0) * w
        c = Vector((r * math.cos(a), r * math.sin(a), c0.z + (c.z - c0.z) * w + 0.12 * math.sin(math.pi * w))); g = g0.lerp(g, w); lens = l0 + (lens - l0) * w; fst = f0 + (fst - f0) * w
    k0 = SHOTS[max(0, i - 1)][7]; k1 = SHOTS[i][7]; col = tuple(tuple(a + (b - a) * w for a, b in zip(p, q)) for p, q in zip(k0, k1))
    return c, g, lens, fst, col
def blur_vec(t):
    if t < 0.05 or t + 1 / FPS >= TOTAL: return (0.0, 0.0)
    c, g, lens, *_ = shot(t); c2, g2, l2, *_ = shot(t + 1 / FPS); q = (g2 - c2).to_track_quat("-Z", "Y").to_matrix().transposed()
    p = q @ (g - c2); f = l2 / 36 * 1920; z = max(0.3, -p.z); return (round(f * p.x / z, 1), round(-f * p.y / z, 1))
def punch(t, t0, d=0.45): u = (t - t0) / d; return 0.0 if u <= 0 else back(u)
def E_(x): x = np.clip(x, 0, 1); return x * x * x * (x * (6 * x - 15) + 10)
def rotz(P, a, c=(0, 0)): ca, sa = math.cos(a), math.sin(a); x, y = P[:, 0] - c[0], P[:, 1] - c[1]; return np.stack([c[0] + ca * x - sa * y, c[1] + sa * x + ca * y, P[:, 2]], 1)
WHT = np.array([1.0, 0.95, 0.95]); RD = np.array([1.35, 0.04, 0.07]); PJN = np.array(tuple(PJ))
MO = [(S5, 1.0), (S6 - 0.1, 0.75), (S7, 0.8), (S8, 0.8), (S9, 0.95)]   # morph starts, durations
def lock_lift(t): return 0.2 * back(clamp((t - w_("opens") + 0.05) / 0.45)) if t > w_("opens") - 0.05 else 0.0
def fl_ang(t): return math.radians(-14) + math.radians(88) * float(E_((t - w_("because") + 0.1) / 0.75)) - math.radians(62) * float(E_((t - w_("flat") - 0.12) / 0.6))
def target(k, t):
    """positions, colours, radius of state k at time t"""
    n = np.ones((ND, 1))
    if k in (0, 5):
        P = FACE.copy(); br = np.full(ND, 1.7); red = np.zeros(ND)
        tw = 0.75 + 0.25 * np.sin(t * 4 + RND * 40); br = br * tw
        if k == 0 and t < S4 + 0.3:
            fly = (RND < 0.30) & (t > S2 - 0.2); u = (t * 0.75 + RND * 37.7) % 1.0; g0 = float(E_((t - S2 + 0.2) / 0.5)) * (1 - float(E_((t - S3) / 0.35)))
            P[fly] = PJN + (FACE[fly] - PJN) * (1 - (1 - u[fly, None]) * g0)
            see = 1 - 0.75 * float(E_((t - w_("never") + 0.1) / 0.4)) * (1 - float(E_((t - S3 - 0.15) / 0.45))); br = br * see
            red = red + float(E_((t - w_("infrared") + 0.15) / 0.4)) * (1 - 0.65 * float(E_((t - S3) / 0.5)))
            if t > S3: z0 = 2.55 - 1.9 * ((t - S3 - 0.25) / 2.3); br = br * (0.55 + 3.0 * np.exp(-((FACE[:, 2] - z0) / 0.07) ** 2) + 0.7 * (FACE[:, 2] > z0))
        if k == 0 and t > S4 - 0.1:
            q = float(E_((t - S4) / 0.5)); dep = np.clip((FACE[:, 1] + 0.75) / 1.0, 0, 1); red = red * (1 - q) + q * np.clip(dep * 1.5 - 0.1, 0, 1); br = br * (1 - q) + q * 1.7
            P = rotz(P, q * 0.55 * math.sin((t - S4) * 1.7))
        col = (WHT[None] * (1 - red[:, None]) + RD[None] * red[:, None]) * br[:, None]; return P, col, 0.0062
    if k == 1:
        s = 1 - float(E_((t - w_("against")) / 1.1)); P = DIG.copy(); P[HALF, 0] -= 0.0; P[~HALF, 1] += 0.75 * s; P[~HALF, 0] += 0.42 * s; P[~HALF, 2] += 0.3 * s
        P[HALF, 0] -= 0.12 * s; col = np.where(HALF[:, None], WHT * 1.7, RD * 1.6); g = 1 - s; col = col * (1 - g) + g * WHT * (1.7 + 1.2 * math.exp(-max(0, t - w_("against") - 1.0) * 5)); return P, col, 0.0075
    if k == 2:
        P = LOCKP.copy(); P[ISSH, 2] += lock_lift(t); return P, np.repeat(WHT[None] * 1.5, ND, 0), 0.0052
    if k == 3:
        P = rotz(FLAT, fl_ang(t)); P[:, 2] += 1.55; return P, np.repeat(WHT[None] * 1.4, ND, 0), 0.0066
    if k == 4:
        P = rotz(SPH, 0.35 * (t - S8)); P[:, 2] += 1.45; return P, np.repeat(WHT[None] * 1.25, ND, 0), 0.0075
def pose(t):
    c, g, lens, fst, col = shot(t)
    for g_ in GRADS: g_.inputs[1].default_value = (*col[0], 1); g_.inputs[2].default_value = (*col[1], 1)
    bg.inputs[1].default_value = 0.5
    k = sum(t >= m[0] for m in MO); P, C, R = target(k if k < 5 else 5, t)
    if k > 0:
        t0, du = MO[k - 1]; u = (t - t0) / du
        if u < 1.35:
            P0, C0, R0 = target(k - 1, t); w = E_((u * 1.35 - 0.35 * RND)); b = np.sin(np.pi * w)[:, None]
            Q = P0 + (P - P0) * w[:, None] + b * RN3 * 0.22; Q = rotz(Q, 0) ; ang = b[:, 0] * 0.55; ca, sa = np.cos(ang), np.sin(ang); Q = np.stack([Q[:, 0] * ca - Q[:, 1] * sa, Q[:, 0] * sa + Q[:, 1] * ca, np.maximum(Q[:, 2], 0.36)], 1)
            P = Q; C = C0 + (C - C0) * w[:, None]; R = R0 + (R - R0) * w
    set_dots(P, C, R)
    # solid head: there while the phone scans, dissolves for the 3D map, returns at the end
    a = 1 - float(E_((t - S4 - 0.05) / 0.5)) if t < S8 else float(E_((t - S9 - 0.65) / 0.55)); HEAD.hide_render = a < 0.01; HEADM.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = a
    # phone slides away with the map, back at the end
    s = float(E_((t - S4) / 0.6)) if t < S8 else 1 - float(E_((t - S9 - 0.1) / 0.8)); PH.location = PHONE0 + Vector((-3.2, -0.6, 0)) * s; hide(PH, s > 0.99)
    emis(REDG, 9 + 5 * math.sin(t * 12))
    # padlock grows inside its shell of dots
    p = eout((t - S6 - 0.42) / 0.4) * (1 - float(E_((t - S7 + 0.02) / 0.22))); LK.scale = (max(0.001, p * 0.985),) * 3; hide(LK, p < 0.02); SH.location.z = lock_lift(t)
    p = eout((t - S7 - 0.4) / 0.4) * (1 - float(E_((t - S8 + 0.02) / 0.22))); FL.scale = (max(0.001, p),) * 3; hide(FL, p < 0.02); FL.rotation_euler.z = fl_ang(t)
    p = eout((t - S8 - 0.4) / 0.4) * (1 - float(E_((t - S9 + 0.02) / 0.22))); BALL.scale = (max(0.001, p),) * 3; hide(BALL, p < 0.02); BALL.rotation_euler.z = 0.35 * (t - S8) - 0.55
    q = punch(t, w_("one") - 0.1, 0.4); ONE.scale = (max(0.001, q * (1 + 0.12 * math.sin(t * 7))),) * 3
    if t < 12: T30.show(t, -1, S2 + 0.05, instant=True); TDO.show(t, -1, S2 + 0.05, instant=True)
    else: T30.show(t, S9 + 0.75, st=0.06); TDO.show(t, S9 + 1.15, fall=0.8, st=0.05)
    TIN.show(t, w_("infrared") - 0.3, S3, fall=1.0, st=0.03); T3D.show(t, w_("3d") - 0.3, S5 + 0.05, st=0.05); TMT.show(t, w_("match") - 0.2, S7, fall=1.0)
    TFL.show(t, w_("flat") - 0.3, S8, fall=1.0, st=0.06); T1I.show(t, w_("less") - 0.1, S9, st=0.06); T1M.show(t, w_("million") - 0.45, S9, fall=1.0, st=0.03)
    side = (g - c).cross(Vector((0, 0, 1))).normalized(); KEY.location = c - side * 1.8 + Vector((0, 0, 1.9)); kd = g - KEY.location
    KEY.rotation_euler = kd.to_track_quat("-Z", "Y").to_euler(); KEY.data.energy = 3.2 * max(4.0, kd.length) ** 2
    look(c, g); CAM.data.lens = lens; CAM.data.dof.aperture_fstop = fst
