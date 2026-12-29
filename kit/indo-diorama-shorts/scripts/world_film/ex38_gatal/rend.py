import bpy, sys, os, time, numpy as np
P="/home/claude/gatal/"; sys.path.insert(0,P); import dots as D
a=sys.argv[sys.argv.index("--")+1:]; sc=bpy.context.scene; mode=a[0]; sc.render.resolution_percentage=int(a[1]); M={}
for n,N in (("sal",D.NS),("his",D.NH),("pla",D.NP),("rbc",D.NB)):
    me=bpy.data.objects[n].data; co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get("co",co); k=(len(me.vertices)-2)//N; M[n]=(me,co,co.reshape(-1,3)[:k].copy())
def put(f):
    t=f/30
    for n,fn in (("sal",D.sal),("his",D.his),("pla",D.pla)):
        me,co,iv=M[n]; p,r=fn(t); w=p[:,None]+iv[None]*np.maximum(r,1e-5)[:,None,None]; co[:w.size]=w.astype(np.float32).ravel(); me.vertices.foreach_set("co",co); me.update()
    me,co,iv=M["rbc"]; p,e=D.rbc(t); c,s=np.cos(e),np.sin(e); o=np.zeros(len(p)); l=o+1; X=np.stack([l,o,o,o,c[:,0],-s[:,0],o,s[:,0],c[:,0]],1).reshape(-1,3,3); Y=np.stack([c[:,1],o,s[:,1],o,l,o,-s[:,1],o,c[:,1]],1).reshape(-1,3,3)
    w=p[:,None]+np.einsum("nij,kj->nki",Y@X,iv); co[:w.size]=w.astype(np.float32).ravel(); me.vertices.foreach_set("co",co); me.update()
if mode=="t": fr=[int(float(x)*30) for x in a[2:]]; out=P+"test/t_"
else: fr=range(int(a[2]),sc.frame_end+1,int(a[3])); out=P+"frames/f_"
for f in fr:
    p=f"{out}{f:04d}.jpg"
    if os.path.exists(p) and mode!="t": continue
    t0=time.time(); put(f); sc.frame_set(f); sc.render.filepath=p; bpy.ops.render.render(write_still=True); print("FR",f,round(time.time()-t0,1),flush=True)
