from eye_model import *
import json
from scipy.interpolate import PchipInterpolator
A=sys.argv[sys.argv.index("--")+1:]; D_=os.path.dirname(os.path.abspath(__file__))+"/"; FPS=24
S=json.load(open(D_+"seg.json")); s=[a for a,b in S]; e=[b for a,b in S]
setup(720,1280,int(os.environ.get("SMP","8")))
DST=[o for o in sc.objects if o.type=='MESH' and o.parent is None and abs(o.location.y-DY)<.01]; DEV=[o for o in sc.objects if o.type=='MESH' and (o.parent in (DV,LB) or o in DST)]
def tl(*k): k=np.array(k,float); f=PchipInterpolator(k[:,0],k[:,1:]); return lambda t:f(min(max(t,k[0,0]),k[-1,0]))
END=e[7]+.5
# camera: time, x,y,z, target x,y,z, lens
CAMK=tl((0,2.2,-9.4,1.25, -.02,0,.66, 66),(s[1]-.2,1.7,-9.1,1.0, -.02,0,.62, 67),(e[1],.75,-7.4,.55, 0,-.4,.56, 80),(e[2],-.5,-7.3,.45, 0,-.4,.56, 80),(s[3]+.9,-.2,-7.5,.6, 0,-.4,.57, 79),
  (s[4]+.45,7.4,-12.4,4.5, .15,-2.9,1.25, 43),(e[4]-.5,5.0,-8.0,2.7, .15,-.55,.85, 52),(s[5]+.4,5.6,-9.0,3.0, .1,-1.0,.95, 50),(e[5]-.1,8.0,-12.6,4.6, .1,-2.95,1.2, 42),(s[6]+1.0,1.3,-9.3,1.0, 0,0,.66, 68),(e[6],.5,-9.2,.9, 0,0,.64, 69),(s[7]+.9,-.8,-9.2,.9, 0,0,.62, 68),(END,-1.1,-9.3,1.0, 0,0,.62, 66))
DX=tl((0,-9),(s[3]+1.2,-9),(s[4]+.35,0),(e[5],0),(s[6]+.75,-10),(END,-10))
XP=tl((0,0),(s[4]-.5,0),(s[4]+1.5,1),(e[5]-.5,1),(s[6]+.9,0),(END,0))
PUP=tl((0,.33),(s[2]-.2,.30),(s[2]+.1,.19),(e[2]-.5,.43),(s[3]+1.15,.43),(s[3]+2.0,.24),(e[3]+.6,.22),(s[4]+.8,.34),(s[6],.34),(END,.34))
SL=tl((0,0),(s[7]+.25,0),(s[7]+1.15,1),(END,1))
DIM=tl((0,1),(e[1],1),(s[2]+.7,.30),(s[3]+.5,.34),(s[4],.9),(s[4]+1,1),(END,1))
TF=s[3]+.42                                                          # flash moment in the macro
def burst(t,t0,d=.30): return 0. if t<t0-.04 else (min(1,(t-t0+.04)/.04) if t<t0 else math.exp(-(t-t0)/d))
def state(t):
    f=burst(t,.50,.22)+burst(t,TF,.25)+(.55*math.exp(-t/.16)); gl=1.0 if t<s[2]-.25 else max(0,1-(t-s[2]+.25)/.35)
    if t>=TF-.04: gl=max(gl,min(1,.15+burst(t,TF,.9)) if t<s[4]+.2 else 0)
    c=np.array([1,.025,.008]); g=gl*(.85+.9*min(1,f))
    w=E((t-s[6]-.85)/.5)*(1-E((t-e[6]-.0)/.35)); k=E((t-s[7]-.55)/.9)
    if t>e[5]: g=1.5*w+1.25*k; c=(np.array([1,.90,.74])*w+np.array([.62,1,.10])*k)/max(1e-6,w+k)
    return f,g,c,k
T0I=s[4]+.95; T1I=e[4]-1.15; T0O=s[5]+.25; T1O=e[5]-.9               # white light in, red light out
def pose(t):
    c=CAMK(t); camera(V(c[0:3]),V(c[3:6]),float(c[6]),5.6,V((0,-.8,0)) if XP(t)[0]<.02 else V((0,-1.6,0)).lerp(V((0,-.8,0)),0)); sc.camera.data.dof.aperture_fstop=5.6 if XP(t)[0]<.02 else 9
    dx=float(DX(t)[0]); DV.location=(dx,DY,0); [setattr(o,'hide_render',dx<-8.9) for o in DEV]; [setattr(o,'location',(dx,DY,0)) for o in DST]
    explode(float(XP(t)[0])); EY.rotation_euler=(math.pi/2,0,.05*math.sin(t*.7)*(1-float(XP(t)[0])))
    PARTS[3].rotation_euler=(0,0,0); PARTS[2].rotation_euler=(0,0,.5*float(XP(t)[0]))
    iris(float(PUP(t)[0]),float(SL(t)[0])); f,g,c,k=state(t); GS.default_value=g; GC.default_value=(*c,1); IRT.default_value=(1-.45*k,1+.5*k,1+.1*k,1)
    d=float(DIM(t)[0]); [setattr(o.data,"energy",en*d) for o,en in KE]; bg.inputs[1].default_value=d; FLS.data.energy=3900*f
    hit=burst(t,T0I+.03,.5); FPE.inputs[1].default_value=.5+26*hit
    u=(t-T0I)/(T1I-T0I); v=(t-T0O)/(T1O-T0O); fade=E((t-s[5]-.3)/.6); rays(RIN,fade*1.02,min(1,max(0,u))) if 0<u and fade<1 else rays(RIN,0,0); off=E((t-e[5]+.1)/.35); rays(ROUT,off,min(1,max(0,v))) if v>0 and off<1 else rays(ROUT,0,0)
    sp=E((u-.93)/.12)*(1-E((t-e[5]+.25)/.4)); SPE.inputs[1].default_value=7*sp; SP.hide_render=sp<.01; cg=E((v-.96)/.12)*(1-E((t-e[5]-.3)/.3)); CGE.inputs[1].default_value=6*cg
    GD.hide_render=g<.004
pose(0)
r=sc.render; r.use_motion_blur=True; r.motion_blur_shutter=.45
def rend(t,p,n):
    ob=PARTS+[EY,DV,*DST,sc.camera]
    for o in ob: o.animation_data_clear()
    h=.5/FPS
    for fr,x in((9,max(0,t-h)),(11,t+h)):
        pose(x)
        for o in ob: o.keyframe_insert("location",frame=fr); o.keyframe_insert("rotation_euler",frame=fr)
    pose(t); sc.frame_set(10); sc.cycles.seed=n; r.filepath=p; t0=time.time(); bpy.ops.render.render(write_still=True); print("T",round(t,2),round(time.time()-t0,1),flush=True)
bpy.context.preferences.edit.keyframe_new_interpolation_type="LINEAR"
if A[0]=="mask":
    os.makedirs(D_+"mask",exist_ok=True); r.film_transparent=True; r.use_motion_blur=False; r.resolution_percentage=50; sc.cycles.samples=2; sc.cycles.use_denoising=False; sc.cycles.max_bounces=0; r.image_settings.file_format="PNG"; r.image_settings.color_mode="RGBA"; sc.camera.data.dof.use_dof=False; bpy.context.scene.objects["floor"].hide_render=True
    for f in range(int(A[1]),int(A[2]),int(A[3]) if len(A)>3 else 1):
        if os.path.exists(f"{D_}mask/m_{f:05d}.png"): continue
        pose(f/FPS); [setattr(o,"hide_render",True) for o in RIN+ROUT]; r.filepath=f"{D_}mask/m_{f:05d}.png"; bpy.ops.render.render(write_still=True)
elif A[0]=="test":
    os.makedirs(D_+"test",exist_ok=True); r.resolution_percentage=int(os.environ.get("PC","50")); [rend(float(a),f"{D_}test/t_{float(a):05.2f}.png",int(float(a)*FPS)) for a in A[1:]]
else:
    os.makedirs(D_+"frames",exist_ok=True)
    for f in range(int(A[1]),int(A[2])):
        p=f"{D_}frames/f_{f:05d}.png"
        if not os.path.exists(p): rend(f/FPS,p,f)
