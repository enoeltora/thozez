import sys; sys.path.insert(0,"/home/claude/spin")
from model import *
import json
from bpy_extras.object_utils import world_to_camera_view as w2c
A=sys.argv[sys.argv.index("--")+1:]; MODE=A[0]; D_="/home/claude/spin/"; FPS=24; TOTAL=23.75
WORDS=json.load(open(D_+"narration_words.json"))
def w_(k,i=0): return [w[1] for w in WORDS if w[0].lower().strip(".,?:'")==k][i]
S1=.95; B=w_("you")-.15; C=w_("at")-.35; S2=w_("ground",1)-.1; WND=w_("that")-.1; POL=w_("only")-.15; GO=w_("luckily")-.1
W1,W2=.90,.14
def om(t):   # ground
    if t<S1: return W1
    if t<S1+.28: return W1*(1-(t-S1)/.28)
    if t<C: return 0
    if t<S2: return W2*E((t-C)/.5)
    if t<S2+.28: return W2*(1-(t-S2)/.28)
    if t<GO: return 0
    return 1.1*E((t-GO)/1.2)
def oa(t):   # air: keeps its speed when the ground stops
    if t<C-.5: return W1*(1-.08*E((t-S1)/3))
    if t<S2: a=E((t-C+.5)/.6); return W1*.92*(1-a)+W2*a
    if t<WND: return W2+.08*E((t-S2)/.5)
    if t<POL: return W2+.08+.67*E((t-WND)/1.0)
    if t<GO: return W2+.75-.55*E((t-POL)/1.0)
    return .70+.40*E((t-GO)/1.2)
dt=1/240; TT=np.arange(0,TOTAL+.2,dt); IG=np.cumsum([om(x) for x in TT])*dt; IA=np.cumsum([oa(x) for x in TT])*dt
g_=lambda t: float(np.interp(max(t,0),TT,IG)); a_=lambda t: float(np.interp(max(t,0),TT,IA))
F0=math.radians(-298)     # where the figure starts (first part)
def pw(t):
    if t<S1: return F0+g_(t),0
    if t<C: return F0+g_(S1)+a_(t)-a_(S1),E((t-S1-.05)/.4)*(1-E((t-C+.35)/.35))
    b=F0+g_(S1)+a_(C)-a_(S1)
    if t<S2: return b+g_(t)-g_(C),0
    return b+g_(S2)-g_(C)+a_(t)-a_(S2),E((t-S2-.05)/.4)
def pose(t):
    SPIN.rotation_euler=(0,0,g_(t)+math.radians(-60)); AIRS.rotation_euler=(0,0,a_(t)+math.radians(40)); AIR2.rotation_euler=(0,0,a_(t)*1.12)
    br=max(E((t-S1+.12)/.16)*(1-E((t-C+.3)/.3)),E((t-S2+.12)/.16)*(1-E((t-GO+.2)/.3))); brake(br)
    st=max(E((t-S1)/.5)*(1-E((t-C+.4)/.5)),E((t-S2)/.6)*(1-E((t-GO+.3)/.8))); wi=E((t-WND)/.8)*(1-E((t-POL)/.8))
    aset(STM,.40*st+.35*wi); aset(CLM,.92-.15*wi); bset(ATMO,.55); nd=EAR.node_tree.nodes; nd["WAVE"].inputs["W"].default_value=t*(.15+.9*st); nd["WB"].inputs["Strength"].default_value=.10+.55*st
    for o,p,v,r in WLS: vis=st*.75+wi*.6; o.hide_render=vis<.03 or r>vis; o.rotation_euler=(0,0,p+a_(t)*v*1.25)
    an,k=pw(t); onsphere(PW,0,an,.035*k+.012*k*math.sin(t*7),.42*k); PW.location=PW.location; onsphere(PN,math.radians(82.5),math.radians(200)+0*t); hidep=t>POL+1.0; [setattr(o,"hide_render",hidep) for o in PK]; [setattr(o,"hide_render",t<POL-1.0) for o in PNK]
def L_(la,an,r): la,an=math.radians(la),math.radians(an); return TILT@V((r*math.cos(la)*math.cos(an),r*math.cos(la)*math.sin(an),r*math.sin(la)))
def pwdeg(t): return math.degrees(pw(t)[0])
b0,b1=pwdeg(B),pwdeg(C-.1); c0,c1=pwdeg(C+.3),pwdeg(S2); d1=pwdeg(WND)
SHOTS=[(0,V((-3.2,-15.4,2.4)),V((-2.0,-14.0,2.0)),V((-.35,0,.75)),V((-.3,0,.45)),50,5.,V((0,-1.6,0))),
 (B-.25,L_(11,b0-16,4.6),L_(11,b1-14,4.4),L_(1,b0+7,2.1),L_(1,b1+7,2.1),50,4.,L_(0,b0+30,2.1)),
 (C-.1,L_(15,-122,6.6),L_(13,-92,6.0),L_(1,-104,1.7),L_(1,-84,1.7),50,4.5,L_(0,-94,2.1)),
 (S2-.3,L_(13,c1-20,4.7),L_(12,d1-24,4.5),L_(1,c1+7,2.0),L_(1,d1+6,2.0),50,4.,L_(0,c1+10,2.1)),
 (WND-.05,V((-4.2,-13.8,2.6)),V((-1.6,-13.0,2.0)),V((0,0,1.0)),V((0,0,.95)),50,5.,V((0,-1.6,0))),
 (POL,L_(50,-128,6.6),L_(56,-100,6.0),L_(84,-100,1.9),L_(84,-100,1.95),50,4.,L_(82,-160,2.1)),
 (GO+.1,V((1.8,-11.8,3.0)),V((-3.2,-15.4,2.4)),V((0,0,.2)),V((-.35,0,.6)),50,5.,V((0,-1.6,0)))]
TR=[0,1.0,1.2,1.1,1.3,1.4,1.7]
def pa(i,t): s=SHOTS[i]; t1=SHOTS[i+1][0] if i+1<len(SHOTS) else TOTAL; u=min(1,max(0,(t-s[0])/(t1-s[0]))); u=.7*u+.3*u*u*(3-2*u); return s[1].lerp(s[2],u),s[3].lerp(s[4],u),s[5],s[6],s[7]
def shot(t):
    i=max(k for k in range(len(SHOTS)) if SHOTS[k][0]<=t); c,g,l,f,fo=pa(i,t); T=TR[i]
    if T and t<SHOTS[i][0]+T: 
        w=E((t-SHOTS[i][0])/T); q=pa(i-1,SHOTS[i][0]-1e-3); r0,r1=q[0].length,c.length; m=q[0].normalized().slerp(c.normalized(),w); c=m*(r0+(r1-r0)*w); g=q[1].lerp(g,w); l=q[2]+(l-q[2])*w; f=q[3]+(f-q[3])*w; fo=q[4].lerp(fo,w)
    return c,g,l,f,fo
def cam(t): c,g,l,f,fo=shot(t); camera(c,g,l,f,fo)
PK=kids(PW); PNK=kids(PN); MOV=[SPIN,AIRS,AIR2,PW]+[x[0] for x in WLS]
def key(fr):
    for o in MOV+[sc.camera]: o.keyframe_insert("location",frame=fr); o.keyframe_insert("rotation_euler",frame=fr)
    sc.camera.data.dof.keyframe_insert("focus_distance",frame=fr)
r=sc.render; r.use_motion_blur=True; r.motion_blur_shutter=.45; bpy.context.preferences.edit.keyframe_new_interpolation_type="LINEAR"
def anchors(t):
    pose(t); cam(t); bpy.context.view_layer.update()
    def Q_(v): q=w2c(sc,sc.camera,V(v)); return [round(q.x*1080,1),round((1-q.y)*1920,1)]
    return {"you":Q_(PW.matrix_world@V((0,0,1.3))),"pole":Q_(PN.matrix_world@V((0,0,1.3))),"air":Q_(L_(28,-80,2.1)),"sea":Q_(L_(-22,-70,2.05))}
def rend(t,p,n):
    for o in MOV+[sc.camera]: o.animation_data_clear()
    sc.camera.data.animation_data_clear(); h=.5/FPS
    for fr,x in((9,max(0,t-h)),(11,min(TOTAL,t+h))): pose(x); cam(x); key(fr)
    pose(t); sc.frame_set(10); sc.cycles.seed=n; sc.render.filepath=p; bpy.ops.render.render(write_still=True)
if MODE=="test":
    for a in A[1:]: t=float(a); t0=time.time(); f=int(t*FPS); rend(t,f"{D_}test/t_{t:05.2f}.png",f); json.dump({"v":(0,0),"p":anchors(t)},open(f"{D_}anch/a_{f:05d}.json","w")); print("T",t,round(time.time()-t0,1),flush=True)
else:
    for fi in range(int(A[1]),int(A[2])):
        p=f"{D_}frames/f_{fi:05d}.png"
        if os.path.exists(p): continue
        t=fi/FPS; rend(t,p,fi); json.dump({"v":(0,0),"p":anchors(t)},open(f"{D_}anch/a_{fi:05d}.json","w"))
