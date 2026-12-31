import sys; sys.path.insert(0,"/home/claude/mag")
from model import *
import json
from bpy_extras.object_utils import world_to_camera_view as w2c
A=sys.argv[sys.argv.index("--")+1:]; MODE=A[0]; D_="/home/claude/mag/"; FPS=24; TOTAL=26.0
WORDS=json.load(open(D_+"narration_words.json"))
def w_(k,i=0): return [w[1] for w in WORDS if w[0].lower().strip(".,?:'")==k][i]
WH=w_("at")-.30; INS=w_("but")-.15; WAL=w_("and")-.10; RUSH=w_("as")-.15; NOW=w_("now")-.10; LIFT=w_("lift")-.25; SLOW=w_("too",1)-.10; FAST=w_("so")-.10
KV=[(0,17),(WH-.2,16),(WH+.5,3.0),(INS,2.6),(WAL,1.8),(RUSH,2.0),(RUSH+.8,3.6),(NOW,4.2),(LIFT,6),(SLOW,6),(SLOW+1.4,1.1),(FAST-.1,1.1),(FAST+1.6,15),(TOTAL+1,18)]
TT=np.arange(0,TOTAL+.3,1/240); VV=np.interp(TT,[a for a,_ in KV],[b for _,b in KV]); SS=np.cumsum(VV)/240; s_=lambda t: float(np.interp(max(0,t),TT,SS))
BASEK=0
def fl(t): return max(1-E((t-WH+.25)/.5),E((t-LIFT)/1.1)*(1-E((t-SLOW-.45)/1.0)),E((t-FAST-.35)/1.0)*(1 if t>FAST else 0))
GAP=.13; GLK=kids(GWL); TK=kids(TR_); BK=kids(BOG)
def pose(t,base=None):
    s=s_(t); b=BASEK if base is None else base; off=s-b*PER; GW.location=(0,off,0)
    f=fl(t); bob=.006*math.sin(t*5.1)*f; TR_.location=(.004*math.sin(t*3.7),0,GAP*f+bob)
    for e in AXE: e.location.z=.30+.27*f
    for w in WHL: w.rotation_euler=(s/.24*(1 if f<.98 else 1),0,0)
    g=.95*E((t-WH-.35)/.7)*(1-E((t-FAST-.05)/.7)); gset(g); [setattr(o,"hide_render",g>.5) for o in DET]; [setattr(o.data,'energy',34*f*(1-.75*g)) for o in UG]; IL.data.energy=70*g; IL2.data.energy=22*g
    [setattr(o,"hide_render",False) for o in BK]
    co=E((t-w_("super")+.2)/.5)*(1-E((t-FAST)/.6)); bset(FROST,.65*co*(.85+.15*math.sin(t*3))); [setattr(o,"hide_render",co<.02) for o in FRO]; estr(COLD,1.0+3.2*co)
    on=E((t-w_("wake")+.35)/.6); hi=E((t-WAL)/.5)*(1-E((t-RUSH)/.5)); base_on=1 if t>RUSH else (1 if t<WH else 0)
    up=E((t-WAL+.45)/.9)*(1-E((t-LIFT-.75)/.9)); GWL.location=(0,0,-1.45*(1-up)); [setattr(o,'hide_render',up<.01) for o in GLK]
    for e,sx,y in COI:
        yy=y+off-1.0; near=math.exp(-(max(0,abs(yy)-1.45)/.42)**2); k=near*(on if t>RUSH else (.8 if t<WH-.1 else 0))*(.55+.45*math.cos((yy)*math.pi/.81)**2); k*=(1-.65*E((t-SLOW-.2)/1.2)*(1-E((t-FAST-.2)/1.2))) if t>SLOW else 1
        for o in e: o.color=(1,.13,.03,2.6*k+.25*hi*(.5+.5*math.sin(t*3+y)))
    fo=E((t-w_("magnets",1)+.4)/.6)*(1-E((t-w_("coils",2)+.1)/.5)); bset(BFL,.75*fo); [setattr(o,"hide_render",fo<.02) for o in BL]
    a=E((t-LIFT+.35)/.6)*(1-E((t-SLOW-.2)/.7)); L=.46*a
    for q,h in ARW: q.scale=(1,1,max(.01,L)); h.location=(0,0,L); z=min(1,L*6); h.scale=(z,z,z); q.hide_render=h.hide_render=L<.02
SHOTS=[(0,V((-4.9,-11.8,1.5)),V((-4.5,-10.6,1.2)),V((-.35,-3.2,1.75)),V((-.3,-3.2,1.55)),50,5.,V((-.6,-5.0,.8))),
 (WH-.05,V((-3.5,-3.0,.75)),V((-3.2,-2.4,.62)),V((-.5,-.55,.50)),V((-.5,-.35,.46)),50,4.,V((-.72,-.75,.3))),
 (INS,V((-3.9,-1.2,1.75)),V((-3.5,-.2,1.5)),V((-.6,.8,.68)),V((-.6,1.0,.66)),50,4.,V((-.88,.9,.62))),
 (WAL-.1,V((-3.6,-.9,1.2)),V((-3.3,-.3,1.1)),V((-.9,1.0,.60)),V((-.9,1.2,.62)),50,4.,V((-1.1,1.0,.62))),
 (RUSH-.1,V((-3.1,-1.3,1.35)),V((-2.9,-.7,1.2)),V((-.9,.9,.62)),V((-.9,1.1,.62)),50,4.,V((-1.05,.9,.62))),
 (NOW-.05,V((-4.7,-3.4,1.6)),V((-4.4,-3.8,1.2)),V((-.5,.7,.85)),V((-.5,.5,.85)),50,4.,V((-1.0,.2,.7))),
 (LIFT+1.0,V((-3.3,-2.9,.50)),V((-3.0,-2.5,.44)),V((-.5,-.55,.40)),V((-.5,-.5,.38)),50,4.,V((-.72,-.75,.25))),
 (FAST-.1,V((-4.4,-9.0,.9)),V((-4.9,-12.0,1.5)),V((-.3,-3.0,1.3)),V((-.35,-3.2,1.6)),50,5.,V((-.6,-5.0,.8)))]
TR=[0,1.0,1.4,1.3,1.1,1.3,1.4,1.5]
def pa(i,t): s=SHOTS[i]; t1=SHOTS[i+1][0] if i+1<len(SHOTS) else TOTAL; u=min(1,max(0,(t-s[0])/(t1-s[0]))); u=.7*u+.3*u*u*(3-2*u); return s[1].lerp(s[2],u),s[3].lerp(s[4],u),s[5],s[6],s[7]
def shot(t):
    i=max(k for k in range(len(SHOTS)) if SHOTS[k][0]<=t); c,g,l,f,fo=pa(i,t); T=TR[i]
    if T and t<SHOTS[i][0]+T: w=E((t-SHOTS[i][0])/T); q=pa(i-1,SHOTS[i][0]-1e-3); c=q[0].lerp(c,w); g=q[1].lerp(g,w); l=q[2]+(l-q[2])*w; f=q[3]+(f-q[3])*w; fo=q[4].lerp(fo,w)
    return c,g,l,f,fo
def cam(t): c,g,l,f,fo=shot(t); camera(c,g,l,f,fo)
MOV=[TR_,GW,GWL]+WHL+AXE
def key(fr):
    for o in MOV+[sc.camera]: o.keyframe_insert("location",frame=fr); o.keyframe_insert("rotation_euler",frame=fr)
    sc.camera.data.dof.keyframe_insert("focus_distance",frame=fr)
r=sc.render; r.use_motion_blur=True; r.motion_blur_shutter=.45; bpy.context.preferences.edit.keyframe_new_interpolation_type="LINEAR"
def anchors(t):
    pose(t,int(s_(t)//PER)); cam(t); bpy.context.view_layer.update()
    def Q_(v): q=w2c(sc,sc.camera,V(v)); return [round(q.x*1080,1),round((1-q.y)*1920,1)]
    m=TR_.matrix_world; return {"wheel":Q_(m@V((-.72,-.75,.32))),"mag":Q_(m@V((-.86,1.52,.68))),"coil":Q_((-1.10,1.35,.83)),"gap":Q_((-.60,-.95,.10+.5*GAP*fl(t)))}
def rend(t,p,n):
    global BASEK
    for o in MOV+[sc.camera]: o.animation_data_clear()
    sc.camera.data.animation_data_clear(); h=.5/FPS; BASEK=int(s_(t)//PER)
    for fr,x in((9,max(0,t-h)),(11,min(TOTAL,t+h))): pose(x); cam(x); key(fr)
    pose(t); sc.frame_set(10); sc.cycles.seed=n; sc.render.filepath=p; bpy.ops.render.render(write_still=True)
if MODE=="test":
    for a in A[1:]: t=float(a); t0=time.time(); f=int(t*FPS); rend(t,f"{D_}test/t_{t:05.2f}.png",f); json.dump({"v":(0,0),"p":anchors(t)},open(f"{D_}anch/a_{f:05d}.json","w")); print("T",t,round(time.time()-t0,1),flush=True)
else:
    for fi in range(int(A[1]),int(A[2])):
        p=f"{D_}frames/f_{fi:05d}.png"
        if os.path.exists(p): continue
        t=fi/FPS; rend(t,p,fi); json.dump({"v":(0,0),"p":anchors(t)},open(f"{D_}anch/a_{fi:05d}.json","w"))
