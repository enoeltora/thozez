import bpy,sys,os,time,numpy as np
B="/home/claude/gps/"; sys.path.insert(0,B); import dyn
a=sys.argv[sys.argv.index("--")+1:]; sc=bpy.context.scene; sc.render.resolution_percentage=int(a[1]); t=a[0]=="t"; os.makedirs("test",exist_ok=True); os.makedirs("frames",exist_ok=True); sc.eevee.taa_render_samples=8
D=lambda n:bpy.data.objects[n].data; ICO=np.load(B+"ico.npy")
def put(n,v,e,r):
    m=D(n); m.vertices.foreach_set("co",v.astype(np.float32).ravel()); m.attributes["e"].data.foreach_set("value",np.broadcast_to(e,len(v)).astype(np.float32)); m.attributes["r"].data.foreach_set("value",np.broadcast_to(r,len(v)).astype(np.float32)); m.update()
def upd(x):
    if 3.5<x<24:
        put("grav",*dyn.grav(x,ICO)); p,q=dyn.wedge(x,"S"); put("wedS",dyn.fan(p,q+1e-4,.07,.52),1.5,0); p,q=dyn.wedge(x,"P") if dyn.E0<x<10 else (0,0); put("wedP",dyn.fan(p,q+1e-4,.07,.52),1.5,0)
for f in ([int(round(float(x)*30)) for x in a[2:]] if t else range(int(a[2]),sc.frame_end+1,int(a[3]))):
    p=os.path.abspath(f"test/t_{f:04d}.jpg" if t else f"frames/f_{f:04d}.jpg")
    if not t and os.path.exists(p): continue
    t0=time.time(); upd(f/30); sc.frame_set(f); sc.render.filepath=p; bpy.ops.render.render(write_still=True); print("FR",f,round(time.time()-t0,1),flush=True)
