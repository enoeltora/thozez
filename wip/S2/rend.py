import bpy, sys, os, time, numpy as np
P="/home/claude/kaki/"; sys.path.insert(0,P); import dyn as D
a=sys.argv[sys.argv.index("--")+1:]; sc=bpy.context.scene; mode=a[0]; sc.render.resolution_percentage=int(a[1]); B=np.load(P+"body2.npz"); bv,bw=B["v"].astype(float),B["w"].astype(float); DT=np.load(P+"bites.npy")
class C:
    def __init__(s,n,N): s.me=bpy.data.objects[n].data; s.co=np.empty(len(s.me.vertices)*3,np.float32); s.me.vertices.foreach_get("co",s.co); s.iv=s.co.reshape(-1,3)[:(len(s.me.vertices)-2)//N].copy(); s.iv/=np.linalg.norm(s.iv,axis=1)[:,None]
    def put(s,p,r): w=p[:,None]+s.iv[None]*np.maximum(r,1e-5)[:,None,None]; s.co[:w.size]=w.astype(np.float32).ravel(); s.me.vertices.foreach_set("co",s.co); s.me.update()
bo=bpy.data.objects["body"].data; A=DT[DT[:,0]<2]; G=DT[DT[:,0]==2]; br,d0,d1=C("br",D.N),C("dots",len(A)),C("dotg",len(G))
def dots(T,t,k):
    p=np.zeros((len(T),3)); K=T[:,1]; m=K==0; p[m]=D.lbs(T[m,2:5],T[m,7:12],k); p[K==1]=D.footpt(T[K==1,2:5],k,-9.); p[K==2]=D.footpt(T[K==2,2:5],k,9.); h=K==3
    if h.any(): a_,o=D.headT(k); q=T[h,2:5]; c,s=np.cos(a_),np.sin(a_); p[h]=np.stack([q[:,0]*c-q[:,2]*s+o[0],q[:,1],q[:,0]*s+q[:,2]*c+o[1]],-1)
    g=np.where(T[:,0]==0,D.bitesit(t)(T[:,5]),np.where(T[:,0]==1,D.bitely(t)(T[:,5]),D.bitehd(t)(T[:,5]))); return p,T[:,6]*g*(1+.10*np.sin(t*6+T[:,5]*20))
def put(f):
    t=f/30; k=D.q(t); br.put(*D.scent(t)); bo.vertices.foreach_set("co",D.lbs(bv,bw,k).astype(np.float32).ravel()); bo.update(); d0.put(*dots(A,t,k)); d1.put(*dots(G,t,k))
if mode=="t": fr=[int(float(x)*30) for x in a[2:]]; out=P+"test/t_"
else: fr=range(int(a[2]),sc.frame_end+1,int(a[3])); out=P+"frames/f_"
for f in fr:
    p=f"{out}{f:04d}.jpg"
    if os.path.exists(p) and mode!="t": continue
    t0=time.time(); put(f); sc.frame_set(f); sc.render.filepath=p; bpy.ops.render.render(write_still=True); print("FR",f,round(time.time()-t0,1),flush=True)
