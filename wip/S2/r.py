import bpy,sys,os,time,numpy as np
sys.path.insert(0,"/home/claude/mot"); import dyn
a=sys.argv[sys.argv.index("--")+1:]; sc=bpy.context.scene; sc.render.resolution_percentage=int(a[1]); t=a[0]=="t"; os.makedirs("test",exist_ok=True); os.makedirs("frames",exist_ok=True); sc.eevee.taa_render_samples=8; sc.camera.data.dof.use_dof=False
D=lambda n:bpy.data.objects[n].data; ICO=np.load("/home/claude/mot/ico.npy")
def upd(x):
    m=D("gas"); v,e,r=dyn.gas(x,ICO); m.vertices.foreach_set("co",v.astype(np.float32).ravel()); m.attributes["e"].data.foreach_set("value",e.astype(np.float32)); m.attributes["r"].data.foreach_set("value",r.astype(np.float32)); m.update()
    if 13.3<x<25.7: m=D("chain"); m.vertices.foreach_set("co",dyn.chain(x).astype(np.float32).ravel()); m.update()
for f in ([int(round(float(x)*30)) for x in a[2:]] if t else range(int(a[2]),sc.frame_end+1,int(a[3]))):
    p=os.path.abspath(f"test/t_{f:04d}.jpg" if t else f"frames/f_{f:04d}.jpg")
    if not t and os.path.exists(p): continue
    t0=time.time(); upd(f/30); sc.frame_set(f); sc.render.filepath=p; bpy.ops.render.render(write_still=True); print("FR",f,round(time.time()-t0,1),flush=True)
