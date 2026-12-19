import sys
exec(open("/home/claude/turun/scene.py").read().split("if MODE == \"test\":")[0])
import os
LOW = "low" in sys.argv
sc.eevee.taa_render_samples = 6 if LOW else 24
def shot(t, w, h, path, cam=None):
    pose(t)
    bpy.context.view_layer.update()
    if cam: look(Vector(cam[0]), Vector(cam[1]))
    if LOW: w, h = w // 3, h // 3
    sc.render.resolution_x, sc.render.resolution_y = w, h; sc.render.filepath = path; bpy.ops.render.render(write_still=True)
os.makedirs("/home/claude/turun/thumb", exist_ok=True)
T_ = 0.5   # sunk state: street below the glowing sea line, 1974 line above the roofs
CAM.data.lens = 30; CAM.data.dof.aperture_fstop = 2.2
if "honly" not in sys.argv: shot(T_, 1080, 1920, "/home/claude/turun/thumb/v_raw.png", cam=((0.95, -2.3, 1.95), (0.62, 0.15, 1.36)))
CAM.data.lens = 28
if "vonly" not in sys.argv: shot(T_, 1920, 1080, "/home/claude/turun/thumb/h_raw.png", cam=((1.7, -3.1, 1.95), (0.35, 0.1, 1.3)))
