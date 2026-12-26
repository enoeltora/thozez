C_A = ((0.30, 0.004, 0.008), (0.05, 0.002, 0.003)); C_B = ((0.05, 0.003, 0.005), (0.34, 0.004, 0.009)); C_C = ((0.50, 0.006, 0.011), (0.06, 0.002, 0.003)); C_D = ((0.12, 0.003, 0.006), (0.20, 0.003, 0.006))
w_ = wt; S2 = w_("it's") - 0.35; S3 = w_("then") - 0.35; S4 = w_("in") - 0.3; S5 = w_("by") - 0.35; S6 = w_("guinness") - 0.4; S7 = w_("so") - 0.4
print("CUES", S2, S3, S4, S5, S6, S7)
FRONT = ((0.35, -6.0, 1.75), (0, 0, 1.55))
SHOTS = [
 (0.0, FRONT[0], (-0.1, -5.5, 1.7), FRONT[1], (0, 0, 1.53), 40, 5.6, C_A),
 (S2, (-1.5, -6.0, 1.7), (0.5, -5.8, 1.6), (0, 0, 1.52), (0, 0, 1.52), 40, 5.6, C_C),
 (S3, (1.3, -5.7, 1.9), (0.0, -5.4, 1.7), (0, 0, 1.35), (0, 0, 1.35), 40, 5.6, C_B),
 (S4, (-1.1, -5.9, 1.6), (0.3, -5.7, 1.65), (0, 0, 1.42), (0, 0, 1.42), 40, 8, C_D),
 (S5, (1.2, -5.9, 1.4), (-0.2, -5.5, 1.5), (0, 0, 1.55), (0, 0, 1.55), 40, 5.6, C_B),
 (S6, (-1.3, -5.9, 1.8), (0.2, -5.6, 1.7), (0, 0, 1.3), (0, 0, 1.3), 40, 5.6, C_C),
 (S7, (1.5, -6.0, 1.9), FRONT[0], (0, 0, 1.55), FRONT[1], 40, 5.6, C_A),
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
MO = [(S2, 0.9), (S3, 0.9), (S4, 0.95), (S5, 0.9), (S6, 0.9), (S7, 0.95)]
def f_(x): return float(E_(x))
def bump_(t, t0, d): u = (t - t0) / d; return math.sin(math.pi * u) ** 2 if 0 < u < 1 else 0.0
def gaze(t):
    if t < 12: return 0.10 * math.sin(t * 1.3) * f_(t / 1.0), 0.05 * math.sin(t * 0.9) * f_(t / 1.0)
    return 0.10 * math.sin((t - 28) * 1.3) * f_((28 - t) / 1.0), 0.05 * math.sin((t - 28) * 0.9) * f_((28 - t) / 1.0)
def lids(t):
    e = 17 + 5 * math.sin(t * 2 * math.pi / 28 * 6); b = bump_(t, 1.25, 0.55) + bump_(t, 2.75, 0.75) + bump_(t, w_("awake", 2) - 0.1, 0.5); e2 = 26
    return e - (e + e2 - 1.5) * min(1, b), e2
def sway(t): return 0.17 * math.sin((t - S2) * 2.6) * f_((t - S2 - 0.3) / 0.8)
def off(t): return f_((t - w_("fall") + 0.1) / 0.5) * (1 - f_((t - w_("without") - 0.1) / 0.6))
def mlit(t): return np.array([f_((t - S4 - 0.7 - i * 0.36) / 0.3) for i in range(11)])
def target(k, t):
    if k in (0, 6):
        gx, gz_ = gaze(t); P = EYEP.copy(); cz, sz = math.cos(gz_), math.sin(gz_); P = np.stack([P[:, 0], P[:, 1] * cz - P[:, 2] * sz, P[:, 1] * sz + P[:, 2] * cz], 1); P = rotz(P, gx); P[:, 2] += EZ
        return P, EYEC * (0.85 + 0.15 * np.sin(t * 4 + RND * 40))[:, None], 0.0052
    if k == 1:
        a = sway(t); sl = math.tan(-a - 0.10 * math.cos((t - S2) * 2.6) * f_((t - S2 - 0.3) / 0.8)); r, th, z = LIQ.T; x0 = r * 0.5 * np.cos(th); L = LV + sl * x0 * 1.0; z2 = 0.79 + (z - 0.79) * (L - 0.79) / (LV - 0.79); rr = r * bowl(z2)
        P = np.stack([rr * np.cos(th + 0.5 * (t - S2)), rr * np.sin(th + 0.5 * (t - S2)), z2], 1); c, s = math.cos(a), math.sin(a); P = np.stack([P[:, 0] * c + P[:, 2] * s, P[:, 1], -P[:, 0] * s + P[:, 2] * c], 1); P[:, 2] += 0.42
        top = np.clip((z - LV + 0.05) / 0.05, 0, 1)[:, None]; return P, RD * (0.7 + 0.5 * RND[:, None]) * (1 - top) + WHT * 1.5 * top, 0.0085
    if k == 2:
        o = off(t); h = np.clip((PATCH * 1.4 + 0.5), 0, 1); on = 1 - np.clip((o * 1.7 - h) / 0.5, 0, 1); fl = 0.5 + 0.9 * np.maximum(0, np.sin(t * 6 + PATCH * 26 + RND * 2)) ** 3
        return BRP, WHT * (0.04 + 1.5 * on * fl)[:, None], 0.0058
    if k == 3:
        l = mlit(t)[MI]; P = MOON.copy(); P[:, 2] += 0.02 * np.sin(t * 1.6 + MI); return P, WHT * (0.05 + (0.12 + 1.6 * LIT) * l)[:, None], 0.0078
    if k == 4:
        P = GHO.copy(); P[:, 0] += 0.045 * np.sin(P[:, 2] * 5 - t * 4) * np.clip(2.0 - P[:, 2], 0.1, 1); P[:, 2] += 0.05 * math.sin(t * 2.2); fk = 0.35 + 0.65 * (0.5 + 0.5 * math.sin((t - S5) * 7) * math.sin((t - S5) * 3.1)); fk = 1 - (1 - fk) * f_((t - S5 - 1.4) / 0.6)
        return P, WHT * (1.3 * fk * (0.8 + 0.4 * RND))[:, None], 0.0078
    if k == 5:
        P = rotz(TROP, 0.35 * math.sin((t - S6) * 1.1)); br = 1.25 * (1 - 0.0); return P, np.repeat(WHT[None] * br, ND, 0), 0.0052
def grow(t, a, b): return eout((t - a - 0.42) / 0.4) * (1 - f_((t - b + 0.02) / 0.22))
def sc_(o, p): o.scale = (max(0.001, p),) * 3; hide(o, p < 0.02)
def pose(t):
    c, g, lens, fst, col = shot(t)
    for g_ in GRADS: g_.inputs[1].default_value = (*col[0], 1); g_.inputs[2].default_value = (*col[1], 1)
    bg.inputs[1].default_value = 0.5
    k = sum(t >= m[0] for m in MO); P, C, R = target(k, t)
    if k > 0:
        t0, du = MO[k - 1]; u = (t - t0) / du
        if u < 1.35:
            P0, C0, R0 = target(k - 1, t); w = E_((u * 1.35 - 0.35 * RND)); b = np.sin(np.pi * w)[:, None]
            Q = P0 + (P - P0) * w[:, None] + b * RN3 * 0.22; ang = b[:, 0] * 0.55; ca, sa = np.cos(ang), np.sin(ang); Q = np.stack([Q[:, 0] * ca - Q[:, 1] * sa, Q[:, 0] * sa + Q[:, 1] * ca, np.maximum(Q[:, 2], 0.36)], 1)
            P = Q; C = C0 + (C - C0) * w[:, None]; R = R0 + (R - R0) * w
    set_dots(P, C, R)
    p = 1 - f_((t - S2 + 0.02) / 0.25) if t < S5 else eout((t - S7 - 0.5) / 0.4); sc_(EY, p); gx, gz_ = gaze(t); GZ.rotation_euler = (gz_, 0, gx); e1, e2 = lids(t); LUP.rotation_euler.x = -math.radians(e1); LLO.rotation_euler.x = math.radians(e2)
    sc_(GL, grow(t, S2, S3)); GL.rotation_euler.y = sway(t)
    p = grow(t, S3, S4); BR.scale = (max(0.001, 0.86 * p),) * 3; hide(BR, p < 0.02); o = off(t); PINK.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.92 - 0.72 * o, 0.47 - 0.42 * o, 0.47 - 0.42 * o, 1)
    p = grow(t, S4, S5)
    for i, q in enumerate(MCORE): q.scale = (max(0.001, p),) * 3; q.hide_render = p < 0.02; q.location.z = 1.52 + 0.88 * math.sin(math.pi / 2 - i / 11 * 2 * math.pi) + 0.02 * math.sin(t * 1.6 + i)
    sc_(TR_, grow(t, S6, S7)); TR_.rotation_euler.z = 0.35 * math.sin((t - S6) * 1.1)
    if t < 12: T24.show(t, -1, S2 + 0.05, instant=True); THO.show(t, -1, S2 + 0.05, instant=True)
    else: T24.show(t, S7 + 0.75, fall=1.0, st=0.06); THO.show(t, S7 + 1.05, fall=0.8, st=0.05)
    T10.show(t, w_("0.10%") - 0.3, S3, fall=1.2, st=0.05); TAL.show(t, w_("alcohol") - 0.3, S3, fall=0.9, st=0.04); TMS.show(t, w_("microsleeps") - 0.2, S4, fall=0.8, st=0.03)
    T64.show(t, w_("264") - 0.2, S5, fall=1.4, st=0.08); TH2.show(t, w_("hours") + 0.0, S5, fall=0.8, st=0.05); TD4.show(t, w_("day") - 0.1, S6, fall=1.2, st=0.06); TST.show(t, w_("longer") - 0.2, S7, fall=0.8, st=0.04)
    side = (g - c).cross(Vector((0, 0, 1))).normalized(); KEY.location = c - side * 1.8 + Vector((0, 0, 1.9)); kd = g - KEY.location
    KEY.rotation_euler = kd.to_track_quat("-Z", "Y").to_euler(); KEY.data.energy = 3.2 * max(4.0, kd.length) ** 2
    look(c, g); CAM.data.lens = lens; CAM.data.dof.aperture_fstop = fst
