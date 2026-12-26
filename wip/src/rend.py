import bpy,sys,os,time
a=sys.argv[sys.argv.index("--")+1:]; sc=bpy.context.scene; mode=a[0]; sc.render.resolution_percentage=int(a[1]); sc.eevee.taa_render_samples=11
B="/home/claude/kretek/"; os.makedirs(B+"test",exist_ok=True); os.makedirs(B+"frames",exist_ok=True)
if mode=="t": fr=[int(float(x)*30) for x in a[2:]]; out=B+"test/t_"
else: s,st=int(a[2]),int(a[3]); fr=range(s,sc.frame_end+1,st); out=B+"frames/f_"
for f in fr:
    p=f"{out}{f:04d}.jpg"
    if os.path.exists(p) and mode!="t": continue
    t0=time.time(); sc.frame_set(f); sc.render.filepath=p if mode=="t" else p+".tmp.jpg"; bpy.ops.render.render(write_still=True)
    if mode!="t": os.rename(p+".tmp.jpg",p)
    print("FR",f,round(time.time()-t0,1),flush=True)
