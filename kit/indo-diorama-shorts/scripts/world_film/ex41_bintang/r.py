import bpy,sys,os,time,numpy as np
sys.path.insert(0,"/home/claude/bintang"); import shade
a=sys.argv[sys.argv.index("--")+1:]; sc=bpy.context.scene; sc.render.resolution_percentage=int(a[1]); t=a[0]=="t"; os.makedirs("test",exist_ok=True); os.makedirs("frames",exist_ok=True)
CE=bpy.data.objects["CELLS"].data; BE=bpy.data.objects["BEADS"].data; Z=np.load("cells.npz"); CV,CO=Z["v"],Z["o"]; IV=np.load("ico.npy"); NI=len(IV)
def put(m,co,e,r):
    m.vertices.foreach_set("co",co.astype(np.float32).ravel()); m.attributes["e"].data.foreach_set("value",e.astype(np.float32)); m.attributes["r"].data.foreach_set("value",r.astype(np.float32)); m.update()
def upd(t):
    e,r=shade.act(t); put(CE,shade.cellpos(CV,CO,t),e[CO],r[CO]); p,s,q=shade.beads(t); s=np.maximum(s,1e-5); p[0]=(-8,0,-5); p[1]=(12,1,9); s[:2]=1e-5; put(BE,(p[:,None]+IV[None]*s[:,None,None]).reshape(-1,3),np.ones(len(p)*NI),np.repeat(q,NI))
for f in ([int(float(x)*30) for x in a[2:]] if t else range(int(a[2]),sc.frame_end+1,int(a[3]))):
    p=os.path.abspath(f"test/t_{f:04d}.jpg" if t else f"frames/f_{f:04d}.jpg")
    if not t and os.path.exists(p): continue
    t0=time.time(); upd(f/30); sc.frame_set(f); sc.render.filepath=p; bpy.ops.render.render(write_still=True); print("FR",f,round(time.time()-t0,1),flush=True)
