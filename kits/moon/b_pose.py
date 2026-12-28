C_A = ((0.30, 0.004, 0.008), (0.05, 0.002, 0.003)); C_B = ((0.05, 0.003, 0.005), (0.34, 0.004, 0.009)); C_C = ((0.50, 0.006, 0.011), (0.06, 0.002, 0.003)); C_D = ((0.10, 0.003, 0.005), (0.16, 0.003, 0.005)); C_N = ((0.03, 0.001, 0.002), (0.02, 0.001, 0.0015))
w_ = wt; S1 = w_("the", 1) + 1.45; S2 = w_("without") - 0.3; S3 = w_("nights") - 0.45; S4 = w_("and") - 0.4; S5 = w_("because") - 0.35; S6 = w_("no") - 0.3; S7 = w_("so") - 0.35
print("CUES", S1, S2, S3, S4, S5, S6, S7)
FRONT = ((0.6, -6.2, 1.9), (0.06, 0, 1.5))
SHOTS = [
 (0.0, FRONT[0], (-0.3, -5.6, 1.75), FRONT[1], (0, 0, 1.45), 40, 6, C_A),
 (S1, (-1.4, -5.6, 2.3), (-0.5, -5.2, 2.0), (0, 0, 1.4), (0, 0, 1.4), 40, 6, C_D),
 (S2, (1.0, -5.9, 1.7), (0.3, -5.6, 1.65), (0, 0, 1.5), (0, 0, 1.5), 40, 6, C_B),
 (S3, (-0.8, -5.9, 1.4), (0.0, -5.5, 1.5), (0, 0, 1.5), (0, 0, 1.5), 40, 8, C_A),
 (S4, (1.4, -5.7, 2.0), (0.5, -5.4, 1.8), (0, 0, 1.4), (0, 0, 1.4), 40, 6, C_D),
 (S5, (-1.0, -5.8, 1.9), (-0.2, -5.6, 1.8), (0.05, 0, 1.4), (0.05, 0, 1.4), 40, 6, C_B),
 (S6, (1.3, -5.6, 1.7), (0.4, -5.3, 1.7), (0, 0, 1.4), (0, 0, 1.4), 40, 6, C_C),
 (S7, (-1.0, -6.2, 2.0), FRONT[0], (0, 0, 1.5), FRONT[1], 40, 6, C_A),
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

MO = [(S3, 0.95), (S4, 0.95)]
def f_(x): return float(E_(x))
def night(t): return f_((t - w_("gone") + 0.55) / 0.8) * (1 - f_((t - S4) / 0.6))
def mp(t):
    v = 1 - f_((t - 0.85) / 0.6) + f_((t - S1 - 0.05) / 0.6) - f_((t - w_("without") + 0.05) / 0.6) + f_((t - w_("because") + 0.1) / 0.7) - f_((t - w_("moon,") if False else t - S6 - 0.35) / 0.6) + f_((t - S7 - 0.35) / 0.8); return min(1, max(0, v))
def phi(t): return -0.62 + 1.5 * (t if t < 11 else t - 22.2) * 0.42
def moonpos(t): a = phi(t); return np.array([1.10 * math.cos(a), 1.10 * math.sin(a), EZ + 0.42 + 0.12 * math.sin(a)])
def tide(t): return 1 - 0.67 * f_((t - w_("without") - 0.25) / 1.2) if t < S4 else (0.33 + 0.67 * mp(t))
def tilt(t):
    b = math.radians(23.5)
    if t < S4 or t > S7 + 1.2: return b, 0.0
    a = f_((t - w_("start")) / 1.2) * (1 - f_((t - S5 - 0.3) / 1.3)); c = f_((t - S6 - 0.5) / 1.2) * (1 - f_((t - S7) / 1.1)); return b + a * 0.34 * math.sin((t - w_("start")) * 3.0) + c * 0.62, a * 0.35 * math.sin((t - w_("start")) * 2.2)
def target(k, t):
    if k in (0, 2):
        m = moonpos(t); d = m - np.array([0, 0, EZ]); d /= np.linalg.norm(d); d2 = np.array([-0.8, -0.35, 0.3]); v = mp(t); d = d * v + d2 * (1 - v) if t > 4 else d; d /= np.linalg.norm(d)
        c = DIR @ d; h = 0.19 * tide(t) * (c * c - 0.30); ripple = 0.008 * np.sin(8 * DIR[:, 0] + 5 * DIR[:, 2] + t * 3); P = DIR * (ER + 0.085 + h + ripple)[:, None]; P[:, 2] += EZ
        C = SEA * (0.38 + 1.1 * np.clip(c * c, 0, 1) * tide(t))[:, None] + WHT * (0.9 * np.clip(c * c - 0.6, 0, 1) * tide(t))[:, None]; R = np.full(ND, 0.0062)
        P[:NM] = m + MD * MR * (1.04 + 3.0 * (1 - v)) ; C[:NM] = WHT * 1.3 * v; R[:NM] = 0.0055 * min(1, v * 4)
        return P, C, R
    g = f_((t - w_("gone") + 0.55) / 0.9); tw = 0.6 + 0.4 * np.sin(t * 3 + RND * 50); P = DISC + (STAR - DISC) * g; C = WHT * (DBR * (1 - g) + SBR * tw * g)[:, None]; return P, C, 0.0095 * (1 - g) + 0.011 * g * (SBR > 0)
def pose(t):
    c, g, lens, fst, col = shot(t); nn = night(t); col = tuple(tuple(a + (b - a) * nn * 0.8 for a, b in zip(p, q)) for p, q in zip(col, C_N))
    for g_ in GRADS: g_.inputs[1].default_value = (*col[0], 1); g_.inputs[2].default_value = (*col[1], 1)
    bg.inputs[1].default_value = 0.5 - 0.3 * nn
    k = sum(t >= m[0] for m in MO); P, C, R = target(k, t); R = np.broadcast_to(np.asarray(R, float), (ND,))
    if k > 0:
        t0, du = MO[k - 1]; u = (t - t0) / du
        if u < 1.35:
            P0, C0, R0 = target(k - 1, t); w = E_((u * 1.35 - 0.35 * RND)); b = np.sin(np.pi * w)[:, None]
            Q = P0 + (P - P0) * w[:, None] + b * RN3 * 0.22; ang = b[:, 0] * 0.55; ca, sa = np.cos(ang), np.sin(ang); Q = np.stack([Q[:, 0] * ca - Q[:, 1] * sa, Q[:, 0] * sa + Q[:, 1] * ca, np.maximum(Q[:, 2], 0.36)], 1)
            P = Q; C = C0 + (C - C0) * w[:, None]; R = R0 + (R - R0) * w
    set_dots(P, C, R)
    p = 1 - f_((t - S3) / 0.3) if t < 10 else eout((t - S4 - 0.4) / 0.45); AX.scale = (max(0.001, p),) * 3; hide(AX, p < 0.02); ti, ro = tilt(t); AX.rotation_euler = (ro, ti, 0); SPIN.rotation_euler.z = 0.5 * (t if t < 11 else t - 22.2) + 0.6
    v = mp(t) if (t < S3 or t > S4 + 0.5) else 0.0; v = v * v * v; MOONR.scale = (max(0.001, v),) * 3; hide(MOONR, v < 0.02); MOONR.location = moonpos(t); MOONR.rotation_euler.z = phi(t)
    if t < 12: TNM.show(t, -1, S1 - 0.35, instant=True); TTN.show(t, -1, S1 - 0.35, instant=True)
    else: TNM.show(t, S7 + 0.6, fall=1.0, st=0.05); TTN.show(t, S7 + 1.1, fall=0.8, st=0.04)
    TTD.show(t, w_("tides") - 0.4, S3, fall=0.9, st=0.05); T33.show(t, w_("shrink") + 0.1, S3, fall=1.1, st=0.06); TDK.show(t, w_("darker") - 0.3, S4, fall=0.9, st=0.04); TWB.show(t, w_("start") - 0.1, S5 + 0.2, fall=0.9, st=0.04); TSE.show(t, w_("steady", 1) - 0.1, S7, fall=0.9, st=0.04)
    side = (g - c).cross(Vector((0, 0, 1))).normalized(); KEY.location = c - side * 1.8 + Vector((0, 0, 1.9)); kd = g - KEY.location
    KEY.rotation_euler = kd.to_track_quat("-Z", "Y").to_euler(); KEY.data.energy = 3.2 * max(4.0, kd.length) ** 2 * (1 - 0.6 * nn)
    look(c, g); CAM.data.lens = lens; CAM.data.dof.aperture_fstop = fst
