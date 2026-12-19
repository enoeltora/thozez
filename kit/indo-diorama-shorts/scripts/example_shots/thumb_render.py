import sys
exec(open("/home/claude/nyamuk/scene.py").read().split("if MODE == \"test\":")[0])
import os
LOW = "low" in sys.argv
sc.eevee.taa_render_samples = 6 if LOW else 24
def shot(t, w, h, path, cam=None):
    pose(t)
    bpy.context.view_layer.update()
    if cam: look(Vector(cam[0]), Vector(cam[1]))
    if LOW: w, h = w // 3, h // 3
    sc.render.resolution_x, sc.render.resolution_y = w, h; sc.render.filepath = path; bpy.ops.render.render(write_still=True)
os.makedirs("/home/claude/nyamuk/thumb", exist_ok=True)
T_ = 2.3   # signal just died: rings gone, beacon blinking red
CAM.data.lens = 34; CAM.data.dof.aperture_fstop = 2.2
if "honly" not in sys.argv: shot(T_, 1080, 1920, "/home/claude/nyamuk/thumb/v_raw.png", cam=(polar(-70, 6.4, 1.3), Vector((0, 0, 2.55))))
CAM.data.lens = 30
if "vonly" not in sys.argv: shot(T_, 1920, 1080, "/home/claude/nyamuk/thumb/h_raw.png", cam=(polar(-62, 6.2, 1.6), polar(-150, 1.6, 1.7)))
