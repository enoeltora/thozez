import bpy, sys, os, time
a=sys.argv[sys.argv.index("--")+1:]; sc=bpy.context.scene; mode=a[0]; sc.render.resolution_percentage=int(a[1]); P="/home/claude/uang/"
if mode=="t": fr=[int(float(x)*30) for x in a[2:]]; out=P+"test/t_"
else: fr=range(int(a[2]),sc.frame_end+1,int(a[3])); out=P+"frames/f_"
for f in fr:
    p=f"{out}{f:04d}.jpg"
    if os.path.exists(p) and mode!="t": continue
    t0=time.time(); sc.frame_set(f); sc.render.filepath=p; bpy.ops.render.render(write_still=True); print("FR",f,round(time.time()-t0,1),flush=True)
