import sys; sys.path.insert(0,"/home/claude/cam")
from model import *
import json
from bpy_extras.object_utils import world_to_camera_view as w2c
A=sys.argv[sys.argv.index("--")+1:]; MODE=A[0]; D_="/home/claude/cam/"; FPS=24; TOTAL=24.5
WORDS=json.load(open(D_+"narration_words.json"))
def w_(k,i=0): return [w[1] for w in WORDS if w[0].lower().strip(".,?:'")==k][i]
OPN=1.0; CNO=w_("tiny")-.35; CURR=w_("current")-.05; LFT=w_("lifts")-.25; SHK=w_("shakes")-.55; SNS=w_("sensor")-.1; PSH=w_("push")-.15; END=w_("many")-.3; RAT=w_("shake",0)-.1
ALLK=kids(PHO); CANK=kids(CAN)
def shake(t):   # the hand: smooth wobble of the whole module
    a=E((t-SHK)/.6)*(1-E((t-w_("sharp")-.6)/1.6)); return a*Vector((.17*math.sin(t*9.1)+.07*math.sin(t*15.7+1),.10*math.sin(t*7.3+2)+.04*math.sin(t*13+.4),0))
def rattle(t):
    a=E((t-RAT-.5)/.4)*(1-E((t-w_("rattle")-1.9)/.9)); return a*math.sin(t*13),a
def pose(t):
    po=min(1,max(0,(t-OPN)/1.6)); back=min(1,max(0,(t-END-.35)/1.7)); q_=po*(1-back); up=2.6*E(q_/.38); sl=27*E((q_-.22)/.78)
    PHO.location=(2.4,-3.2+sl,1.2+up); PHO.rotation_euler=(0,0,0); hide=q_>.999
    for o in ALLK: o.hide_render=hide
    c=E((t-CNO)/1.1)*(1-E((t-END+.55)/1.1)); CAN.location=(0,0,5.2*c); [setattr(o,"hide_render",c>.985) for o in CANK]
    s=shake(t); r_,ra=rattle(t); rot=ra*math.radians(5)*math.sin(t*6.5)
    MOD.location=s; M=Matrix.Rotation(rot,4,'Y'); 
    MOD.rotation_euler=(0,rot,0)
    if t>END: PHO.matrix_world=M@Matrix.Translation((2.4,-3.2+sl,1.2+up))
    comp=E((t-PSH)/1.1)                                       # how much the lens answers
    f=.24*(E((t-LFT)/.8)-E((t-w_("focuses")-.75)/.8)*.55); f+=.05*math.sin(t*2.2)*E(t/1)*(1-E((t-CURR)/.5))
    f*=1-E((t-END)/1.2)
    d=-s*comp+Vector((.10*r_,.03*r_,0)); d.x=max(-.24,min(.24,d.x)); d.y=max(-.24,min(.24,d.y)); LENS.location=(d.x,d.y,f); set_springs(d.x,d.y,f)
    cu=E((t-CURR)/.5)*(1-E((t-w_("when")+.1)/.8)); cu=max(cu,E((t-PSH)/.4)*(1-E((t-w_("sharp"))/1.5))); bset(CGM,1.1*cu*(.85+.15*math.sin(t*9))); [setattr(o,"hide_render",cu<.01) for o in CG]
    fl=E((t-w_("magnets",1)+.1)/.5)*(1-E((t-w_("faster"))/.8))+E((t-w_("coil"))/.5)*(1-E((t-w_("focuses")-.4)/.7)); bset(ARR,.75*fl)
    for i,o in enumerate(FL): o.hide_render=fl<.01
    gy=E((t-SNS)/.4)*(1-E((t-PSH-.5)/.8)); estr(GLED,.5+7*gy)
    for i,o in enumerate(WV): p=((t-SNS)*.75+i/3)%1; o.scale=(.45+1.5*p,.45+1.5*p,1); o.hide_render=gy*(1-p)<.02
    bset(WAV,.9*gy)
    [setattr(o,"hide_render",True) for o in WV if gy<.02]; estr(FLM,.4)
Z=V((0,0,0))
SHOTS=[(0,V((-5.0,-14.6,16.0)),V((-3.2,-10.5,13.0)),V((.9,.9,1)),V((.5,1.0,1)),50,4.,V((0,0,1.0))),
 (OPN+.75,V((-4.6,-8.8,7.2)),V((-3.4,-7.6,6.2)),V((0,0,.1)),V((0,0,-.05)),50,4.,V((0,-.8,.6))),
 (w_("springs")-.25,V((-2.1,-4.6,2.9)),V((-.2,-5.3,3.3)),V((-.55,-.55,-.1)),V((-.1,-.7,-.25)),50,4.,V((-.6,-1.1,.2))),
 (CURR-.1,V((2.9,-6.0,2.7)),V((3.5,-6.2,2.2)),V((0,0,-.05)),V((0,0,.05)),50,4.,V((.3,-1.1,.0))),
 (SHK-.05,V((1.0,-7.8,6.0)),V((1.4,-7.4,5.8)),V((0,0,-.1)),V((.4,0,-.2)),50,4.,V((0,-.8,.4))),
 (SNS-.25,V((4.0,-5.0,3.6)),V((4.7,-4.6,3.4)),V((4.9,0,-.95)),V((5.1,0,-.95)),50,4.,V((5.2,-.3,-1.))),
 (PSH-.35,V((-.8,-5.6,5.6)),V((.5,-5.4,6.2)),V((0,0,-.1)),V((0,0,-.1)),50,4.,V((0,-.6,.4))),
 (w_("photo")-.3,V((-.6,-4.0,6.6)),V((-.1,-3.0,7.6)),V((0,.0,0)),V((0,0,0)),50,4.,V((0,0,.6))),
 (END-.1,V((-3.6,-9.4,11.5)),V((-4.8,-12.4,14.0)),V((.6,-.8,.6)),V((.9,-1.0,1)),50,4.,V((0,0,1.0)))]
TR=[0,1.4,1.3,1.4,1.3,1.1,1.2,1.4,1.8]
def pa(i,t): s=SHOTS[i]; t1=SHOTS[i+1][0] if i+1<len(SHOTS) else TOTAL; u=min(1,max(0,(t-s[0])/(t1-s[0]))); u=.7*u+.3*u*u*(3-2*u); return s[1].lerp(s[2],u),s[3].lerp(s[4],u),s[5],s[6],s[7]
def shot(t):
    i=max(k for k in range(len(SHOTS)) if SHOTS[k][0]<=t); c,g,l,f,fo=pa(i,t); T=TR[i]
    if T and t<SHOTS[i][0]+T: w=E((t-SHOTS[i][0])/T); q=pa(i-1,SHOTS[i][0]-1e-3); c=q[0].lerp(c,w); g=q[1].lerp(g,w); l=q[2]+(l-q[2])*w; f=q[3]+(f-q[3])*w; fo=q[4].lerp(fo,w)
    return c,g,l,f,fo
def cam(t): c,g,l,f,fo=shot(t); camera(c,g,l,f,fo)
MOV=[PHO,CAN,MOD,LENS]+WV
def key(fr):
    for o in MOV+[sc.camera]: o.keyframe_insert("location",frame=fr); o.keyframe_insert("rotation_euler",frame=fr)
    for o in WV: o.keyframe_insert("scale",frame=fr)
    sc.camera.data.dof.keyframe_insert("focus_distance",frame=fr)
r=sc.render; r.use_motion_blur=True; r.motion_blur_shutter=.45; bpy.context.preferences.edit.keyframe_new_interpolation_type="LINEAR"
def anchors(t):
    pose(t); cam(t); bpy.context.view_layer.update()
    def Q_(v): q=w2c(sc,sc.camera,V(v)); return [round(q.x*1080,1),round((1-q.y)*1920,1)]
    m=MOD.matrix_world; l=LENS.matrix_world; k=-5 if 0 else 3; a=math.radians(225); return {"spring":Q_(m@V((1.72*math.cos(a),1.72*math.sin(a),.22))),"magnet":Q_(m@V((-.4,-1.80,-.05))),"coil":Q_(l@V((.3,-1.50,-.10))),"sensor":Q_(m@V((5.35,0,-.96))),"lens":Q_(l@V((-.2,.86,.90)))}
def rend(t,p,n):
    for o in MOV+[sc.camera]: o.animation_data_clear()
    sc.camera.data.animation_data_clear(); h=.5/FPS
    for fr,x in((9,max(0,t-h)),(11,min(TOTAL,t+h))): pose(x); cam(x); bpy.context.view_layer.update(); key(fr)
    pose(t); sc.frame_set(10); sc.cycles.seed=n; sc.render.filepath=p; bpy.ops.render.render(write_still=True)
if MODE=="test":
    for a in A[1:]: t=float(a); t0=time.time(); f=int(t*FPS); rend(t,f"{D_}test/t_{t:05.2f}.png",f); json.dump({"v":(0,0),"p":anchors(t)},open(f"{D_}anch/a_{f:05d}.json","w")); print("T",t,round(time.time()-t0,1),flush=True)
else:
    for fi in range(int(A[1]),int(A[2])):
        p=f"{D_}frames/f_{fi:05d}.png"
        if os.path.exists(p): continue
        t=fi/FPS; rend(t,p,fi); json.dump({"v":(0,0),"p":anchors(t)},open(f"{D_}anch/a_{fi:05d}.json","w"))
