import bpy
sc=bpy.context.scene; sc.render.resolution_percentage=45
for f in (15,280,770):
    for g in (1,0):
        sc.eevee.use_gtao=bool(g); sc.frame_set(f); sc.render.filepath=f"/home/claude/kretek/test/g{f:03d}{g}_0000.jpg"; bpy.ops.render.render(write_still=True)
