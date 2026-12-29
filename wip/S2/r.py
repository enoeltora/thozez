import bpy,sys,os,time,numpy as np
sys.path.insert(0,"/home/claude/hp"); import dyn
a=sys.argv[sys.argv.index("--")+1:]; sc=bpy.context.scene; sc.render.resolution_percentage=int(a[1]); t=a[0]=="t"; os.makedirs("test",exist_ok=True); os.makedirs("frames",exist_ok=True)
sc.eevee.taa_render_samples=8
Z=np.load("/home/claude/hp/wires.npz"); UT=np.load("/home/claude/hp/trail.npy"); D=lambda n:bpy.data.objects[n].data
def put(m,e,r,v=None):
    if v is not None: m.vertices.foreach_set("co",v.astype(np.float32).ravel())
    m.attributes["e"].data.foreach_set("value",e.astype(np.float32)); m.attributes["r"].data.foreach_set("value",r.astype(np.float32)); m.update()
def upd(x):
    if 6.9<x<15.1: v,e,r=dyn.arcs(x); put(D("arcs"),e,r,v)
    if 14.3<x<21.8: v,e,r=dyn.pillars(x); put(D("pil"),e,r,v)
    put(D("wires"),*dyn.wires(x,Z["k"],Z["i"],Z["s"])); e=dyn.trail(x,UT[0]); w=np.clip(e*1.5,0,1); put(D("trail"),e,np.zeros_like(e),np.stack([UT[1]+UT[3]*w,UT[2]+UT[4]*w,.042-.06*(w<=.01)],1))
for f in ([int(round(float(x)*30)) for x in a[2:]] if t else range(int(a[2]),sc.frame_end+1,int(a[3]))):
    p=os.path.abspath(f"test/t_{f:04d}.jpg" if t else f"frames/f_{f:04d}.jpg")
    if not t and os.path.exists(p): continue
    t0=time.time(); upd(f/30); sc.frame_set(f); sc.render.filepath=p; bpy.ops.render.render(write_still=True); print("FR",f,round(time.time()-t0,1),flush=True)
