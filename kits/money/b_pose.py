C_A = ((0.30, 0.004, 0.008), (0.05, 0.002, 0.003)); C_B = ((0.05, 0.003, 0.005), (0.34, 0.004, 0.009)); C_C = ((0.50, 0.006, 0.011), (0.06, 0.002, 0.003)); C_D = ((0.12, 0.003, 0.006), (0.20, 0.003, 0.006))
w_ = wt; S1 = w_("when") - 0.4; S2 = w_("it", 1) - 0.4; S3 = w_("you", 1) - 0.4; S4 = w_("becomes") - 0.1; S5 = w_("and", 1) - 0.4; S6 = w_("in") - 0.45; S7 = w_("so") - 0.45
print("CUES", S1, S2, S3, S4, S5, S6, S7)
FRONT = ((0.9, -6.0, 1.75), (0, 0, 1.5))
SHOTS = [
 (0.0, FRONT[0], (0.0, -5.6, 1.7), FRONT[1], (0, 0, 1.48), 40, 6, C_A),
 (S1, (-1.6, -5.8, 1.7), (-0.8, -5.5, 1.5), (0, 0, 1.3), (0, 0, 1.3), 40, 6, C_C),
 (S2, (1.1, -5.9, 1.8), (0.2, -5.5, 1.7), (0, 0, 1.4), (0, 0, 1.4), 40, 6, C_D),
 (S3, (-2.0, -5.5, 2.1), (-1.5, -5.4, 1.9), (0, 0, 1.15), (0, 0, 1.15), 40, 6, C_C),
 (S4, (0.8, -5.8, 1.9), (0.1, -5.4, 1.7), (0, 0, 1.2), (0, 0, 1.2), 40, 6, C_A),
 (S5, (-0.9, -5.9, 1.8), (0.0, -5.6, 1.7), (0, 0, 1.4), (0, 0, 1.4), 40, 6, C_B),
 (S6, (1.0, -5.9, 1.6), (0.0, -5.6, 1.65), (0, 0, 1.52), (0, 0, 1.52), 40, 8, C_D),
 (S7, (-0.9, -6.1, 1.9), FRONT[0], (0, 0, 1.5), FRONT[1], 40, 6, C_A),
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

MO = [(S1, 0.85), (S2, 0.85), (S3, 0.85), (S4, 0.9), (S5, 0.85), (S6, 0.9), (S7, 0.95)]
def f_(x): return float(E_(x))
def cang(t): return 0.42 * math.sin((t if t < 11 else t - 22.8) * 1.5)
def typed(t): return f_((t - w_("types") - 0.1) / 1.6) if t < S3 + 1 else 1.0
def target(k, t):
    if k in (0, 7):
        P = rotz(COP, cang(t)); P[:, 2] += 1.42; return P, WHT * (0.9 + 0.5 * np.sin(t * 4 + RND * 40))[:, None], 0.0046
    if k == 1: return BKP, np.repeat(WHT[None] * 1.4, ND, 0), 0.0050
    if k in (2, 5):
        P = NUM + np.array([0, -0.075, 1.45]); C = RD * (0.9 + 0.4 * RND[:, None])
        if k == 2:
            q = typed(t) * 1.05; h = np.clip((q - (NUM[:, 0] / 1.72 + 0.5)) / 0.05, 0, 1); P = P.copy(); P[:, 1] -= 0.5 * (1 - h); return P, C * h[:, None], 0.0085 * h
        g = np.clip((f_((t - w_("disappears") + 0.45) / 1.0) * 1.5 - 0.5 * RND), 0, 1); g = g * g; P = P.copy(); P[:, 2] += 0.9 * g; P[:, 0] += 0.5 * g * np.sin(RND * 40); P[:, 1] -= 0.3 * g; return P, C * (1 - g)[:, None], 0.0085 * (1 - g)
    if k == 3: return HOP, np.repeat(WHT[None] * 1.3, ND, 0), 0.0050
    if k == 4:
        P = JAP.copy(); P[:, 2] += 0.012 * np.sin(5 * P[:, 0] + t * 3); return P, RD * (0.7 + 0.5 * RND[:, None]) * (1 - JTOP[:, None]) + WHT * 1.5 * JTOP[:, None], 0.0095
    if k == 6:
        h = f_((t - w_("cash") + 0.2) / 0.5); P = GRID.copy(); P[G3, 1] -= 0.16 * h; C = np.where(G3[:, None], RD * 1.9, WHT * (2.0 - 0.7 * h)); R = np.where(G3, 0.0080 + 0.0014 * h, 0.0080); return P, C, R
def grow(t, a, b): return eout((t - a - 0.42) / 0.4) * (1 - f_((t - b + 0.02) / 0.22))
def sc_(o, p): o.scale = (max(0.001, p),) * 3; hide(o, p < 0.02)
def pose(t):
    c, g, lens, fst, col = shot(t)
    for g_ in GRADS: g_.inputs[1].default_value = (*col[0], 1); g_.inputs[2].default_value = (*col[1], 1)
    bg.inputs[1].default_value = 0.5
    k = sum(t >= m[0] for m in MO); P, C, R = target(k, t); R = np.broadcast_to(np.asarray(R, float), (ND,))
    if k > 0:
        t0, du = MO[k - 1]; u = (t - t0) / du
        if u < 1.35:
            P0, C0, R0 = target(k - 1, t); w = E_((u * 1.35 - 0.35 * RND)); b = np.sin(np.pi * w)[:, None]
            Q = P0 + (P - P0) * w[:, None] + b * RN3 * 0.22; ang = b[:, 0] * 0.55; ca, sa = np.cos(ang), np.sin(ang); Q = np.stack([Q[:, 0] * ca - Q[:, 1] * sa, Q[:, 0] * sa + Q[:, 1] * ca, np.maximum(Q[:, 2], 0.345)], 1)
            P = Q; C = C0 + (C - C0) * w[:, None]; R = R0 + (R - R0) * w
    set_dots(P, C, R)
    p = 1 - f_((t - S1 + 0.02) / 0.25) if t < S4 else eout((t - S7 - 0.5) / 0.4); sc_(CO, p); CO.rotation_euler.z = cang(t)
    sc_(BK, grow(t, S1, S2)); sc_(HO, grow(t, S3, S4)); sc_(JR, grow(t, S4, S5))
    p = max(eout((t - S2 - 0.1) / 0.45) * (1 - f_((t - S3) / 0.25)), eout((t - S5 - 0.15) / 0.45) * (1 - f_((t - S6) / 0.25))); sc_(SC, p)
    q = typed(t); CUR.location.x = -0.88 + 1.80 * q * 1.0; CUR.hide_render = p < 0.02 or t > S3 or t < w_("it", 1) or math.sin(t * 9) < -0.4 and (q < 0.02 or q > 0.98)
    if t < 11: T97.show(t, -1, S1 + 0.05, instant=True); TNC.show(t, -1, S1 + 0.05, instant=True)
    else: T97.show(t, S7 + 0.75, fall=0.45, st=0.06); TNC.show(t, S7 + 1.05, fall=0.8, st=0.04)
    TLO.show(t, w_("loan") - 0.2, S2, fall=0.9, st=0.05); TNW.show(t, w_("new") - 0.15, S3, fall=0.8, st=0.03); TSV.show(t, w_("savings") - 0.35, S5, fall=0.9, st=0.03); TGN.show(t, w_("disappears") - 0.1, S6, fall=0.9, st=0.05)
    T3.show(t, w_("tiny") - 0.2, S7, fall=1.1, st=0.07); TCA.show(t, w_("cash") - 0.1, S7, fall=0.9, st=0.05)
    side = (g - c).cross(Vector((0, 0, 1))).normalized(); KEY.location = c - side * 1.8 + Vector((0, 0, 1.9)); kd = g - KEY.location
    KEY.rotation_euler = kd.to_track_quat("-Z", "Y").to_euler(); KEY.data.energy = 3.2 * max(4.0, kd.length) ** 2
    look(c, g); CAM.data.lens = lens; CAM.data.dof.aperture_fstop = fst
