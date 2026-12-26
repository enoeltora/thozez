import bpy, sys, os, time, numpy as np
sys.path.insert(0,"/home/claude/tepuk"); import scent
a=sys.argv[sys.argv.index("--")+1:]; sc=bpy.context.scene; mode=a[0]; pct=int(a[1]); sc.render.resolution_percentage=pct; sc.eevee.taa_render_samples=11
me=bpy.data.objects["scent"].data; n=len(me.vertices)//scent.N; co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get("co",co); IV=co.reshape(-1,3)[:n].copy()/1.; RD=.022+.034*scent.U[:,6]**2
def cloud(t):
    p,r=scent.pos(t); v=(p[:,None,:]+IV[None]*(RD*np.maximum(r,.001))[:,None,None]).astype(np.float32); co[:v.size]=v.ravel(); me.vertices.foreach_set("co",co); me.update()
if mode=="t": fr=[int(float(x)*30) for x in a[2:]]; out="/home/claude/tepuk/test/t_"
else: s,st=int(a[2]),int(a[3]); fr=range(s,sc.frame_end+1,st); out="/home/claude/tepuk/frames/f_"
for f in fr:
    p=f"{out}{f:04d}.jpg"
    if os.path.exists(p) and mode!="t": continue
    t0=time.time(); cloud(f/30); sc.frame_set(f); sc.render.filepath=p; bpy.ops.render.render(write_still=True); print("FR",f,round(time.time()-t0,1),flush=True)
