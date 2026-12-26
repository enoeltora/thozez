import bpy
sc=bpy.context.scene; sc.render.resolution_percentage=25; D=bpy.data.objects
for f in (264,357):
    sc.frame_set(f); print(f,D["buL" if 0 else "bubL"].matrix_world.to_scale(),D["bubL"].matrix_world.translation,D["fluL"].matrix_world.translation,D["capL"].matrix_world.translation,D["skinL"].matrix_world.translation,[k.value for k in D["fluL"].data.shape_keys.key_blocks],D["bubL"].hide_render)
    for n in (None,"capL","skinL","fluL"):
        if n: D[n].hide_viewport=True; D[n].scale=(0,0,0); D[n].location.z-=100
        sc.render.filepath=f"/home/claude/kretek/test/d{f}_{n}_0000.jpg"; bpy.ops.render.render(write_still=True)
