from ear_model import *
A=sys.argv[sys.argv.index("--")+1:]; D_=os.path.dirname(os.path.abspath(__file__))+"/"; FPS=24; TOTAL=5.0
setup(720,1280,int(os.environ.get("SMP","8")))
def pose(t):
    k=E((t-.85)/1.9); explode(k,t); EB.rotation_euler=(math.radians(-26)+.04*math.sin(t*.6),math.radians(46-3*t*.6),math.radians(7*t-6)); u=E((t-.35)/2.5); lo=V((1.0,-9.0,1.5)).lerp(V((-.9,-14.6,2.3)),u); camera(lo,V((.10,0,.62)).lerp(V((-.10,0,1.50)),u),62,5.6,V((0,-.7,0)))
pose(0)
r=sc.render; r.use_motion_blur=True; r.motion_blur_shutter=.45
def rend(t,p,n):
    ob=PARTS+[EB,sc.camera]
    for o in ob: o.animation_data_clear()
    h=.5/FPS
    for fr,x in((9,max(0,t-h)),(11,t+h)):
        pose(x)
        for o in ob: o.keyframe_insert("location",frame=fr); o.keyframe_insert("rotation_euler",frame=fr)
    pose(t); sc.frame_set(10); sc.cycles.seed=n; r.filepath=p; t0=time.time(); bpy.ops.render.render(write_still=True); print("T",t,round(time.time()-t0,1),flush=True)
bpy.context.preferences.edit.keyframe_new_interpolation_type="LINEAR"
if A[0]=="mask":                                                 # quick silhouette of the object, so text can pass BEHIND it (about 1 s a frame)
    os.makedirs(D_+"mask",exist_ok=True); r.film_transparent=True; r.use_motion_blur=False; r.resolution_percentage=50; sc.cycles.samples=2; sc.cycles.use_denoising=False; sc.cycles.max_bounces=0; r.image_settings.file_format="PNG"; r.image_settings.color_mode="RGBA"; sc.camera.data.dof.use_dof=False; n=int(A[1])
    for f in range(n): pose(f/FPS); r.filepath=f"{D_}mask/m_{f:05d}.png"; bpy.ops.render.render(write_still=True)
    print("T mask",n)
elif A[0]=="test":
    os.makedirs(D_+"test2",exist_ok=True); [rend(float(a),f"{D_}test2/t_{float(a):05.2f}.png",int(float(a)*FPS)) for a in A[1:]]
else:
    os.makedirs(D_+"frames",exist_ok=True)
    for f in range(int(A[1]),int(A[2])):
        p=f"{D_}frames/f_{f:05d}.png"
        if not os.path.exists(p): rend(f/FPS,p,f)
