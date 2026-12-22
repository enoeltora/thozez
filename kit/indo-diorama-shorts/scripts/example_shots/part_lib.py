# ---------------- "Selmu di tubuh ibumu" (#13): glass peg-doll mother + child, womb with placenta path, 59 women (37 lit), brain ----------------
from mathutils import noise
SKIN = M("skin", (0.66, 0.40, 0.28), 0.5); HAIR = M("hair", (0.02, 0.014, 0.012), 0.45)
HIJ = M("hij", (0.72, 0.16, 0.22), 0.55); HIJ2 = M("hij2", (0.60, 0.11, 0.17), 0.55)
GMOM = M("gmom", (1.0, 0.55, 0.55), 0.08, 0.0, (0.5, 0.12, 0.12), 0.25, alpha=0.30); GKID = M("gkid", (0.45, 0.7, 1.0), 0.08, 0.0, (0.08, 0.2, 0.45), 0.25, alpha=0.32)
VEIN = M("vein", (0.75, 0.05, 0.07), 0.3, 0.0, (0.8, 0.04, 0.06), 0.6); HEART = M("heart", (0.85, 0.05, 0.08), 0.3, 0.0, (1.0, 0.05, 0.08), 1.2)
GCELL = M("gcell", (1.0, 0.7, 0.2), 0.3, 0.0, (1.0, 0.45, 0.06), 4.5); BCELL = M("bcell", (0.3, 0.7, 1.0), 0.3, 0.0, (0.2, 0.6, 1.0), 6.0)
WOMB = M("womb", (1.0, 0.45, 0.45), 0.1, 0.0, (0.5, 0.1, 0.1), 0.3, alpha=0.22); PLAC = M("plac", (0.50, 0.05, 0.07), 0.45); CORD = M("cord", (0.9, 0.62, 0.6), 0.35)
BRAINM = M("brainm", (0.80, 0.42, 0.42), 0.4); PINKC = M("pinkc", (0.95, 0.55, 0.6), 0.5); CREAM = M("cream", (0.95, 0.88, 0.8), 0.5); FLAME = M("flame", (1.0, 0.7, 0.2), 0.3, 0.0, (1.0, 0.55, 0.1), 14.0)
STAND = M("stand", (0.12, 0.12, 0.13), 0.4, 0.9); DIM = M("dim", (0.42, 0.33, 0.31), 0.6)
def lathe(name, prof, mat, parent=None, seg=48):
    vs = []; fs = []
    for r, z in prof:
        for k in range(seg): a = 2 * math.pi * k / seg; vs.append((r * math.cos(a), r * math.sin(a), z))
    for i in range(len(prof) - 1):
        for k in range(seg): fs.append((i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k))
    fs += [tuple(range(seg))[::-1], tuple(range((len(prof) - 1) * seg, len(prof) * seg))]
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    for p in me.polygons: p.use_smooth = len(p.vertices) == 4
    return link(o, parent, mat)
_ICO = {}
def ico(name, r, mat, parent=None):
    if mat.name not in _ICO:
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0); me = bpy.data.meshes.new("ico" + mat.name); bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth = True
        me.materials.append(mat); _ICO[mat.name] = me
    o = bpy.data.objects.new(name, _ICO[mat.name]); bpy.context.collection.objects.link(o); o.scale = (r, r, r); o.parent = parent; return o
def along(P, u):   # point on a polyline at 0..1 of its length
    d = [0.0]
    for a, b in zip(P, P[1:]): d.append(d[-1] + (Vector(b) - Vector(a)).length)
    s = (u % 1.0) * d[-1]
    for i in range(len(P) - 1):
        if s <= d[i + 1]: return Vector(P[i]).lerp(Vector(P[i + 1]), (s - d[i]) / max(d[i + 1] - d[i], 1e-6))
    return Vector(P[-1])
def smooth(P, n=8, closed=False):   # Catmull-Rom
    out = []; m = len(P)
    for i in range(m if closed else m - 1):
        g = lambda j: Vector(P[j % m]) if closed else Vector(P[max(0, min(m - 1, j))])
        a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
        for k in range(n):
            u = k / n; out.append(tuple(0.5 * ((2 * b) + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3)))
    out.append(out[0] if closed else tuple(P[-1])); return out
def face(H, r):
    for sx in (-1, 1):
        e = [(sx * 0.36 * r + 0.13 * r * math.cos(a), -0.93 * r - 0.02 * r, 0.08 * r + 0.10 * r * math.sin(a)) for a in [math.pi * k / 8 for k in range(9)]]
        tube_path("eye", e, 0.032 * r, HAIR, H, 3)
        c = sph("cheek", 0.13 * r, (sx * 0.52 * r, -0.80 * r, -0.2 * r), PINKC, H); c.scale = (1, 0.35, 0.8)
    tube_path("smile", [(0.2 * r * math.cos(a), -0.965 * r, -0.2 * r + 0.13 * r * math.sin(a)) for a in [math.pi + math.pi * k / 8 for k in range(9)]], 0.032 * r, HIJ2, H, 3)
def heart(parent, s, loc):
    H = root("heart"); H.parent = parent; H.location = loc
    for sx in (-1, 1): o = sph("h", 0.55 * s, (sx * 0.38 * s, 0, 0.25 * s), HEART, H)
    c = lathe("hc", [(0.02 * s, -0.95 * s), (0.45 * s, -0.35 * s), (0.86 * s, 0.12 * s), (0.7 * s, 0.32 * s)], HEART, H); c.scale = (1, 0.62, 1); return H
