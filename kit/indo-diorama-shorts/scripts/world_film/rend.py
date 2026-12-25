import bpy, sys, os, time
a = sys.argv[sys.argv.index("--") + 1:]; sc = bpy.context.scene; mode = a[0]; pct = int(a[1]); sc.render.resolution_percentage = pct; sc.eevee.taa_render_samples = 11
if mode == "t": fr = [int(float(x) * 30) for x in a[2:]]; out = "/home/claude/diam/test7/t_"
else: s, st = int(a[2]), int(a[3]); fr = range(s, sc.frame_end + 1, st); out = "/home/claude/diam/frames4/f_"
for f in fr:
    p = f"{out}{f:04d}.jpg"
    if os.path.exists(p) and mode != "t": continue
    t0 = time.time(); sc.frame_set(f); sc.render.filepath = p; bpy.ops.render.render(write_still=True); print("FR", f, round(time.time() - t0, 1), flush=True)
