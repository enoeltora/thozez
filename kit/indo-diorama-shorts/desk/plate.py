import bpy, math, json
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.engine = "BLENDER_EEVEE"; sc.render.resolution_x = 1080; sc.render.resolution_y = 1920
sc.eevee.taa_render_samples = 64; sc.eevee.use_gtao = True; sc.eevee.use_bloom = False; sc.eevee.use_soft_shadows = True
sc.view_settings.view_transform = "Filmic"; sc.view_settings.look = "Medium High Contrast"
def M(n, c, r=0.5, m=0.0, e=None, es=0.0):
    mt = bpy.data.materials.new(n); mt.use_nodes = True; b = mt.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = r; b.inputs["Metallic"].default_value = m
    if e: b.inputs["Emission Color"].default_value = (*e, 1); b.inputs["Emission Strength"].default_value = es
    return mt
def box(n, s, loc, mat, bev=0.0):
    bpy.ops.mesh.primitive_cube_add(location=loc); o = bpy.context.object; o.name = n; o.scale = (s[0]/2, s[1]/2, s[2]/2)
    bpy.ops.object.transform_apply(scale=True)
    if bev: md = o.modifiers.new("b", "BEVEL"); md.width = bev; md.segments = 3
    o.data.materials.append(mat); bpy.ops.object.shade_smooth(); return o
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.004, 0.003, 0.003, 1)
WOOD = M("wood", (0.06, 0.03, 0.015), 0.35); WALL = M("wall", (0.02, 0.015, 0.013), 0.95); BLK = M("blk", (0.015, 0.015, 0.017), 0.35, 0.2)
box("desk", (3.2, 1.4, 0.06), (0, 0.2, 0.72), WOOD, 0.01); box("wall", (6, 0.1, 4), (0, 1.3, 2), WALL)
# portrait monitor 9:16 (screen 0.405 x 0.72), bezel, stand
box("bezel", (0.44, 0.03, 0.76), (0, 0.45, 1.27), BLK, 0.008)
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0.4345, 1.27), rotation=(math.pi/2, 0, 0)); scr = bpy.context.object; scr.name = "screen"; scr.scale = (0.405, 0.72, 1)
scr.data.materials.append(M("scr", (0.0, 0.0, 0.0), 0.0, 0, (1.0, 0.0, 1.0), 1.0))   # flat magenta = screen mask (2D composite puts the video here)
box("neck", (0.05, 0.04, 0.36), (0, 0.5, 0.92), BLK); box("foot", (0.3, 0.22, 0.015), (0, 0.48, 0.755), BLK, 0.004)
# keyboard with RGB under-glow, mouse, plush, lamp glow
box("kb", (0.46, 0.15, 0.025), (0, 0.05, 0.765), BLK, 0.004)
for i in range(16):
    for j in range(5):
        box("k", (0.024, 0.024, 0.01), (-0.2 + i * 0.0265, -0.005 + j * 0.028, 0.782), M("key", (0.03, 0.03, 0.035), 0.4))
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0.05, 0.751)); g = bpy.context.object; g.scale = (0.47, 0.155, 1); g.data.materials.append(M("rgb", (0, 0, 0), 0.5, 0, (0.1, 0.45, 1.0), 2.5))
box("mouse", (0.06, 0.1, 0.03), (0.33, 0.05, 0.765), BLK, 0.015)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.07, location=(-0.42, 0.25, 0.82)); p = bpy.context.object; p.data.materials.append(M("plush", (0.75, 0.7, 0.72), 0.95)); bpy.ops.object.shade_smooth()
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.05, location=(-0.42, 0.25, 0.92)); p = bpy.context.object; p.data.materials.append(M("plush2", (0.75, 0.7, 0.72), 0.95)); bpy.ops.object.shade_smooth()
bpy.ops.mesh.primitive_cylinder_add(radius=0.035, depth=0.5, location=(0.55, 0.6, 1.0)); l = bpy.context.object; l.data.materials.append(M("tube", (0, 0, 0), 0.3, 0, (0.15, 0.9, 1.0), 12))
for loc, e, col, sz in (((-1.3, 0.3, 1.8), 40, (1.0, 0.45, 0.2), 1.0), ((1.0, 0.8, 1.6), 18, (0.2, 0.6, 1.0), 0.8), ((0, -0.1, 1.27), 5, (0.9, 0.85, 1.0), 0.45)):
    bpy.ops.object.light_add(type="AREA", location=loc); L = bpy.context.object; L.data.energy = e; L.data.color = col; L.data.size = sz
    L.rotation_euler = (Vector((0, 0.4, 1.0)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
bpy.ops.object.camera_add(location=(0.03, -0.75, 1.36)); c = bpy.context.object; sc.camera = c; c.data.lens = 30
c.rotation_euler = (Vector((0, 0.43, 1.14)) - c.location).to_track_quat("-Z", "Y").to_euler()
c.data.dof.use_dof = True; c.data.dof.focus_object = scr; c.data.dof.aperture_fstop = 2.8
sc.render.filepath = "/home/claude/desk/plate.png"; bpy.ops.render.render(write_still=True)
# screen corners in pixels
from bpy_extras.object_utils import world_to_camera_view
bpy.context.view_layer.update(); out = []
for v in [(-0.5, -0.5, 0), (0.5, -0.5, 0), (0.5, 0.5, 0), (-0.5, 0.5, 0)]:
    q = world_to_camera_view(sc, c, scr.matrix_world @ Vector(v)); out.append([q.x * 1080, (1 - q.y) * 1920])
json.dump(out, open("/home/claude/desk/screen_corners.json", "w")); print("CORNERS", out)
