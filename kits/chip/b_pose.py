
ANCH = {}
SHOTS = [
 (0.0, "CEN", (0.35, -1.5, 0.42), (0.25, -1.4, 0.4), (0, -0.85, 0.27), (0, -0.85, 0.27), 70, 1.6),
 (2.6, "CEN", (0, -3.4, 1.6), (0, -3.1, 1.4), (0, 0, 0.25), (0, 0, 0.25), 40, 2.4),
 (5.6, "Z1", (-0.3, -2.3, 0.95), (-0.2, -2.1, 0.85), (0.25, 0.1, 0.18), (0.25, 0.1, 0.18), 42, 2.2),
 (8.4, "Z1", (-0.05, -0.75, 0.55), (-0.1, -0.6, 0.45), (-0.15, 0.1, 0.24), (-0.15, 0.1, 0.24), 80, 1.6),
 (11.4, "Z2", (-0.9, -2.1, 1.0), (-0.75, -1.9, 0.95), (0, 0.1, 0.4), (0, 0.1, 0.4), 50, 2.2),
 (15.0, "Z2", (0.5, -1.5, 0.7), (0.4, -1.35, 0.65), (0.1, 0.1, 0.38), (0.1, 0.1, 0.38), 55, 2.0),
 (18.4, "Z3", (0.4, -1.3, 0.6), (0.3, -1.15, 0.55), (0, 0.05, 0.32), (0, 0.05, 0.32), 65, 1.8),
 (22.0, "Z3", (0, -3.6, 1.3), (0, -3.3, 1.25), (0, 0.1, 1.0), (0, 0.1, 1.0), 35, 2.4),
 (24.0, "Z4", (-0.2, -1.2, 0.55), (-0.35, -1.05, 0.45), (-0.4, 0.1, 0.2), (-0.4, 0.1, 0.2), 70, 1.6),
 (26.5, "Z4", (0.6, -1.6, 0.85), (0.7, -1.3, 0.8), (0.8, 0.25, 0.75), (0.8, 0.25, 0.75), 50, 2.0),
]
ROOTS = {"CEN": CEN, "Z1": Z1, "Z2": Z2, "Z3": Z3, "Z4": Z4}
TR = 1.0   # seconds of smooth camera move between shots (no hard cuts — person's rule, Dec 20)
def _pose_at(i, t):
    s = SHOTS[i]; t1 = SHOTS[i + 1][0] if i + 1 < len(SHOTS) else TOTAL
    u = min(1.0, max(0.0, (t - s[0]) / max(0.01, t1 - s[0]))); u = u * u * (3 - 2 * u) * 0.6 + u * 0.4
    R = ROOTS[s[1]].matrix_world
    return R @ Vector(s[2]).lerp(Vector(s[3]), u), R @ Vector(s[4]).lerp(Vector(s[5]), u), s[6], s[7], s[1]
def shot(t):
    i = max(k for k in range(len(SHOTS)) if SHOTS[k][0] <= t)
    c, g, lens, fst, zone = _pose_at(i, t)
    # glide from the previous shot's last framing into this one over TR seconds, arcing up and out so it reads as a camera move
    if i > 0 and t < SHOTS[i][0] + TR:
        w = (t - SHOTS[i][0]) / TR; w = w * w * w * (w * (6 * w - 15) + 10)
        c0, g0, l0, f0, z0 = _pose_at(i - 1, SHOTS[i][0] - 1e-3)
        lift = Vector((0, 0, 1.2 * math.sin(math.pi * w)))
        mid_out = (c0.lerp(c, w)).normalized() * (0.8 * math.sin(math.pi * w)) if (c0.lerp(c, w)).length > 0 else Vector()
        c = c0.lerp(c, w) + lift + mid_out; g = g0.lerp(g, w)
        lens = l0 + (lens - l0) * w; fst = max(f0, fst) + 1.0 * math.sin(math.pi * w)
        zone = zone if w > 0.5 else z0
    return c, g, lens, fst, zone
def flick(caps, t, rate):
    for c, ph in caps:
        on = (math.sin((t * rate + ph * 37.0) * 6.283) + 0.3 * math.sin(t * rate * 2.7 + ph * 11)) > 0.1
        setmat(c, GLOWON if on else GLOWOFF)
def pose(t):
    ANCH.clear()
    emis(bpy.data.materials["redg"], 7.0)
    c, g, lens, fst, zone = shot(t)
    # ---- switches flicker only in the zone on camera (speed: slow, then crazy on "flip")
    tf = wt("flip") - 0.2
    if zone == "CEN": flick(CAPS0, t, 0.8)
    if zone == "Z1": flick(CAPS1, t, 1.5)
    if zone == "Z3": flick(CAPS3, t, 0.6)
    if zone == "Z4": flick(CAPS4, t, 1.0 if t < tf else 9.0)
    ANCH["people0"] = tuple(zw(CEN, (-0.3, -0.95, 0.45))); ANCH["grid0"] = tuple(zw(CEN, (0.4, 0.2, 0.4)))
    ANCH["chip1"] = tuple(zw(B1, (-0.15, 0, 0.35))); ANCH["finger"] = tuple(zw(B1, (0.7, -0.05, 0.5)))
    # ---- Z2: gate up on "lets" (electrons flow), down on "blocks"; up on "On" (lamp on), down on "Off"
    t1, t2, t3, t4 = wt("lets") - 0.2, wt("blocks") - 0.1, wt("on") - 0.1, wt("off") - 0.1
    up = (t1 <= t < t2) or (t3 <= t < t4)
    GATE.location.z = 0.4 + (0.16 if up else 0.0)
    for k, e in enumerate(ELECS):
        u = ((t * 1.2) + k / len(ELECS)) % 1.0
        e.location = (-0.6 + 1.2 * u, -0.1 + 0.2 * ((k * 7) % 3) / 2, 0.27); hide(e, not up)
    setmat(LAMP, GLOWON if (t3 <= t < t4) else GLOWOFF)
    ANCH["gate"] = tuple(zw(T2, (0, 0, 0.78))); ANCH["lamp"] = tuple(zw(T2, (0.65, -0.35, 0.6)))
    # ---- Z3: UV light + mask on "carved"
    tc = wt("carved") - 0.3
    for o in (BEAM, LIGHTSRC, MASK): hide(o, t < tc)
    ANCH["hair"] = tuple(zw(W3, (0.5, 0.0, 0.45))); ANCH["beam"] = tuple(zw(W3, (0.5, 0, 1.0)))
    # ---- Z4: phone screen (no battery icon)
    hide(BF4, True)
    ANCH["grid4"] = tuple(zw(F4, (0, 0, 0.35))); ANCH["phone4"] = tuple(zw(Z4, (0.8, 0.25, 1.35)))
    # ---- camera
    look(c, g); CAM.data.lens = lens; CAM.data.dof.aperture_fstop = fst
