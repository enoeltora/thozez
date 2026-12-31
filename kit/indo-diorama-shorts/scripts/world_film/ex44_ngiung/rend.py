import bpy, sys, os, time, numpy as np
P="/home/claude/ngiung/"; sys.path.insert(0,P); import dyn as D
a=sys.argv[sys.argv.index("--")+1:]; sc=bpy.context.scene; mode=a[0]; sc.render.resolution_percentage=int(a[1]); me=bpy.data.objects["br"].data; co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get("co",co); k=(len(me.vertices)-2)//D.N; iv=co.reshape(-1,3)[:k].copy()
def put(f): p,r=D.breath(f/30); w=p[:,None]+iv[None]*np.maximum(r,1e-5)[:,None,None]; co[:w.size]=w.astype(np.float32).ravel(); me.vertices.foreach_set("co",co); me.update()
if mode=="t": fr=[int(float(x)*30) for x in a[2:]]; out=P+"test/t_"
else: fr=range(int(a[2]),sc.frame_end+1,int(a[3])); out=P+"frames/f_"
for f in fr:
    p=f"{out}{f:04d}.jpg"
    if os.path.exists(p) and mode!="t": continue
    t0=time.time(); put(f); sc.frame_set(f); sc.render.filepath=p; bpy.ops.render.render(write_still=True); print("FR",f,round(time.time()-t0,1),flush=True)
