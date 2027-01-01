import bpy,sys,os,time,numpy as np
sys.path.insert(0,"/home/claude/kedut"); import dyn
a=sys.argv[sys.argv.index("--")+1:]; sc=bpy.context.scene; sc.render.resolution_percentage=int(a[1]); t=a[0]=="t"; os.makedirs("test",exist_ok=True); os.makedirs("frames",exist_ok=True)
e_=sc.eevee; e_.use_motion_blur=False; e_.use_soft_shadows=False; e_.use_ssr=False
Z=np.load("geo.npz"); D=bpy.data.objects; HU,HK,HV=Z["hu"],Z["hk"],Z["hv"]; ONE=(HK==1),(HK==2)
def put(n,x,z,d): m=D[n].data; m.vertices.foreach_set("co",np.stack([x,-d,z],1).astype(np.float32).ravel()); m.update()
def upd(t):
    x,z,d,_=dyn.skin(Z["su"],Z["ss"],t); put("SKIN",x,z,d)
    if 2.2<t<15.1: put("MUS",*dyn.musc(Z["mu"],Z["ms"],Z["rel"],t))
    c=HV.copy(); b=min(1,dyn.blink(t)+dyn.droop(t)*(1-dyn.blink(t))-.012*dyn.gaze(t)[1]); k=HK>0; rx,rz,rd,_=dyn.skin(HU[k],np.full(k.sum(),.004),t); v=HV[k]; an=np.where(HK[k]==1,np.radians(58)*b,-np.radians(6)*b+np.radians(9)*dyn.q(t)*np.exp(-((HU[k]-dyn.U0)/.085)**2)); y=v[:,1]*np.cos(an)-v[:,2]*np.sin(an)*1.; zz=v[:,1]*np.sin(an)+v[:,2]*np.cos(an); c[k]=np.stack([rx+v[:,0],-rd+y+.01,rz+zz],1); m=D["HAIR"].data; m.vertices.foreach_set("co",c.astype(np.float32).ravel()); m.update()
for f in ([round(float(x)*30) for x in a[2:]] if t else range(int(a[2]),sc.frame_end+1,int(a[3]))):
    p=os.path.abspath(f"test/t_{f:04d}.jpg" if t else f"frames/f_{f:04d}.jpg")
    if not t and os.path.exists(p): continue
    t0=time.time(); upd(f/30); sc.frame_set(f); sc.render.filepath=p; bpy.ops.render.render(write_still=True); print("FR",f,round(time.time()-t0,1),flush=True)
