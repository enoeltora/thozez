random.seed(13)
FLOOR.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.15, 0.065, 0.05, 1); bg.inputs[0].default_value = (0.045, 0.02, 0.017, 1)
TOTAL = TOTAL_N
bpy.ops.mesh.primitive_plane_add(size=120, location=(0, 0, 0)); link(bpy.context.object, None, FLOOR)
RING = 5.6
def zone_at(deg, r=RING): a = math.radians(deg); return Vector((r * math.cos(a), r * math.sin(a), 0))
bpy.ops.object.light_add(type="SUN"); SUNL = bpy.context.object; SUNL.data.energy = 2.2; SUNL.data.angle = math.radians(10)
SUNL.data.color = (1.0, 0.93, 0.84); SUNL.rotation_euler = (math.radians(48), 0, math.radians(-30))
for deg, col, en in ((-60, (1, 0.86, 0.74), 780), (60, (0.88, 0.92, 1.0), 560), (180, (1, 0.82, 0.7), 560), (-120, (0.9, 0.92, 1.0), 480)):
    bpy.ops.object.light_add(type="AREA"); L = bpy.context.object; L.data.size = 9; L.data.energy = en; L.data.color = col
    p = zone_at(deg, 14); L.location = (p.x, p.y, 9); d = Vector((0, 0, 1.0)) - L.location; L.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
def slab(name, parent, w=4.0, d=3.0, h=0.12, r=0.3):
    o = rrect_prism(name, w, d, h, r, ZSLAB, parent); o.rotation_euler = (math.pi / 2, 0, 0); o.location = (0, 0, h / 2)
    box(name + "rim", (w - 0.2, 0.04, 0.02), (0, -d / 2 + 0.02, h), REDG, parent)
def piv(name, parent, loc):
    p = root(name); p.parent = parent; p.location = loc; return p
def tube_path(name, pts, rad, mat, parent=None, res=6):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = rad; cu.bevel_resolution = res; cu.use_fill_caps = True
    sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts): sp.points[i].co = (*p, 1)
    o = bpy.data.objects.new(name, cu); bpy.context.collection.objects.link(o); cu.materials.append(mat)
    if parent: o.parent = parent
    return o
def torus(name, R, r, loc, mat, parent=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, location=loc, rotation=rot, major_segments=48, minor_segments=10)
    o = bpy.context.object; o.name = name; bpy.ops.object.shade_smooth(); return link(o, parent, mat)
def zw(Zr, local): return Zr.matrix_world @ Vector(local)
def hide(o, h):
    o.hide_render = h
    for ch in o.children_recursive: ch.hide_render = h
def popscale(o, g, base=(1, 1, 1)):
    g = max(g, 0.0); o.scale = (base[0] * max(g, 0.001), base[1] * max(g, 0.001), base[2] * max(g, 0.001)); hide(o, g < 0.01)
def emis(mat, v): mat.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = v
ANCH = {}

