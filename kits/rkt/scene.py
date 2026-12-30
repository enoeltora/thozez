import sys; sys.path.insert(0,"/home/claude/rkt")
from model import *
import json
from bpy_extras.object_utils import world_to_camera_view as w2c
A=sys.argv[sys.argv.index("--")+1:]; MODE=A[0]; D_="/home/claude/rkt/"; FPS=24; TOTAL=24.5
WORDS=json.load(open(D_+"narration_words.json"))
def w_(k,i=0): return [w[1] for w in WORDS if w[0].lower().strip(".,?:'")==k][i]
FALL=w_("it",1)-.55; FINS=w_("small")-.2; IGN=w_("lights")-.05; FOR=w_("lowest")-.6; ERL=w_("too")-.35; LATE=w_("too",1)-.05; CR=w_("crashes")+.12; SO=w_("so",1)-.1; TD=w_("stands")-.45; LEGT=w_("legs")-.1
def h_(t): # height of the feet above the pad
    if t<FALL: return .55+.42*(3.55-t)**2*.55
    if t<ERL: return h_(FALL-1e-6)+40*((t-FALL)/1.3)**2.2 if t<FALL+1.3 else 45
    if t<LATE: # burns too early: stops in the air and climbs again
        u=t-ERL; a=min(1,u/.55); return 2.2+ (45-2.2)*(1-E(u/.60)) if u<.60 and False else 2.35+1.25*(u-1.05)**2*(2.6 if u>1.05 else 3.2)+30*max(0,.35-u)
    if t<CR: u=(t-LATE)/(CR-LATE); return max(0,h_(LATE-1e-6)*(1-u**2.0))
    if t<TD: return .42*(TD-t)**2
    return 0
def thr(t): # engine power 0..1
    k=lambda a,b,e=.18: E((t-a)/e)*(1-E((t-b)/e))
    return max(k(-1,FALL+.05),k(IGN,ERL),k(ERL-.2,LATE-.05),k(CR-.38,CR+.1,.1),k(SO-.3,TD+.05,.3))
def pose(t):
    h=h_(t); PADE.location=(0,0,-h+FOOTZ); [setattr(o,"hide_render",h>30) for o in PK]
    u=thr(t); [setattr(o,"hide_render",u<.02) for o in FLS+DM]; fl=1+.10*math.sin(t*61)+.07*math.sin(t*97); FE.scale=(.6+.4*u,.6+.4*u,max(.05,u*fl)); bset(FL1,1.5*u); bset(FL2,2.4*u); bset(FL3,3.2*u); LP.energy=95*u*fl; LPO.location=(0,0,-.75)
    for m,k in((FL1,3.0),(FL2,4.2)): m.node_tree.nodes["NO"].inputs["W"].default_value=t*k
    lg=max(1-E((t-FALL-.2)/.8),E((t-LEGT)/.95) if t>SO else 0); legs(lg)
    st=E((t-FINS)/.5)*(1-E((t-IGN+.4)/.6)); a=math.radians(20)*st*math.sin((t-FINS)*2.6); b=math.radians(5)*math.sin(t*2.1)
    for k,f in enumerate(FIN): f.rotation_euler=((a if k%2==0 else -a)+b,0,0)
    lean=math.radians(5)*st*math.sin((t-FINS)*2.6-.7); RK.rotation_euler=(0,lean,0)
    sp=E((t-FALL-.3)/.8)*(1-E((t-IGN-.2)/3.2)*.6)*(1-E((t-ERL+.2)/.5)); SPD=lambda t:9.5
    for o,x,y,ph,v in STK:
        s=(t*.95*v+ph)%1; o.location=(x,y,-3.6+12.5*s); o.scale=(1,1,.9*sp+.05); o.hide_render=sp<.03 or ph>sp*1.2
    near=u*math.exp(-(h/1.25)**2); dust=max(near,1.2*E((t-CR)/.08)*(1-E((t-CR-.3)/.5))); bset(DUM,.50*dust)
    for k,o in enumerate(DU): s=((t*.62)+k/5)%1; o.location=(0,0,.10+.28*s); r=.35+2.6*s; o.scale=(r,r,.5+1.4*s); o.hide_render=dust*(1-s)*min(1,s*6)<.03
    DUM.node_tree.nodes["NO"].inputs["W"].default_value=t*.7
    f=E((t-FOR)/.7)*(1-E((t-ERL-.0)/.4)); f2=E((t-w_("harder")+.5)/.7)*(1-E((t-ERL)/.4)); setarrow(DN,-.78,3.1,1.15*E((t-w_("weighs")+.75)/.6)*(1-E((t-ERL)/.4)),False); setarrow(UP,.78,1.2,1.95*f,True)
# camera positions: last number = how much the camera belongs to the pad (1) or to the rocket (0)
SHOTS=[(0,V((-3.4,-11.4,.9)),V((-2.2,-9.8,.7)),V((-.95,0,2.35)),V((-.75,0,1.95)),50,5.,V((0,-.3,2)),0),
 (FALL,V((-2.6,-7.2,.4)),V((-2.0,-6.8,.2)),V((0,0,2.3)),V((0,0,2.5)),50,5.,V((0,-.3,2)),0),
 (FINS-.1,V((-1.5,-2.7,5.4)),V((.9,-2.5,5.3)),V((0,0,4.40)),V((0,0,4.38)),50,4.,V((-.2,-.4,4.4)),0),
 (w_("engine",1)-.5,V((1.3,-2.5,-.75)),V((.6,-2.9,-.55)),V((0,0,-.12)),V((0,0,-.18)),50,4.,V((0,-.2,-.1)),0),
 (FOR-.3,V((-.6,-8.4,1.6)),V((.6,-8.0,1.9)),V((0,0,2.1)),V((0,0,2.15)),50,5.,V((0,-.3,2)),0),
 (ERL-.1,V((-1.8,-14.2,1.9)),V((-1.2,-14.0,1.9)),V((0,0,3.6)),V((0,0,3.6)),50,6.,V((0,0,2)),1),
 (SO-.2,V((-1.2,-18.5,2.4)),V((2.6,-9.4,.9)),V((-1.7,0,5.2)),V((-1.0,0,2.1)),50,5.,V((0,0,1)),1),
 (LEGT+.2,V((2.6,-8.0,.9)),V((-1.8,-9.4,1.3)),V((-1.0,0,1.9)),V((0,0,2.6)),50,5.,V((0,-.3,1)),1)]
TR=[0,.9,1.2,1.2,1.4,1.1,.8,1.0]
def pa(i,t): s=SHOTS[i]; t1=SHOTS[i+1][0] if i+1<len(SHOTS) else TOTAL; u=min(1,max(0,(t-s[0])/(t1-s[0]))); u=.7*u+.3*u*u*(3-2*u); return s[1].lerp(s[2],u),s[3].lerp(s[4],u),s[5],s[6],s[7],s[8]
def shot(t):
    i=max(k for k in range(len(SHOTS)) if SHOTS[k][0]<=t); c,g,l,f,fo,p=pa(i,t); T=TR[i]
    if T and t<SHOTS[i][0]+T: w=E((t-SHOTS[i][0])/T); q=pa(i-1,SHOTS[i][0]-1e-3); c=q[0].lerp(c,w); g=q[1].lerp(g,w); l=q[2]+(l-q[2])*w; f=q[3]+(f-q[3])*w; fo=q[4].lerp(fo,w); p=q[5]+(p-q[5])*w
    d=V((0,0,-min(h_(t),9.5)*p)); return c+d,g+d,l,f,fo
def cam(t): c,g,l,f,fo=shot(t); camera(c,g,l,f,fo)
PK=kids(PADE); MOV=[RK,PADE]+FIN+[x[0] for x in STK]+[x[0] for x in LEG]
def key(fr):
    for o in MOV+[sc.camera]: o.keyframe_insert("location",frame=fr); o.keyframe_insert("rotation_euler",frame=fr)
    sc.camera.data.dof.keyframe_insert("focus_distance",frame=fr)
r=sc.render; r.use_motion_blur=True; r.motion_blur_shutter=.45; bpy.context.preferences.edit.keyframe_new_interpolation_type="LINEAR"
def anchors(t):
    pose(t); cam(t); bpy.context.view_layer.update()
    def Q_(v): q=w2c(sc,sc.camera,V(v)); return [round(q.x*1080,1),round((1-q.y)*1920,1)]
    m=RK.matrix_world; return {"fin":Q_(m@V((-.34,-.34,4.46))),"up":Q_(m@V((.92,0,3.1))),"dn":Q_(m@V((-.93,0,2.85))),"eng":Q_(m@V((.06,-.05,-.2)))}
def rend(t,p,n):
    for o in MOV+[sc.camera]: o.animation_data_clear()
    sc.camera.data.animation_data_clear(); h=.5/FPS; t0,t1=max(0,t-h),min(TOTAL,t+h)
    if t0<CR<=t: t0=t
    if t<CR<=t1: t1=t+1e-4
    for fr,x in((9,t0),(11,t1)): pose(x); cam(x); key(fr)
    pose(t); sc.frame_set(10); sc.cycles.seed=n; sc.render.filepath=p; bpy.ops.render.render(write_still=True)
if MODE=="test":
    for a in A[1:]: t=float(a); t0=time.time(); f=int(t*FPS); rend(t,f"{D_}test/t_{t:05.2f}.png",f); json.dump({"v":(0,0),"p":anchors(t)},open(f"{D_}anch/a_{f:05d}.json","w")); print("T",t,round(h_(t),2),round(time.time()-t0,1),flush=True)
else:
    for fi in range(int(A[1]),int(A[2])):
        p=f"{D_}frames/f_{fi:05d}.png"
        if os.path.exists(p): continue
        t=fi/FPS; rend(t,p,fi); json.dump({"v":(0,0),"p":anchors(t)},open(f"{D_}anch/a_{fi:05d}.json","w"))
