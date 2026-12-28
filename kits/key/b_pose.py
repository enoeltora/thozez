C_A = ((0.30, 0.004, 0.008), (0.05, 0.002, 0.003)); C_B = ((0.05, 0.003, 0.005), (0.34, 0.004, 0.009)); C_C = ((0.50, 0.006, 0.011), (0.06, 0.002, 0.003)); C_D = ((0.12, 0.003, 0.006), (0.20, 0.003, 0.006))
w_ = wt; S1 = w_("inside") - 0.45; S2 = w_("the", 1) - 0.4; S3 = w_("but") - 0.35; S4 = w_("one") - 0.3; S5 = w_("now") - 0.25; S6 = w_("that") - 0.3
print("CUES", S1, S2, S3, S4, S5, S6)
FRONT = ((-1.35, -6.35, 2.2), (-0.16, 0, 1.7))
SHOTS = [
 (0.0, FRONT[0], (-2.2, -6.3, 2.1), FRONT[1], (-0.25, 0, 1.62), 40, 8, C_A),
 (S1, (0.9, -4.6, 2.2), (0.2, -4.0, 2.0), (0.1, 0, 1.86), (0.12, 0, 1.84), 42, 9, C_D),
 (S2, (-1.2, -6.2, 2.0), (-0.3, -5.6, 1.9), (-0.15, 0, 1.62), (-0.05, 0, 1.62), 40, 9, C_B),
 (S3, (-1.5, -5.6, 2.1), (-0.3, -5.0, 1.95), (-0.1, 0, 1.7), (0.05, 0, 1.72), 40, 9, C_D),
 (S4, (0.5, -3.5, 1.95), (0.1, -3.3, 1.85), (0.12, 0, 1.98), (0.12, 0, 1.94), 40, 10, C_A),
 (S5, (-2.4, -5.8, 2.2), (-1.8, -5.9, 2.0), (-0.1, 0, 1.62), (-0.1, 0, 1.62), 40, 8, C_C),
 (S6, (-0.4, -6.6, 2.2), FRONT[0], (-0.05, 0, 1.68), FRONT[1], 40, 8, C_A),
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
        c = Vector((r * math.cos(a), r * math.sin(a), c0.z + (c.z - c0.z) * w + 0.10 * math.sin(math.pi * w))); g = g0.lerp(g, w); lens = l0 + (lens - l0) * w; fst = f0 + (fst - f0) * w
    k0 = SHOTS[max(0, i - 1)][7]; k1 = SHOTS[i][7]; col = tuple(tuple(a + (b - a) * w for a, b in zip(p, q)) for p, q in zip(k0, k1))
    return c, g, lens, fst, col
def blur_vec(t):
    if t < 0.05 or t + 1 / FPS >= TOTAL: return (0.0, 0.0)
    c, g, lens, *_ = shot(t); c2, g2, l2, *_ = shot(t + 1 / FPS); q = (g2 - c2).to_track_quat("-Z", "Y").to_matrix().transposed()
    p = q @ (g - c2); f = l2 / 36 * 1920; z = max(0.3, -p.z); return (round(f * p.x / z, 1), round(-f * p.y / z, 1))
def punch(t, t0, d=0.45): u = (t - t0) / d; return 0.0 if u <= 0 else back(u)
def E_(x): x = np.clip(x, 0, 1); return x * x * x * (x * (6 * x - 15) + 10)
def rotz(P, a, c=(0, 0)): ca, sa = math.cos(a), math.sin(a); x, y = P[:, 0] - c[0], P[:, 1] - c[1]; return np.stack([c[0] + ca * x - sa * y, c[1] + sa * x + ca * y, P[:, 2]], 1)

def f_(x): return float(E_(x))
def bump_(t, t0, d): u = (t - t0) / d; return math.sin(math.pi * u) ** 2 if 0 < u < 1 else 0.0
def slide(t):   # key offsets: right key, wrong key
    if t < S2: r = -3.9 * f_((t - 1.55) / 1.6)
    elif t < 17: r = -3.9 * (1 - f_((t - S3 - 0.27) / 1.3))
    else: r = 0.0
    a = -3.9 * (1 - f_((t - S2 + 0.1) / 1.45)); b = -3.9 * f_((t - w_("jammed") - 0.12) / 0.62); return r, (a + b if S2 - 0.3 < t < S3 + 0.9 else -3.9)
def turn(t):
    wr = math.radians(2.4) * (math.sin((t - w_("still")) * 22) if 0 < t - w_("still") < 0.62 else 0) * bump_(t, w_("still"), 0.62)
    return wr + math.radians(90) * f_((t - w_("so") + 0.05) / 0.75) * (1 - f_((t - w_("agreeing")) / 0.9))
def tint(m, e, g):
    """e = red glow, g = how far it steps back to matte grey"""
    b = m.node_tree.nodes["Principled BSDF"]; c = base_[m.name]; k = 0.16
    b.inputs["Base Color"].default_value = tuple((c[i] + (k - c[i]) * g) * (1 - 0.6 * e) + (0.8 if i == 0 else 0.01) * 0.6 * e for i in range(3)) + (1,); b.inputs["Metallic"].default_value = (0.35 if m.name == "km" else 0.75) * (1 - g) * (1 - 0.7 * e); b.inputs["Roughness"].default_value = 0.18 + 0.4 * g; b.inputs["Emission Strength"].default_value = 1.25 * e
base_ = {m.name: tuple(m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value)[:3] for m in (KP, DP, SPR, KM, FRM)}
def win(t, a, b, d=0.35): return f_((t - a) / d) * (1 - f_((t - b) / d))
def pose(t):
    c, g, lens, fst, col = shot(t)
    for g_ in GRADS: g_.inputs[1].default_value = (*col[0], 1); g_.inputs[2].default_value = (*col[1], 1)
    bg.inputs[1].default_value = 0.62
    sr, sw = slide(t); KR.location.x = sr; KW.location.x = sw; hide(KR, sr < -3.85); hide(KW, sw < -3.85); PLG.rotation_euler.x = turn(t)
    for i in range(5):
        z = FLO
        for s_, H in ((sr, HR_), (sw, HW)):
            if s_ > -3.5: z = max(z, prof(PX[i] - s_, H))
        KPIN[i].location = (PX[i], 0, z + ZP); top = z + KL[i]
        if abs(turn(t)) > math.radians(3): top = ZS
        DPIN[i].location = (PX[i], 0, top + 0.002); set_spring(SPRG[i], PX[i], top + DL + 0.012, TOPZ - 0.0)
    e_code = win(t, w_("secret") - 0.1, S1 + 0.2); e_pin = win(t, w_("five") - 0.2, w_("pushed") - 0.1) + win(t, S2 + 0.7, S3) * 0.8 + win(t, w_("five", 1) - 0.1, w_("once") + 0.2); e_spr = win(t, w_("pushed") - 0.1, w_("and") - 0.1); e_jam = win(t, w_("they") - 0.1, S2 + 0.3)
    line = win(t, w_("one") - 0.2, S5 + 0.3); gr = min(1, e_code * 0.75 + win(t, w_("five") - 0.2, S2 + 0.4) + line * 0.8)
    tint(KM, min(1, e_code), gr * (1 - e_code)); tint(KP, min(1, e_pin), gr * (1 - min(1, e_pin)) * (1 - 0.6 * line)); tint(SPR, e_spr, gr * (1 - e_spr)); tint(DP, min(1, e_jam + win(t, w_("still") - 0.1, S3)), gr * (1 - e_jam)); tint(FRM, 0.0, gr)
    LINE.scale = (max(0.001, line), 1, 1); LINE.hide_render = line < 0.01
    if t < 10: T5P.show(t, -1, S1 + 0.05, instant=True); T1C.show(t, -1, S1 + 0.05, instant=True)
    else: T5P.show(t, S6 + 0.6, fall=1.0, st=0.05); T1C.show(t, S6 + 1.35, fall=0.8, st=0.04)
    TJM.show(t, w_("still") - 0.15, S3 + 0.1, fall=0.9, st=0.04); T1L.show(t, w_("exact") - 0.15, S5 + 0.1, fall=1.0, st=0.05) if False else [setattr(o, "hide_render", True) for o, _ in T1L.ch]; TCL.show(t, w_("turns") + 0.25, S6 + 1.0, fall=0.9, st=0.05)
    side = (g - c).cross(Vector((0, 0, 1))).normalized(); KEY.location = c - side * 1.8 + Vector((0, 0, 1.9)); kd = g - KEY.location
    KEY.rotation_euler = kd.to_track_quat("-Z", "Y").to_euler(); KEY.data.energy = 3.2 * max(4.0, kd.length) ** 2
    look(c, g); CAM.data.lens = lens; CAM.data.dof.aperture_fstop = fst
