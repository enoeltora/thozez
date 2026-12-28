import bpy,sys,os
a=sys.argv[sys.argv.index("--")+1:]; sc=bpy.context.scene; sc.render.resolution_percentage=int(a[1]); out="/home/claude/look/"+("t2e/" if a[0]=="t" else "f3/"); os.makedirs(out,exist_ok=True)
for f in ([int(float(x)*30) for x in a[2:]] if a[0]=="t" else range(int(a[2]),sc.frame_end+1,int(a[3]))):
    p=f"{out}{f:04d}.jpg"
    if a[0]!="t" and os.path.exists(p): continue
    sc.frame_set(f); sc.render.filepath=p; bpy.ops.render.render(write_still=True); print("FR",f,flush=True)
