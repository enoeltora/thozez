import sys, os; exec(open(os.path.dirname(os.path.abspath(sys.argv[sys.argv.index("-P") + 1])) + "/engine.py").read())
th = -1.0
for f in range(int(TOTAL * FPS) + 1):
    t = f / FPS; w = 3.4 + 7.5 * minjerk((t - 3.6) / 1.6) ; th += w / FPS; pose(f, th); ph = (th % (2 * TAU)); fire = math.exp(-max(0, ph - .05) * 2.6) if .05 < ph < 2.4 else 0.; kf(FL, "energy", 200 * fire, f)
darkroom(); T = emp("tg", (0, -.5, 2.4)); c = camera(60, 4., T); colour_render(); fast()
path_cam(c, [(0, (1.7, -6.0, 3.6), (0, 0, 3.0), 60), (2.4, (-1.5, -6.9, 3.2), (0, 0, 2.6), 60), (4.4, (-3.6, -9.6, 3.9), (0, 0, 2.15), 60), (TOTAL, (-.6, -11.6, 4.3), (0, 0, 2.1), 60)], FPS, TOTAL)
linear(); sc = bpy.context.scene; sc.render.fps = FPS; sc.frame_start = 0; sc.frame_end = int(TOTAL * FPS) - 1; bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath("engine.blend")); print("SAVED")
