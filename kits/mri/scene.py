import sys; sys.path.insert(0,"/home/claude/mri")
from model import *
import json
from bpy_extras.object_utils import world_to_camera_view as w2c
A=sys.argv[sys.argv.index("--")+1:]; MODE=A[0]; D_="/home/claude/mri/"; FPS=24; TOTAL=23.5
WORDS=json.load(open(D_+"narration_words.json"))
def w_(k,i=0): return [w[1] for w in WORDS if w[0].lower().strip(".,?:'")==k][i]
OPN=w_("noise")-.75; MGO=w_("they")-.5; FLD=w_("inside")-.1; CUR=w_("current")-.1; PSH=w_("every")-.1; TUB=w_("whole")-.3; END=w_("so",1)-.35
COVK=kids(COVER); MAGK=kids(MAGN); GRK=kids(GRAD); TABK=kids(TAB)
BASEP={o.name:p for o,p,_ in CO}
def pulse(t): # current on/off: soft square wave, slow in the explanation, faster later
    f=1.35 if t<PSH else (1.55 if t<TUB else 3.2); return .5+.5*math.tanh(5*math.sin(2*math.pi*f*(t-CUR)))
def amp(t): return E((t-PSH)/.6)*(1-E((t-END-.6)/1.2))
def pose(t):
    c=min(1,max(0,(t-OPN)/1.9))*(1-min(1,max(0,(t-END-.1)/1.9))); COVER.location=(12*E((c-.36)/.64),0,3.3*E(c/.48)); [setattr(o,"hide_render",c>.995) for o in COVK]; TAB.location=(13*E((c-.0)/.62),0,0); [setattr(o,"hide_render",c>.62) for o in TABK]
    m=min(1,max(0,(t-MGO)/1.9))*(1-min(1,max(0,(t-END+1.0)/1.7))); MAGN.location=(15*E((m-.36)/.64),0,-3.3*E(m/.48)); [setattr(o,"hide_render",m>.995) for o in MAGK]
    on=E((t-CUR)/.4)*(1-E((t-END-.2)/1.0)); p=pulse(t) if t>CUR else 0; a=amp(t); hum=E((t-.3)/.3)*(1-E((t-OPN)/.6)); 
    glow=max(on*(.08+.92*p),0); bset(CGL,1.5*glow); [setattr(o,"hide_render",glow<.02) for o in CGO+FGL]
    # shaking: exaggerated, soft
    q=math.sin(2*math.pi*(3.1 if t<TUB else 6.2)*t); sx=a*.016*q*(1.5 if t>TUB else 1)
    GRAD.scale=(1+sx,1-sx,1); GRAD.location=(0,0,0)
    for (o,pt,s),g in zip(CO,CGO):
        k=(1 if s else -1)*a*.050*(p*2-1)*(1.2 if t>TUB else 1)
        sp=o.data.splines[0]; P_=np.array(pt); r=np.hypot(P_[:,0],P_[:,1]); f=(r+k)/r; u=np.linspace(0,1,len(P_)); f=1+(f-1)*np.sin(np.pi*np.clip(u*1.0+.0,0,1))**.3; Q=np.c_[P_[:,0]*f,P_[:,1]*f,P_[:,2],np.ones(len(P_))].astype(np.float32).ravel(); sp.points.foreach_set("co",Q); o.data.update_tag(); g.data.splines[0].points.foreach_set("co",Q); g.data.update_tag()
    b=E((t-FLD)/.6)*(1-E((t-PSH-1.6)/.8)); bset(BFL,.55*b*(.8+.2*math.sin(t*5))); [setattr(o,"hide_render",b<.02) for o in BL]
    w=E((t-TUB-.2)/.5)*(1-E((t-END-.4)/.8)); w0=hum*.8
    for i,o in enumerate(WV):
        u=((t*.75)+i/4)%1; e_=max(w,w0); o.location=(0,0,1.32+1.5*u); s_=1.08+.75*u; o.scale=(s_,s_,1); o.hide_render=e_*(1-u)*min(1,u*8)<.03 or i>3
    bset(WAV,.45*max(w,w0)); estr(RING,3+3*math.sin(t*2.2)**2)
    pc=E((t-w_("sound")+.2)/1.2); bset(PIC,1.1*pc); SCR.location=(0,-1.35,.20); SCR.scale=(.46,.46,.46)
    for k,o in enumerate(PL): o.hide_render=pc<.02 or k/9>E((t-w_("sound")+.2)/2.2)*1.15
SHOTS=[(0,V((-3.6,-12.6,1.6)),V((-1.6,-10.6,1.0)),V((0,-1,.75)),V((0,-.6,.55)),50,5.,V((0,-1.2,.4))),
 (OPN,V((-3.2,-9.6,3.0)),V((-3.6,-8.8,3.2)),V((0,-.2,0)),V((0,0,0)),50,5.,V((0,-1,.3))),
 (MGO+.3,V((-4.2,-7.4,3.6)),V((-4.8,-6.2,3.4)),V((0,.35,0)),V((0,.5,0)),50,4.5,V((-.9,-.6,.7))),
 (CUR-.2,V((-4.4,-4.4,3.2)),V((-4.2,-3.2,3.1)),V((-.5,.2,.35)),V((-.6,.3,.45)),50,4.,V((-1.05,-.2,1.05))),
 (PSH+.2,V((-3.5,-2.9,3.1)),V((-3.0,-3.1,3.3)),V((-.75,.1,.65)),V((-.75,.0,.68)),50,3.8,V((-1.05,-.2,1.05))),
 (TUB-.1,V((-4.6,-8.2,3.4)),V((-3.4,-9.6,2.9)),V((0,-.1,0)),V((0,-.4,0)),50,5.,V((-.4,-1,.6))),
 (END-.1,V((-1.8,-10.6,1.5)),V((-.5,-9.6,.8)),V((0,-1,.2)),V((0,-1,.12)),50,5.,V((0,-1.2,.2)))]
TR=[0,1.4,1.4,1.4,1.2,1.5,1.7]
def pa(i,t): s=SHOTS[i]; t1=SHOTS[i+1][0] if i+1<len(SHOTS) else TOTAL; u=min(1,max(0,(t-s[0])/(t1-s[0]))); u=.7*u+.3*u*u*(3-2*u); return s[1].lerp(s[2],u),s[3].lerp(s[4],u),s[5],s[6],s[7]
def shot(t):
    i=max(k for k in range(len(SHOTS)) if SHOTS[k][0]<=t); c,g,l,f,fo=pa(i,t); T=TR[i]
    if T and t<SHOTS[i][0]+T: w=E((t-SHOTS[i][0])/T); q=pa(i-1,SHOTS[i][0]-1e-3); c=q[0].lerp(c,w); g=q[1].lerp(g,w); l=q[2]+(l-q[2])*w; f=q[3]+(f-q[3])*w; fo=q[4].lerp(fo,w)
    return c,g,l,f,fo
def cam(t): c,g,l,f,fo=shot(t); camera(c,g,l,f,fo)
MOV=[COVER,MAGN,GRAD,TAB]+WV
def key(fr):
    for o in MOV+[sc.camera]: o.keyframe_insert("location",frame=fr); o.keyframe_insert("rotation_euler",frame=fr); o.keyframe_insert("scale",frame=fr)
    sc.camera.data.dof.keyframe_insert("focus_distance",frame=fr)
r=sc.render; r.use_motion_blur=True; r.motion_blur_shutter=.45; bpy.context.preferences.edit.keyframe_new_interpolation_type="LINEAR"
def anchors(t):
    pose(t); cam(t); bpy.context.view_layer.update()
    def Q_(v): q=w2c(sc,sc.camera,V(v)); return [round(q.x*1080,1),round((1-q.y)*1920,1)]
    m=SC.matrix_world; P3=lambda a,r,z: Q_(m@V((r*math.cos(math.radians(a)),r*math.sin(math.radians(a)),z))); return {"coil":P3(135,1.50,.62),"magnet":P3(120,2.2,.93),"field":P3(100,1.56,1.6),"tube":P3(110,1.3,1.0)}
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
