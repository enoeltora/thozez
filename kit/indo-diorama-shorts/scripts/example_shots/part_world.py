# ---------------- COLOUR WORLDS + toy characters (Dec 25, person's laptop-screen refs: saturated worlds, chunky 3D words, glossy heroes) ----------------
# world(t): WORLDS = [(t_start, (r,g,b)), ...] one saturated colour per shot group; floor + background blend during the camera move into it.
# only(t, {root: (t_in, t_out)}): parks zones that are off camera below the floor (clean background, faster render).
WSLAB = M("wslab", (0.92, 0.9, 0.86), 0.35)
def gm(name, col, rough=0.22, es=0.0): return M(name, col, rough, 0.0, col, es)
YEL = gm("yel", (1.0, 0.55, 0.02), es=0.15); ORG = gm("org", (1.0, 0.2, 0.01), es=0.12); CRIM = gm("crim", (0.75, 0.01, 0.02), es=0.12); TEAL = gm("teal", (0.0, 0.35, 0.38), es=0.1)
BLUEG = gm("blueg", (0.02, 0.12, 0.6), es=0.1); PORC = gm("porc", (0.95, 0.93, 0.9)); MOUTH = M("mouth", (0.10, 0.004, 0.008), 0.35); TONG = M("tong", (0.9, 0.18, 0.2), 0.3); TOOTH = M("tooth", (0.97, 0.95, 0.9), 0.2)
TEAR = M("tear", (0.5, 0.85, 1.0), 0.05, 0.0, (0.3, 0.7, 1.0), 0.8); GREYH = M("greyh", (0.8, 0.8, 0.8), 0.6); CHROME = M("chrome", (0.9, 0.9, 0.92), 0.08, 1.0)
WORLDS = [(0.0, (0.9, 0.25, 0.02))]
def set_world(c):
    b = FLOOR.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = 0.5
    b.inputs["Emission Color"].default_value = (*c, 1); b.inputs["Emission Strength"].default_value = 0.18
    bg.inputs[0].default_value = (*[x * 0.85 + 0.004 for x in c], 1)
def world(t):
    W2 = WORLDS + [(TOTAL, WORLDS[0][1])]; c = W2[0][1]
    for (a, ca), (b, cb) in zip(W2, W2[1:]):
        if a <= t <= b: u = ease((t - (b - MOVE)) / MOVE); c = tuple(x + (y - x) * u for x, y in zip(ca, cb))
    set_world(c)
def only(t, D):
    for z, spans in D.items():
        on = any(a - 0.85 <= t <= b + 0.1 for a, b in spans); z.location.z = 0.0 if on else -60.0
import glob as _g
FBLK = bpy.data.fonts.load("/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat-Black.ttf")
def chunky(txt, size, mat, parent, loc, rot=(math.pi / 2, 0, 0), ext=0.12, bev=0.014):   # thick bevelled 3D word / number
    cu = bpy.data.curves.new("chk", "FONT"); cu.body = txt; cu.font = FBLK; cu.size = size; cu.extrude = ext * size; cu.bevel_depth = bev * size; cu.bevel_resolution = 3; cu.offset = -0.006 * size; cu.space_character = 1.06; cu.align_x = "CENTER"
    o = bpy.data.objects.new("chk", cu); bpy.context.collection.objects.link(o); cu.materials.append(mat); o.location = loc; o.rotation_euler = rot; o.parent = parent; return o
class Toy:   # peg doll with a face that can yawn: yawn(y) 0..1
    def __init__(s, parent, loc, sc_, body, hijab=None, hair=None, rz=0.0, old=False):
        s.R = root("toy", loc, rz); s.R.parent = parent; s.R.scale = (sc_,) * 3
        lathe("tb", [(0.50, 0.0), (0.56, 0.05), (0.52, 0.35), (0.44, 0.75), (0.38, 1.05), (0.31, 1.25), (0.19, 1.38)], body, s.R)
        s.H = root("th"); s.H.parent = s.R; s.H.location = (0, 0, 1.36); H = root("th2"); H.parent = s.H; H.location = (0, 0, 0.42); s.H2 = H; r = 0.46; s.r = r
        sph("tf", r, (0, 0, 0), SKIN, H)
        if hijab:
            h = sph("tj", r * 1.13, (0, 0.10, 0.03), hijab, H); h.scale = (1.0, 0.93, 1.03); torus("tjr", r * 0.93, 0.075, (0, -0.16, 0.0), hijab, H, (math.pi / 2, 0, 0))
        else:
            h = sph("tr", r * 1.06, (0, 0.09, 0.09), GREYH if old else (hair or HAIR), H); h.scale = (1, 0.95, 0.95)
        s.eyes = []
        for sx in (-1, 1):
            p = piv("ep", H, (sx * 0.38 * r, -0.90 * r, 0.20 * r)); e = [(0.17 * r * math.cos(a), -0.05 * r, 0.10 * r * math.sin(a)) for a in [math.pi * k / 8 for k in range(9)]]
            tube_path("te", e, 0.036 * r, HAIR, p, 3); s.eyes.append(p)
            b = tube_path("tbw", [(sx * 0.38 * r + 0.18 * r * u, -0.93 * r + 0.0 * r, 0.52 * r - 0.05 * r * u * u) for u in (-1, -0.5, 0, 0.5, 1)], 0.03 * r, GREYH if old else HAIR, H, 3)
            c = sph("tc", 0.15 * r, (sx * 0.62 * r, -0.74 * r, -0.12 * r), PINKC, H); c.scale = (1, 0.35, 0.8)
            if old: torus("tg", 0.24 * r, 0.025 * r, (sx * 0.38 * r, -1.0 * r, 0.2 * r), STAND, H, (math.pi / 2, 0, 0))
        s.M = piv("tm", H, (0, -0.86 * r, -0.36 * r)); m = sph("tmm", 1.0, (0, 0, 0), MOUTH, s.M); m.scale = (0.30 * r, 0.20 * r, 0.36 * r)
        tg = sph("tmt", 1.0, (0, -0.08 * r, -0.20 * r), TONG, s.M); tg.scale = (0.18 * r, 0.13 * r, 0.12 * r)
        th = sph("tmh", 1.0, (0, -0.10 * r, 0.26 * r), TOOTH, s.M); th.scale = (0.16 * r, 0.08 * r, 0.05 * r)
        s.S = tube_path("ts", [(0.2 * r * math.cos(a), -0.965 * r, -0.26 * r + 0.13 * r * math.sin(a)) for a in [math.pi + math.pi * k / 8 for k in range(9)]], 0.034 * r, HIJ2, H, 3)
        s.T = [sph("tt", 0.075 * r, (sx * 0.62 * r, -0.86 * r, 0.12 * r), TEAR, H) for sx in (-1, 1)]
    def yawn(s, y, sway=0.0):
        y = clamp(y); s.M.scale = (0.35 + 0.75 * y, 1, max(0.02, 1.12 * y)); hide(s.M, y < 0.06); s.S.hide_render = y >= 0.06
        s.H2.scale = (1 - 0.05 * y, 1, 1 + 0.10 * y); s.H.rotation_euler = (-0.20 * y, sway, 0)
        for e in s.eyes: e.scale = (1 + 0.15 * y, 1, 1 - 0.75 * y)
        for k in s.T: g = clamp((y - 0.7) / 0.3); k.scale = (max(g, 0.001),) * 3; k.hide_render = g < 0.02
