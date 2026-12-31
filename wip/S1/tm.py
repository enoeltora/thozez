import bpy,time,sys
sys.argv=["x","--","t","60"]; exec(open("/home/claude/ngiung/rend.py").read().split("for f in fr:")[0])
e=sc.eevee
def go(n,f=10):
    sc.render.filepath="/tmp/x.jpg"
    if n=="base": put(f); sc.frame_set(f); bpy.ops.render.render(write_still=True)
    t0=time.time(); put(f+1); sc.frame_set(f+1); t1=time.time(); bpy.ops.render.render(write_still=True); print("TM",n,round(t1-t0,1),round(time.time()-t1,1),flush=True)
go("base"); go("again"); e.use_motion_blur=False; go("nomb"); e.use_gtao=False; go("nogtao"); e.use_bloom=False; go("nobloom"); e.taa_render_samples=4; go("4s"); sc.render.resolution_percentage=50; go("50%"); e.use_soft_shadows=False; go("hardsh")
bpy.data.objects["hair"].animation_data_clear(); bpy.data.objects["hair"].hide_render=True; go("nohair")
for m in ("skn",):
    t=bpy.data.materials[m].node_tree; b=t.nodes["Principled BSDF"]; [t.links.remove(l) for l in list(b.inputs["Normal"].links)]
go("nobump")
