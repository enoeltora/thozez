import bpy,time
sc=bpy.context.scene; sc.render.filepath="/home/claude/kretek/test/b.jpg"
for p,mb,n,g in ((67,1,11,1),(67,0,11,1),(67,1,11,0),(60,1,9,1)):
    sc.render.resolution_percentage=p; sc.eevee.use_motion_blur=bool(mb); sc.eevee.taa_render_samples=n; sc.eevee.use_gtao=bool(g)
    for f in (300,301): t=time.time(); sc.frame_set(f); bpy.ops.render.render(write_still=True); d=time.time()-t
    print("BB",p,mb,n,g,round(d,1),flush=True)
