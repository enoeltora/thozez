import sys, os; exec(open(os.path.dirname(os.path.abspath(sys.argv[sys.argv.index("-P") + 1])) + "/cooker.py").read())
CUES = assemble([(heat, .34, None), (th, .70, (0, -.6, 1)), (body, 1.12, (0, .3, 1)), (pot, 1.56, (0, 0, 1)), (ric, 1.98, (0, 0, 1)), (lid, 2.44, (.3, 0, 1))])   # feet, base and lever are already there on frame 0, the heater is landing
for o in (mag, sp):
    for q in family(o):
        for f, h in ((0, True), (int(.05 * FPS), False)): q.hide_render = h; q.keyframe_insert("hide_render", frame=f)
for o in (mag, sp):                                                    # magnet and spring travel with the thermostat
    L = o.location.copy(); v = Vector((0, -.6, 1)).normalized()
    for f in range(0, 40): o.location = L + v * 5.0 * (1 - minjerk(max(0, (f / FPS + .02) / .72) ** .82)); o.keyframe_insert("location", frame=f)
    o.location = L
lift([lid, ric, pot, body], 3.2)
KL = 6.35                                                              # KLIK: ferrite loses its pull, spring drives the magnet down, lever flips
for f in range(int(KL * FPS) - 1, int(TOTAL * FPS) + 1):
    a = spring_to(f / FPS - KL, 3.6, .58); kf(mag, "location", (0, 0, -.115 * a), f); kf(sp, "scale", (1, 1, 1 + .115 * a / .258), f); kf(lev, "rotation_euler", (.075 * a, 0, 0), f)
for t, e in ((0, .0), (3.3, .0), (4.2, 1.3), (KL + .1, 1.3), (KL + .7, .04)): kf(hb.inputs["Emission Strength"], "default_value", e, t * FPS)   # the heater glows, then goes out after the click
stage(dark=[(3.4, 4.3, .035)]); T = emp("tg"); c = camera(50, 5.6, T); colour_render(); fast(); bpy.context.scene.view_settings.view_transform = "Standard"
path_cam(c, [(0, (3.9, -8.2, 4.2), (0, 0, .8), 50), (1.7, (1.5, -8.8, 4.3), (0, 0, 1.15), 50), (3.4, (-.9, -8.5, 3.9), (0, 0, 1.2), 50), (4.6, (-.7, -4.3, 1.65), (0, -.1, .50), 58), (6.1, (.05, -3.4, 1.15), (0, -.1, .42), 58), (TOTAL, (.75, -3.6, 1.2), (0, -.1, .40), 58)], FPS, TOTAL, [(KL, .03)])
for t, y in ((0, -.9), (3.5, -1.), (4.9, -.1), (TOTAL, -.1)): kf(T, "location", (0, y, .8), t * FPS)
linear(); sc = bpy.context.scene; sc.render.fps = FPS; sc.frame_start = 0; sc.frame_end = int(TOTAL * FPS) - 1; bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath("mech_demo.blend")); print("SAVED", CUES)
