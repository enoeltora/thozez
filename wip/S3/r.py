import bpy,sys,os,time,numpy as np
sys.path.insert(0,"/home/claude/mata"); import shade
a=sys.argv[sys.argv.index("--")+1:]; sc=bpy.context.scene; sc.render.resolution_percentage=int(a[1]); t=a[0]=="t"; os.makedirs("test",exist_ok=True); os.makedirs("frames",exist_ok=True)
SH=bpy.data.objects["SHADOW"].data; CU=bpy.data.objects["CURTAIN"].data
def upd(x):
    s,c=[],[]
    for p,q,n,w in shade.proj(x): s.append(np.stack([q-n*w[:,None],q+n*w[:,None]],1).reshape(-1,3)); c.append(np.stack([p,q],1).reshape(-1,3)-np.array([.9,0,0]))
    for m,v in ((SH,s),(CU,c)): m.vertices.foreach_set("co",np.concatenate(v).astype(np.float32).ravel()); m.update()
for f in ([int(float(x)*30) for x in a[2:]] if t else range(int(a[2]),sc.frame_end+1,int(a[3]))):
    p=os.path.abspath(f"test/t_{f:04d}.jpg" if t else f"frames/f_{f:04d}.jpg")
    if not t and os.path.exists(p): continue
    t0=time.time(); upd(f/30); sc.frame_set(f); sc.render.filepath=p; bpy.ops.render.render(write_still=True); print("FR",f,round(time.time()-t0,1),flush=True)
