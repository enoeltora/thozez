import sys; sys.path.insert(0,"/home/claude/euv")
from model import *
import json
from bpy_extras.object_utils import world_to_camera_view as w2c
A=sys.argv[sys.argv.index("--")+1:]; MODE=A[0]; D_="/home/claude/euv/"; FPS=24; TOTAL=25.25
WORDS=json.load(open(D_+"narration_words.json"))
def w_(k,i=0): return [w[1] for w in WORDS if w[0].lower().strip(".,?:")==k][i]
def mono(ks):
    x=np.array([k[0] for k in ks],float); y=np.array([k[1] for k in ks],float); d=np.diff(y)/np.diff(x); m=np.r_[d[0],[0 if a*b<=0 else 3*(h0+h1)/((2*h1+h0)/a+(h1+2*h0)/b) for a,b,h0,h1 in zip(d[:-1],d[1:],np.diff(x)[:-1],np.diff(x)[1:])],d[-1]]
    def f(t):
        t=min(max(t,x[0]),x[-1]); i=min(len(x)-2,int(np.searchsorted(x,t,side="right")-1)); h=x[i+1]-x[i]; u=(t-x[i])/h; return float(y[i]*(2*u**3-3*u*u+1)+h*m[i]*(u**3-2*u*u+u)+y[i+1]*(-2*u**3+3*u*u)+h*m[i+1]*(u**3-u*u))
    return f
T1=w_("first")+.02; T2=w_("explodes")+.05; KH=27; SPC=.95
q_=mono([(0,.5),(3.2,14),(5.6,22.0),(w_("a")-.2,25.2),(T1,KH-.42),(T2,KH),(13.9,KH+.20),(15.6,KH+3.5),(17,KH+9.5),(TOTAL,KH+9.5+4.5*(TOTAL-17))])
_ts=np.arange(-.5,TOTAL+.001,.002); _qs=np.array([q_(x) for x in _ts]); HITS=[float(_ts[np.searchsorted(_qs,k)]) for k in range(1,int(_qs[-1])+1)]
def flash(t):
    v=0;th=None
    for k,h in enumerate(HITS):
        if h<=t: th=(k+1,h)
    if th is None: return 0,9,0
    k,h=th; tau=.85 if k==KH else .075; return math.exp(-(t-h)/tau),t-h,k
kl=bpy.data.lights.new("kl","AREA"); kl.size=1.1; KL=kl; kl.color=(.85,.92,1); klo=bpy.data.objects.new("kl",kl); sc.collection.objects.link(klo); klo.location=(.9,.9,13.0); klo.rotation_euler=(V((-.3,0,11.4))-klo.location).to_track_quat("-Z","Y").to_euler()
LITEDIES=w_("bounce")+.35
def pose(t):
    q=q_(t); f,dt,k=flash(t); slow=k==KH
    for n,o in enumerate(DROPS):
        i=math.floor(q)+1+n; x=-(i-q)*SPC; o.location=(x,0,S_.z); a=E((q-(i-.42))/.20) if n==0 else 0; w=1+1.55*a; o.scale=(w,w,1/(w*w)**.92); o.hide_render=x<-2.78 or (n==0 and False)
    # pulses
    i=math.floor(q)+1; pre=max(0,1-abs(q-(i-.42))/(.035 if q>25 and q<27.3 else .06)); main=(math.exp(-dt/(.16 if slow else .05)) if k else 0); bset(RED,2.6*pre+5.5*main); [setattr(o,"hide_render",pre+main<.02) for o in LAS]; [setattr(o.location,"x",-.40 if pre>main else 0) for o in LAS]; KL.energy=34*E((t-T1+1.6)/1.0)*(1-E((t-T2+.1)/.15))
    # plasma
    g=(.10+(.62 if slow else .34)*(1-math.exp(-dt/(.45 if slow else .05)))); BALL.scale=(g*1.5,g*1.5,g*1.35); BAL2.scale=(g*.95,)*3; BAL2.rotation_euler=(.5,dt*.3,1.); CORE.scale=(g*.42,)*3; BALL.location=CORE.location=BAL2.location=S_; bset(PLA,5.5*f**.7); bset(PLB,11*f); bset(COR,16*f**1.5); PLA.node_tree.nodes["NO"].inputs["W"].default_value=1+dt*.35+k*3.1; PLB.node_tree.nodes["NO"].inputs["W"].default_value=5+dt*.5+k*2.3; BAL2.hide_render=f<.02; hid=f<.02; BALL.hide_render=CORE.hide_render=hid
    for o,d,v,r in SPK:
        o.hide_render=not(slow and dt<1.9); s=v*(2.1*(1-math.exp(-dt*1.5))+.06); o.location=S_+d*s; o.scale=(r*max(.01,1-dt/1.9),)*3
    FL.energy=(420 if slow else 230)*f; u=.30+.70*f if not slow else .10+.9*f
    if T1-2.2<t<T2: u=.08+.22*math.exp(-(t-T1+2.2)*3)
    bset(UV0,.085*u); bset(UV,.55*u*(1+1.1*E((t-14.4)/1.0)*(1-E((t-21.5)/1.5)))); WL.energy=9*u
    # wafer steps from chip to chip
    p=min(len(DIES)-1.001,max(0,(t-LITEDIES)*8.5+14)); n=int(p); fr=E((p-n)/.45); a,b=DIES[max(0,n-1)],DIES[n]; STG.location=(WF.x-(a[0]+(b[0]-a[0])*fr)*DS,-(a[1]+(b[1]-a[1])*fr)*DS,0)
    for m,(_,_,_,mt) in enumerate(DIES): P(mt).inputs["Emission Strength"].default_value=(.55*math.exp(-max(0,p-m-.3)/1.6)+.02 if p>m+.3 else 0)
SHOTS=[(0,V((-12.5,-44.5,10)),V((-10,-38.5,8.6)),V((0,.3,9.8)),V((0,.3,8.7)),50,4.0,V((0,-1.5,6))),
 (2.95,V((-3.6,-6.6,12.0)),V((-2.4,-5.4,11.7)),V((-1.3,0,11.45)),V((-.95,0,11.4)),50,2.6,V((-1.2,0,11.4))),
 (w_("a")-.55,V((-1.5,-3.1,12.1)),V((-.75,-2.35,12.35)),V((-.32,0,11.38)),V((-.12,0,11.40)),60,2.8,V((-.2,-.05,11.4))),
 (T2-.35,V((-.8,-4.6,11.0)),V((-.4,-6.9,10.3)),V((0,0,11.5)),V((0,0,11.7)),50,2.8,V((0,0,11.4))),
 (w_("the",2)-.30,V((-2.4,-10.5,10.6)),V((-2.6,-8.2,8.6)),V((.1,0,8.6)),V((.6,0,5.0)),50,3.0,V((.4,-.3,4.8))),
 (w_("because")-.1,V((1.2,-8.2,6.4)),V((2.0,-7.6,2.9)),V((.3,0,3.6)),V((-.1,0,.2)),50,2.8,V((0,-.5,1.5))),
 (w_("bounce")-.25,V((-2.9,-4.6,-.6)),V((-2.1,-4.1,-1.0)),V((0,-.1,-4.2)),V((0,-.05,-4.4)),50,2.6,V((0,-.3,-4.5))),
 (23.35,V((-11,-41,9.2)),V((-12.5,-44.5,10)),V((0,.3,9.2)),V((0,.3,9.8)),50,4.0,V((0,-1.5,6)))]
TR=[0,1.5,1.2,1.5,1.4,1.2,1.35,1.75]
def pa(i,t): s=SHOTS[i]; t1=SHOTS[i+1][0] if i+1<len(SHOTS) else TOTAL; u=min(1,max(0,(t-s[0])/(t1-s[0]))); u=.7*u+.3*u*u*(3-2*u); return s[1].lerp(s[2],u),s[3].lerp(s[4],u),s[5],s[6],s[7]
def shot(t):
    i=max(k for k in range(len(SHOTS)) if SHOTS[k][0]<=t); c,g,l,f,fo=pa(i,t); T=TR[i]
    if i and t<SHOTS[i][0]+T: w=E((t-SHOTS[i][0])/T); q=pa(i-1,SHOTS[i][0]-1e-3); c=q[0].lerp(c,w); g=q[1].lerp(g,w); l=q[2]+(l-q[2])*w; f=q[3]+(f-q[3])*w; fo=q[4].lerp(fo,w)
    return c,g,l,f,fo
def cam(t): c,g,l,f,fo=shot(t); camera(c,g,l,f,fo)
MOV=[*DROPS,STG,BALL,BAL2,CORE]+[s[0] for s in SPK]
def key(fr,ob):
    for o in ob+[sc.camera]: o.keyframe_insert("location",frame=fr); o.keyframe_insert("rotation_euler",frame=fr)
    sc.camera.data.dof.keyframe_insert("focus_distance",frame=fr)
r=sc.render; r.use_motion_blur=True; r.motion_blur_shutter=.45; bpy.context.preferences.edit.keyframe_new_interpolation_type="LINEAR"
def anchors(t):
    pose(t); cam(t); bpy.context.view_layer.update()
    def Q_(v): q=w2c(sc,sc.camera,V(v)); return [round(q.x*1080,1),round((1-q.y)*1920,1)]
    return {"drop":Q_(DROPS[0].location if DROPS[0].location.x>-1.2 else DROPS[1].location),"mir":Q_(M1+V((.3,-.6,.2))),"mask":Q_(MK+V((-.2,-.5,.3))),"wafer":Q_((-.35,-.6,-4.55))}
def rend(t,p,n):
    for o in MOV+[sc.camera]: o.animation_data_clear()
    sc.camera.data.animation_data_clear(); h=.5/FPS; ob=[STG,sc.camera] if False else [STG]; q0,q1=q_(max(0,t-h)),q_(min(TOTAL,t+h)); same=math.floor(q0)==math.floor(q1); f_=flash(t)
    if same: ob=ob+DROPS
    if f_[2]==KH and f_[1]<1.9 and f_[1]>h: ob=ob+[s[0] for s in SPK]
    for fr,x in((9,t-h),(11,t+h)): x=max(0,min(TOTAL,x)); pose(x); cam(x); key(fr,ob)
    pose(t); sc.frame_set(10); sc.cycles.seed=n; sc.render.filepath=p; bpy.ops.render.render(write_still=True)
if MODE=="hits": json.dump({"t":HITS,"pre":T1,"main":T2},open(D_+"ticks.json","w")); print("hits",len(HITS),T1,T2,HITS[24:30])
elif MODE=="test":
    for a in A[1:]: t=float(a); t0=time.time(); f=int(t*FPS); rend(t,f"{D_}test/t_{t:05.2f}.png",f); json.dump({"v":(0,0),"p":anchors(t)},open(f"{D_}anch/a_{f:05d}.json","w")); print("T",t,round(time.time()-t0,1),flush=True)
else:
    for fi in range(int(A[1]),int(A[2])):
        p=f"{D_}frames/f_{fi:05d}.png"
        if os.path.exists(p): continue
        t=fi/FPS; rend(t,p,fi); json.dump({"v":(0,0),"p":anchors(t)},open(f"{D_}anch/a_{fi:05d}.json","w"))
