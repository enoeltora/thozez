import sys; sys.path.insert(0,"/home/claude/jet")
from model import *
import json
from bpy_extras.object_utils import world_to_camera_view as w2c
A=sys.argv[sys.argv.index("--")+1:]; MODE=A[0]; D_="/home/claude/jet/"; FPS=24; TOTAL=26.0
WORDS=json.load(open(D_+"narration_words.json"))
def w_(k,i=0): return [w[1] for w in WORDS if w[0].lower().strip(".,?:")==k][i]
X1=w_("the",3)-.12; X2=w_("so",1)-.02       # into the fire, and back out
def world(t): return "eng" if t<X1 or t>=X2 else "bld"
GLS=w_("hollow")-.35; AIN=w_("cool")-.15; FLM=w_("wraps")-.2; CRY=w_("best")-.1
def pose(t):
    bg.inputs[1].default_value=1; w=world(t); [setattr(o,"hide_render",w!="eng") for o in EO]; [setattr(o,"hide_render",w=="eng") for o in BO]
    if w=="eng":
        ROT.rotation_euler.z=-t*2.3; FIRE.node_tree.nodes["NO"].inputs["W"].default_value=t*1.3; FIR2.node_tree.nodes["NO"].inputs["W"].default_value=9+t*1.9; b=1+.12*math.sin(t*17)+.08*math.sin(t*31); bset(FIRE,.95*b); bset(FIR2,1.45*b)
        for l in FLS: l.energy=13*b
        return
    BLD.rotation_euler.z=math.radians(-16+30*E((t-X1)/3.2)-26*E((t-FLM+.4)/2.2)+34*E((t-CRY)/3.5))
    g=.93*E((t-GLS)/.9)*(1-E((t-FLM+.55)/.9))+.97*E((t-CRY-.15)/.8)*(1-E((t-X2+.9)/.8)); SHM.node_tree.nodes["GL"].inputs[0].default_value=g
    ins=g>.02; [setattr(o,"hide_render",not ins or t>CRY) for o in INSIDE]; dm=1-.62*E((t-CRY)/.8)*(1-E((t-X2+1.0)/.8)); [setattr(o.data,"energy",e_*dm) for o,e_ in zip(BLL,(95,80,46))]; bg.inputs[1].default_value=dm if w=="bld" else 1
    a=E((t-AIN)/.6)*(1-E((t-FLM-.2)/.8)); [setattr(o,"hide_render",a<.01 or not ins) for o in AT]; bset(AIRG,.85*a)
    for k,o in enumerate(AIR):
        p=PA[0] if k%3 else PA[1]; s=(t*.36+k*.618)%1; reach=E((t-AIN)/1.5); i=s*(len(p)-2); n=int(i); q=V(p[n]).lerp(V(p[n+1]),i-n); d=V(p[min(len(p)-1,n+2)])-V(p[max(0,n-2)]); o.location=q; o.rotation_euler=d.to_track_quat("Z","Y").to_euler(); o.hide_render=a<.05 or s>reach
    jt=E((t-w_("out")+.1)/.5)*(1-E((t-CRY+.2)/.7))
    for o,p,n_,u,k,ph in JET:
        s=(t*1.7+ph)%1; dn=V((1,-.05,0)) if k>=48 else V((1,.1,0)); f=E((t-FLM)/1.2); d=(n_*(1-.86*min(1,s*1.6)*(.35+.65*f))+dn*(.15+1.5*s)*(.4+.6*f)).normalized(); o.location=p+n_*(.03+.26*s*(1-.72*f))+dn*(.42*s*s*(.3+.7*f)); o.rotation_euler=d.to_track_quat("Z","Y").to_euler(); o.scale=(max(.01,1-s*.8),)*3; o.hide_render=jt<.05 or ph>jt
    fl=E((t-FLM-.1)/1.3)*(1-E((t-CRY+.1)/.8)); bset(FILM,.95*fl); FS.hide_render=fl<.01
    h=E((t-w_("wraps")-.15)/1.0)*(1-E((t-CRY+.2)/.8)); HL.data.energy=95*h
    for o,p,ph,v in STR:
        s=(t*.55*v+ph)%1; i=s*(len(p)-2); n=int(i); q=V(p[n]).lerp(V(p[n+1]),i-n); d=V(p[n+1])-V(p[n]); o.location=q; o.rotation_euler=d.to_track_quat("Z","Y").to_euler(); o.scale=(min(1,s*8,(1-s)*8),)*3; o.hide_render=h<.03 or ph>h
    c=E((t-CRY-.3)/2.4); LATM.node_tree.nodes["CLIP"].inputs[1].default_value=-.1+(H+.2)*c; LAT.hide_render=c<.01 or t>X2-.15 or g<.05
def e(x,y,z): return V((x,200+y,z))
SHOTS=[(0,e(-3.6,-15.5,2.2),e(-2.6,-13.0,1.7),e(0,0,.2),e(.1,0,.15),50,2.8,e(0,-.6,0)),
 (w_("the")-.40,e(7.6,.2,3.0),e(6.9,3.0,2.5),e(.7,2.4,.2),e(.9,4.7,.2),50,3.0,e(1.2,3.5,.2)),
 (w_("hotter")+.1,e(5.2,4.0,1.9),e(3.9,6.1,.9),e(1.1,6.0,.15),e(1.15,6.35,.1),50,2.8,e(1.4,5.8,.1)),
 (X1,V((-2.2,-7.6,2.7)),V((-1.6,-7.0,2.4)),V((0,0,1.05)),V((0,0,1.05)),50,2.8,V((0,-.3,1.2))),
 (AIN-.35,V((-1.5,-6.6,1.6)),V((-1.2,-6.1,2.1)),V((0,0,.85)),V((-.02,0,1.45)),50,2.8,V((0,-.2,1.2))),
 (FLM-.35,V((-2.2,-6.0,2.2)),V((-1.4,-5.2,2.5)),V((-.05,0,1.45)),V((0,0,1.55)),50,2.8,V((-.1,-.3,1.4))),
 (CRY-.30,V((.8,-6.3,2.1)),V((1.4,-5.5,1.8)),V((0,0,1.30)),V((0,0,1.35)),50,2.8,V((0,-.2,1.4))),
 (X2,e(3.6,-6.5,4.2),e(-3.6,-15.5,2.2),e(.4,1.0,.6),e(0,0,.2),50,2.8,e(0,-.6,0))]
TR=[0,1.5,1.2,0,1.2,1.2,1.3,0]
def pa(i,t): s=SHOTS[i]; t1=SHOTS[i+1][0] if i+1<len(SHOTS) else TOTAL; u=min(1,max(0,(t-s[0])/(t1-s[0]))); u=(E(u/.62) if i==len(SHOTS)-1 else .7*u+.3*u*u*(3-2*u)); return s[1].lerp(s[2],u),s[3].lerp(s[4],u),s[5],s[6],s[7]
def shot(t):
    i=max(k for k in range(len(SHOTS)) if SHOTS[k][0]<=t); c,g,l,f,fo=pa(i,t); T=TR[i]
    if T and t<SHOTS[i][0]+T: w=E((t-SHOTS[i][0])/T); q=pa(i-1,SHOTS[i][0]-1e-3); c=q[0].lerp(c,w); g=q[1].lerp(g,w); l=q[2]+(l-q[2])*w; f=q[3]+(f-q[3])*w; fo=q[4].lerp(fo,w)
    return c,g,l,f,fo
def cam(t): c,g,l,f,fo=shot(t); camera(c,g,l,f,fo)
MOV=[ROT,BLD]+AIR+[j[0] for j in JET]+[s[0] for s in STR]
def key(fr,ob):
    for o in ob+[sc.camera]: o.keyframe_insert("location",frame=fr); o.keyframe_insert("rotation_euler",frame=fr)
    sc.camera.data.dof.keyframe_insert("focus_distance",frame=fr)
r=sc.render; r.use_motion_blur=True; r.motion_blur_shutter=.45; bpy.context.preferences.edit.keyframe_new_interpolation_type="LINEAR"
def anchors(t):
    pose(t); cam(t); bpy.context.view_layer.update()
    def Q_(v): q=w2c(sc,sc.camera,V(v)); return [round(q.x*1080,1),round((1-q.y)*1920,1)]
    p,n_,_,_=[h for h in HOLES if h[3]==52][9]; return {"fire":Q_(ENG.matrix_world@V((1.45*math.cos(math.radians(12)),1.45*math.sin(math.radians(12)),-5.6))),"blades":Q_(ENG.matrix_world@V((1.55*math.cos(math.radians(38)),1.55*math.sin(math.radians(38)),-6.95))),"hole":Q_(BLD.matrix_world@p),"film":Q_(BLD.matrix_world@V((-.55,-.25,2.35))),"root":Q_(BLD.matrix_world@V((.1,-.3,-.9)))}
def rend(t,p,n):
    for o in MOV+[sc.camera]: o.animation_data_clear()
    sc.camera.data.animation_data_clear(); h=.5/FPS; ob=[ROT] if world(t)=="eng" else [BLD]; t0,t1=max(0,t-h),min(TOTAL,t+h)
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
