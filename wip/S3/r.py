import bpy,sys,os,time,numpy as np
sys.path.insert(0,"/home/claude/chip"); import dyn
a=sys.argv[sys.argv.index("--")+1:]; sc=bpy.context.scene; sc.render.resolution_percentage=int(a[1]); t=a[0]=="t"; os.makedirs("test",exist_ok=True); os.makedirs("frames",exist_ok=True)
sc.eevee.taa_render_samples=8
D=lambda n:bpy.data.objects[n].data; ICO=np.load("/home/claude/chip/ico.npy")
def put(m,e,r,v=None):
    if v is not None: m.vertices.foreach_set("co",v.astype(np.float32).ravel())
    m.attributes["e"].data.foreach_set("value",e.astype(np.float32)); m.attributes["r"].data.foreach_set("value",r.astype(np.float32)); m.update()
def go(n,f,x): v,e,r=f(x); put(D(n),e,r,v)
def upd(x):
    go("drop",dyn.drop,x); v,e,r=dyn.sparks(x,ICO); put(D("sparks"),e,r,v)
    if 12.4<x<24.2: go("rays",dyn.rays,x)
    if 14.3<x<22.6: go("light",dyn.light,x)
    if 14.3<x<19.6: e,r=dyn.dies(x); put(D("dies"),e,r)
    if 17.9<x<21.5: go("waves",dyn.waves,x)
for f in ([int(round(float(x)*30)) for x in a[2:]] if t else range(int(a[2]),sc.frame_end+1,int(a[3]))):
    p=os.path.abspath(f"test/t_{f:04d}.jpg" if t else f"frames/f_{f:04d}.jpg")
    if not t and os.path.exists(p): continue
    t0=time.time(); upd(f/30); sc.frame_set(f); sc.render.filepath=p; bpy.ops.render.render(write_still=True); print("FR",f,round(time.time()-t0,1),flush=True)
