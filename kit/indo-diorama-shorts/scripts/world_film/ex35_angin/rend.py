import bpy, sys, os, time, numpy as np
a=sys.argv[sys.argv.index("--")+1:]; sc=bpy.context.scene; mode=a[0]; sc.render.resolution_percentage=int(a[1]); P="/home/claude/angin/"
Z=np.load(P+"air.npz"); AP,AV,AR=Z["pos"],Z["vel"].astype(np.float32),Z["rad"]; me=bpy.data.objects["air"].data; N=AP.shape[1]; co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get("co",co); n=(len(me.vertices)-2)//N; IV=co.reshape(-1,3)[:n].copy(); sp=np.zeros(len(me.vertices),np.float32)
def air(f):
    v=AV[f]; s=np.linalg.norm(v,axis=1); d=v/(s[:,None]+1e-6); st=np.minimum(s,4.)*1.6; r=np.maximum(AR[f],1e-5); q=IV[None]+(IV@d.T).T[...,None]*d[:,None,:]*st[:,None,None]; w=AP[f][:,None]+q*r[:,None,None]*(1-.25*np.minimum(st,2)/2)[:,None,None]
    co[:w.size]=w.astype(np.float32).ravel(); me.vertices.foreach_set("co",co); sp[:-2]=np.repeat(np.clip((s-.08)/1.0,0,1),n); me.attributes["spd"].data.foreach_set("value",sp); me.update()
if mode=="t": fr=[int(float(x)*30) for x in a[2:]]; out=P+"test/t_"
else: fr=range(int(a[2]),sc.frame_end+1,int(a[3])); out=P+"frames/f_"
for f in fr:
    p=f"{out}{f:04d}.jpg"
    if os.path.exists(p) and mode!="t": continue
    t0=time.time(); air(f); sc.frame_set(f); sc.render.filepath=p; bpy.ops.render.render(write_still=True); print("FR",f,round(time.time()-t0,1),flush=True)
