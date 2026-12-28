import sys, os; exec(open(os.path.dirname(os.path.abspath(sys.argv[sys.argv.index("-P") + 1])) + "/cooker.py").read())
CUES = assemble([(feet, .30, (0, -1, .5)), (base, .62, None), (heat, .98, None), (th, 1.28, (0, -.6, 1)), (body, 1.72, (0, .3, 1)), (pot, 2.14, (0, 0, 1)), (ric, 2.50, (0, 0, 1)), (lid, 2.92, (.3, 0, 1))])
for o, t in ((mag, 1.28), (sp, 1.28), (lev, .98)):
    for q in family(o):
        for f, h in ((0, True), (int(t * FPS), False)): q.hide_render = h; q.keyframe_insert("hide_render", frame=f)
lift([lid, ric, pot, body], 3.35)
KL = 6.35                                                              # KLIK: ferrite loses its pull, spring drives the magnet down, lever flips
for f in range(int(TOTAL * FPS) + 1):
    u = max(0, f / FPS - KL); a = 0 if u <= 0 else 1 - math.exp(-u * 26) * math.cos(u * 46); kf(mag, "location", (0, 0, -.115 * a), f); kf(sp, "scale", (1, 1, 1 + .115 * a / .258), f); kf(lev, "rotation_euler", (.075 * a, 0, 0), f)
for t, e in ((0, .0), (3.3, .0), (4.2, 1.3), (KL + .1, 1.3), (KL + .7, .04)): kf(hb.inputs["Emission Strength"], "default_value", e, t * FPS)   # the heater glows, then goes out after the click
stage(dark=[(3.4, 4.3, .035)]); T = emp("tg"); c = camera(50, 5.6, T); colour_render(); bpy.context.scene.eevee.motion_blur_steps = 1; bpy.context.scene.view_settings.view_transform = "Standard"
path_cam(c, [(0, (3.9, -8.2, 4.2), (0, 0, .8), 50), (1.7, (1.5, -8.8, 4.3), (0, 0, 1.15), 50), (3.4, (-.9, -8.5, 3.9), (0, 0, 1.2), 50), (4.6, (-.7, -4.3, 1.65), (0, -.1, .50), 58), (6.1, (.05, -3.4, 1.15), (0, -.1, .42), 58), (TOTAL, (.75, -3.6, 1.2), (0, -.1, .40), 58)], FPS, TOTAL, [(KL, .035)])
for t, y in ((0, -.9), (3.5, -1.), (4.9, -.1), (TOTAL, -.1)): kf(T, "location", (0, y, .8), t * FPS)
linear(); sc = bpy.context.scene; sc.render.fps = FPS; sc.frame_start = 0; sc.frame_end = int(TOTAL * FPS) - 1; bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath("mech_demo.blend")); print("SAVED", CUES)
