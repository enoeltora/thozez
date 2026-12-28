random.seed(3)
bpy.ops.mesh.primitive_plane_add(size=120, location=(0, 0, 0)); link(bpy.context.object, None, FLOOR)
RING = 7.0
def zone_at(deg, r=RING): a = math.radians(deg); return Vector((r * math.cos(a), r * math.sin(a), 0))
bpy.ops.object.light_add(type="SUN"); SUNL = bpy.context.object; SUNL.data.energy = 1.5; SUNL.data.angle = math.radians(14)
SUNL.data.color = (1.0, 0.93, 0.84); SUNL.rotation_euler = (math.radians(50), 0, math.radians(-35))
for deg, col, en in ((-60, (1, 0.86, 0.74), 780), (60, (0.88, 0.92, 1.0), 560), (180, (1, 0.82, 0.7), 560)):
    bpy.ops.object.light_add(type="AREA"); L = bpy.context.object; L.data.size = 9; L.data.energy = en; L.data.color = col
    p = zone_at(deg, 15); L.location = (p.x, p.y, 9); d = Vector((0, 0, 1.0)) - L.location; L.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
def slab(name, parent, w=4.8, d=3.2, h=0.12, r=0.3):
    o = rrect_prism(name, w, d, h, r, ZSLAB, parent); o.rotation_euler = (math.pi / 2, 0, 0); o.location = (0, 0, h / 2)
    box(name + "rim", (w - 0.2, 0.04, 0.02), (0, -d / 2 + 0.02, h), REDG, parent)
def piv(name, parent, loc):
    p = root(name); p.parent = parent; p.location = loc; return p
def mesh_obj(name, vs, fs, mat, parent=None, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.update()
    for p in me.polygons: p.use_smooth = smooth
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return link(o, parent, mat)
def torus_arc(name, R, r, a0, a1, mat, parent=None, th=0.03, nu=48, nv=24):
    """hollow torus section from angle a0..a1 (deg) with wall thickness th and capped ends (cutaway)"""
    vs = []; fs = []
    for layer, rr in enumerate((r, r - th)):
        for i in range(nu + 1):
            u = math.radians(a0 + (a1 - a0) * i / nu)
            for j in range(nv):
                v = 2 * math.pi * j / nv
                vs.append(((R + rr * math.cos(v)) * math.cos(u), (R + rr * math.cos(v)) * math.sin(u), rr * math.sin(v)))
    off = (nu + 1) * nv
    for layer in (0, 1):
        b = layer * off
        for i in range(nu):
            for j in range(nv):
                a, c = b + i * nv + j, b + i * nv + (j + 1) % nv
                f = (a, c, c + nv, a + nv); fs.append(f if layer == 0 else f[::-1])
    for i in (0, nu):
        for j in range(nv):
            a, c = i * nv + j, i * nv + (j + 1) % nv
            f = (a, c, off + c, off + a); fs.append(f if i == nu else f[::-1])
    return mesh_obj(name, vs, fs, mat, parent)
def tube_path(name, pts, rad, mat, parent=None, closed=False):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = rad; cu.bevel_resolution = 3
    sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for k, p in enumerate(pts): sp.points[k].co = (*p, 1)
    sp.use_cyclic_u = closed
    o = bpy.data.objects.new(name, cu); bpy.context.collection.objects.link(o); o.data.materials.append(mat)
    if parent: o.parent = parent
    return o

def ring(name, R, r, loc, mat, parent, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=64, minor_segments=10, location=loc)
    o = link(bpy.context.object, parent, mat); o.rotation_euler = rot
    for p in o.data.polygons: p.use_smooth = True
    return o
