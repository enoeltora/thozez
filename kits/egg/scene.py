import sys; sys.path.insert(0,"/home/claude/egg")
from model import *
import json
from bpy_extras.object_utils import world_to_camera_view as w2c
A=sys.argv[sys.argv.index("--")+1:]; MODE=A[0]; D_="/home/claude/egg/"; FPS=24; TOTAL=24.0
WORDS=json.load(open(D_+"narration_words.json"))
def w_(k,i=0): return [w[1] for w in WORDS if w[0].lower().strip(".,?:'")==k][i]
X1=w_("touch")-.30; X2=w_("so")-.12; GLS=w_("inside")-.15; SLP=w_("slip")-.35; SQ=w_("squeezes")-.1; END=w_("it's")-.3
Z0=0.0
def world(t): return "ins" if X1<=t<X2 else "out"
INSO=kids(INS)+[o for o,_ in IL]; OUTO=kids(HAND)+kids(EGG)+kids(STAND)+AL+[TL]; BASE=sc.view_settings.exposure
def pose(t):
    w=world(t); [setattr(o,"hide_render",w!="ins") for o in INSO]; [setattr(o,"hide_render",w=="ins") for o in OUTO]
    dk=max(math.exp(-((t-X1)/.13)**2),math.exp(-((t-X2)/.13)**2)); sc.view_settings.exposure=BASE-9*dk+(.25 if w=="ins" else 0)
    if w=="ins":
        press=E((t-w_("egg",1)+.15)/1.3); D=-.12+.40*press+.02*math.sin((t-X1)*2.1)*press; s=.30*E((t-SLP)/1.9); setmem(D,-s*.55)
        vis=E((t-w_("dots")+.6)/.7)
        for q,l,y,z in DOTS:
            r2=y*y+z*z; out=.17*press*math.exp(-r2/.55); sl=s*(.45+.55*min(1,r2/.35))*math.exp(-r2/1.1); y1=y+y*out*1.6; z1=z+z*out*1.6-sl; h=float(hgt(np.float64(y1),np.float64(z1),D,-s*.55)); q.location=(h+.003,y1,z1); q.rotation_euler=(0,math.pi/2,0)
            v=V((0,y1-y,z1-z))*.95; L=v.length
            if L>.012 and vis>.01: l.hide_render=False; z_=v.normalized(); x_=V((1,0,0)); y_=z_.cross(x_); M=Matrix((x_,y_,z_)).transposed().to_4x4(); M=Matrix.Translation((h+.03,y1,z1))@M@Matrix.Diagonal((1,1.5,L*vis,1)); l.matrix_local=M
            else: l.hide_render=True
        return
    # the grip: open -> closed -> lift; a small slip; a small squeeze; back down on the stand and open
    cl=E((t+.55)/1.15); lift=1.15*E((t-.65)/1.7); dn=E((t-END-.2)/1.9); op=E((t-END-2.2)/1.2)*.55
    slip=.15*E((t-X2+.05)/(SQ-X2+.25)); sq=E((t-SQ)/.45); lift*=1-dn
    if t<X1: slip=0
    d=.42*(1-cl)-.035*sq*(1-op/.55)+op*.42
    hz=lift; EGG.location=(0,0,hz-slip*(1-dn)); HAND.location=(0,0,hz+0*slip); grip(d,EGG.location.z-HAND.location.z)
    if op>0: HAND.location.z=hz+.0
    g=.95*E((t-GLS)/.9)*(1-E((t-X2+.3)/.1)) if t<X2 else 0; SHM.node_tree.nodes["GL"].inputs[0].default_value=g; TL.data.energy=55*g; TL.location=(3.6,-4.4,1.6+hz-1.15)
    for m,e in zip(LEDM,(9,7,11)): estr(m,.2+e*E((t-w_("colored")+.15)/.5)*(1 if t<X2 else .35))
def H_(x,y,z): return V((x,y,z+1.15))
ca,sa=math.cos(math.radians(-34)),math.sin(math.radians(-34))
def T_(r,s,z): return V((r*ca-s*sa,r*sa+s*ca,z+1.15))      # radial, sideways, up at finger 0
SHOTS=[(0,V((-5.6,-12.8,2.6)),V((-2.8,-11.4,2.4)),V((0,0,2.0)),V((0,0,2.2)),50,4.,V((0,-.9,.6))),
 (GLS-.35,T_(2.5,-5.0,1.0),T_(2.7,-4.2,.8),T_(1.35,0,.10),T_(1.6,0,.02),50,3.2,T_(1.5,-.5,0)),
 (w_("tiny")-.35,T_(.2,-3.4,.7),T_(.35,-2.5,.45),T_(1.95,0,.0),T_(2.0,0,.0),50,3.2,T_(1.9,-.1,0)),
 (X1,V((3.7,80.25,.18)),V((3.2,80.0,0)),V((0,80,0)),V((0,80,-.05)),50,5.,V((.1,80,0))),
 (SLP-.3,V((3.2,80,0)),V((2.7,79.72,.22)),V((0,80,-.05)),V((0,80,-.16)),50,5.,V((.1,80,0))),
 (X2,V((-1.6,-7.4,1.9)),V((-1.0,-6.4,1.6)),V((0,0,1.15)),V((0,0,1.10)),50,3.4,V((0,-.9,1.1))),
 (w_("never")-.4,V((1.8,-8.6,2.4)),V((3.4,-9.6,2.6)),V((0,0,1.4)),V((0,0,1.5)),50,4.,V((0,-.9,1.1))),
 (END,V((2.2,-11.4,2.6)),V((-5.6,-12.8,2.6)),V((0,0,1.3)),V((0,0,1.9)),50,4.,V((0,-.9,.6)))]
TR=[0,1.4,1.2,0,.9,0,1.5,1.7]
def pa(i,t): s=SHOTS[i]; t1=SHOTS[i+1][0] if i+1<len(SHOTS) else TOTAL; u=min(1,max(0,(t-s[0])/(t1-s[0]))); u=.7*u+.3*u*u*(3-2*u); return s[1].lerp(s[2],u),s[3].lerp(s[4],u),s[5],s[6],s[7]
def shot(t):
    i=max(k for k in range(len(SHOTS)) if SHOTS[k][0]<=t); c,g,l,f,fo=pa(i,t); T=TR[i]
    if T and t<SHOTS[i][0]+T: w=E((t-SHOTS[i][0])/T); q=pa(i-1,SHOTS[i][0]-1e-3); c=q[0].lerp(c,w); g=q[1].lerp(g,w); l=q[2]+(l-q[2])*w; f=q[3]+(f-q[3])*w; fo=q[4].lerp(fo,w)
    return c,g,l,f,fo
def cam(t): c,g,l,f,fo=shot(t); camera(c,g,l,f,fo)
MOV=[EGG,HAND]+[x for F in FING for x in (F[1],F[3][0][0],F[3][1][0])]
def key(fr,ob):
    for o in ob+[sc.camera]: o.keyframe_insert("location",frame=fr); o.keyframe_insert("rotation_euler",frame=fr)
    sc.camera.data.dof.keyframe_insert("focus_distance",frame=fr)
r=sc.render; r.use_motion_blur=True; r.motion_blur_shutter=.45; bpy.context.preferences.edit.keyframe_new_interpolation_type="LINEAR"
def anchors(t):
    pose(t); cam(t); bpy.context.view_layer.update()
    def Q_(v): q=w2c(sc,sc.camera,V(v)); return [round(q.x*1080,1),round((1-q.y)*1920,1)]
    m=FING[0][1].matrix_world; return {"gel":Q_(m@V((1.18,-.45,-.25))),"cam":Q_(m@V((1.95,-.12,.05))),"led":Q_(m@V((1.47,-.2,.585))),"dot":Q_(V((.1,79.72,.54)))}
def rend(t,p,n):
    for o in MOV+[sc.camera]: o.animation_data_clear()
    sc.camera.data.animation_data_clear(); h=.5/FPS; ob=[] if world(t)=="ins" else MOV; t0,t1=max(0,t-h),min(TOTAL,t+h)
    if world(t0)!=world(t): t0=t
    if world(t1)!=world(t): t1=t-1e-3
    for fr,x in((9,t0),(11,t1)): pose(x); cam(x); key(fr,ob)
    pose(t); sc.frame_set(10); sc.cycles.seed=n; sc.render.filepath=p; bpy.ops.render.render(write_still=True)
if MODE=="test":
    for a in A[1:]: t=float(a); t0=time.time(); f=int(t*FPS); rend(t,f"{D_}test/t_{t:05.2f}.png",f); json.dump({"v":(0,0),"p":anchors(t)},open(f"{D_}anch/a_{f:05d}.json","w")); print("T",t,round(time.time()-t0,1),flush=True)
else:
    for fi in range(int(A[1]),int(A[2])):
        p=f"{D_}frames/f_{fi:05d}.png"
        if os.path.exists(p): continue
        t=fi/FPS; rend(t,p,fi); json.dump({"v":(0,0),"p":anchors(t)},open(f"{D_}anch/a_{fi:05d}.json","w"))
