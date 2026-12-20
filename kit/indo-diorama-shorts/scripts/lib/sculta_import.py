# Load a Sculta-made .glb (hard-surface prop: chip, phone, machine part) into the Blender scene.
# Usage inside a scene script:  exec(open("/home/claude/idlib/sculta_import.py").read())
#   chip = load_glb("/home/claude/<slug>/models/bga_chip.glb", parent=Z1, size=1.2, loc=(0, 0, 0.12), rot_z=20)
# size = longest horizontal side in Blender units after import (the .glb is in metres, e.g. a 40 mm chip = 0.04).
import bpy, math
from mathutils import Vector
def load_glb(path, parent=None, size=None, loc=(0, 0, 0), rot_z=0.0, name="prop"):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root)
    for o in new:
        if o.parent is None: o.parent = root
    if size:
        pts = [o.matrix_world @ Vector(c) for o in new if o.type == "MESH" for c in o.bound_box]
        w = max(max(p.x for p in pts) - min(p.x for p in pts), max(p.y for p in pts) - min(p.y for p in pts))
        s = size / max(w, 1e-6); root.scale = (s, s, s)
    if parent is not None: root.parent = parent
    root.location = loc; root.rotation_euler = (0, 0, math.radians(rot_z))
    return root
