import bpy,sys,os,time,numpy as np
B="/home/claude/face/"; sys.path.insert(0,B); import dyn
a=sys.argv[sys.argv.index("--")+1:]; sc=bpy.context.scene; t_=a[0]=="t"; os.makedirs("test",exist_ok=True); os.makedirs("frames",exist_ok=True)
Z=dyn.S(np.load(B+"dots.npz")); ICO=np.load(B+"ico.npy"); BB=np.array([[-16,-16,-9],[8,8,9]],float)
def put(n,v,e,r):
    m=bpy.data.objects[n].data; v=np.concatenate([v,BB]); k=len(v); f=lambda q:np.concatenate([np.broadcast_to(q,k-2),[0,0]]).astype(np.float32)
    m.vertices.foreach_set("co",v.astype(np.float32).ravel()); m.attributes["e"].data.foreach_set("value",f(e)); m.attributes["r"].data.foreach_set("value",f(r)); m.update()
def upd(t):
    ni=len(ICO); P,e,r,z=Z.dots(t); put("dots",(P[:,None]+ICO[None]*z[:,None,None]).reshape(-1,3),np.repeat(e,ni),np.repeat(r,ni))
    if 9.5<t<16.6:
        g,q,r,on=Z.ghost(t); put("ghost",(g[:,None]+ICO[None]*.0125*on).reshape(-1,3),.9,0.); put("link",dyn.prism(g,q,.0042*on+1e-5),.55,np.repeat(r,6))
    if 3<t<12 : p,q,w,e=Z.rays(t); put("rays",dyn.prism(p,q,w),np.repeat(e,6),1.)
    if 16.9<t<23.8:
        for n,f in (("saved",Z.saved),("scan",Z.scan)): p,q,w,e,r=f(t); put(n,dyn.prism(p,q,w),e,r)
if a[0]=="p":                                                              # the printed photo: same face, same light, no dots
    sc.frame_set(0); [setattr(o,"hide_render",True) for o in bpy.data.objects if o.name in ("dots","ghost","link","rays","saved","scan","card","cardb")]
    for o in bpy.data.objects:
        if o.name in ("dots","card","cardb"): o.animation_data_clear(); o.hide_render=True
    c=bpy.data.cameras.new("pc"); c.type="ORTHO"; c.ortho_scale=3.24; o=bpy.data.objects.new("pc",c); sc.collection.objects.link(o); o.location=(0,-9,.12); o.rotation_euler=(np.pi/2,0,0); sc.camera=o; sc.render.resolution_x,sc.render.resolution_y=940,1296; sc.render.resolution_percentage=100; sc.eevee.taa_render_samples=24; sc.render.filepath=B+"photo.jpg"; bpy.ops.render.render(write_still=True); sys.exit()
sc.render.resolution_percentage=int(a[1])
for f in ([int(round(float(x)*30)) for x in a[2:]] if t_ else range(int(a[2]),sc.frame_end+1,int(a[3]))):
    p=os.path.abspath(f"test/t_{f:04d}.jpg" if t_ else f"frames/f_{f:04d}.jpg")
    if not t_ and os.path.exists(p): continue
    t0=time.time(); upd(f/30); sc.frame_set(f); sc.render.filepath=p; bpy.ops.render.render(write_still=True); print("FR",f,round(time.time()-t0,1),flush=True)
