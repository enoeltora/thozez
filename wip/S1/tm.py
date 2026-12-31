import bpy,time,sys
sys.argv=["x","--","t","33"]; exec(open("/home/claude/ngiung/rend.py").read().split("for f in fr:")[0])
e=sc.eevee
def go(n,f=560):
    put(f); sc.frame_set(f); sc.render.filepath="/tmp/x.jpg"; bpy.ops.render.render(write_still=True); t0=time.time(); put(f+1); sc.frame_set(f+1); bpy.ops.render.render(write_still=True); print("TM",n,round(time.time()-t0,1),flush=True)
go("base")
for n in ("ice","red"): bpy.data.lights[n].use_shadow=False
go("1 shadow"); e.shadow_cascade_size="2048"; go("2048"); e.use_motion_blur=False; go("nomb"); bpy.data.objects["hair"].hide_render=True; bpy.data.objects["hair"].animation_data_clear(); go("nohair"); e.use_gtao=False; go("nogtao"); sc.render.resolution_percentage=60; go("60pct nogtao nohair nomb")
