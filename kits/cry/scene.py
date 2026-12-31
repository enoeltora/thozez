import sys; sys.path.insert(0,"/home/claude/cry")
from model import *
import json
from bpy_extras.object_utils import world_to_camera_view as w2c
A=sys.argv[sys.argv.index("--")+1:]; MODE=A[0]; D_="/home/claude/cry/"; FPS=24; TOTAL=25.25
WORDS=json.load(open(D_+"narration_words.json"))
def w_(k,i=0): return [w[1] for w in WORDS if w[0].lower().strip(".,?:'")==k][i]
MLTT=w_("first")-.25; SEED=w_("then")-.6; TOU=w_("touches")+.15; RIS=w_("turns")-.1; X1=w_("freezes")-.25; X2=w_("the",2)-.10; CUT=w_("then",1)+.05; WAF=w_("and",2)-.15; PRT=w_("hundreds")-.3
def world(t): return "atm" if X1<=t<X2 else "fur"
FK=kids(FUR); CK=kids(CRY); AK=kids(ATG)+LA; SK=[c for e in SLI for c in kids(e)]; WK=kids(WG); MISC=RIP+[MEN,WIRE]+LG+WL
def setw(w): [setattr(o,"hide_render",w=="atm") for o in FK+CK+SK+WK+MISC]; [setattr(o,"hide_render",w!="atm") for o in AK]
def grown(t):
    if t<MLTT+.9: return 1.85+.10*t
    if t<RIS: return 0
    return LTOT*E((t-RIS+.25)/(X1+1.9-RIS))**.85 if t<X2 else LTOT
def zs(t,k): return LTOT+.75-LN-LC-.075-k*.150     # height of slice k while still in the crystal
def pose(t):
    w=world(t); setw(w)
    if w=="atm":
        u=(t-X1)/(X2-X1); front=4.0+6.5*u
        for o,p,iz,r,ph,l,ix in AT:
            k=E((front-iz-.55*r+.3)/.8); wob=V((math.sin(t*2.6+ph[0])*.10+math.sin(t*4.1+ph[1])*.08,math.sin(t*2.2+ph[2])*.12,math.sin(t*3.1+ph[3])*.10+math.sin(t*4.7+ph[4])*.07-.10)); o.location=p+wob*(1-k); o.color=(1*(1-k)+.30*k,.15*(1-k)+.36*k,.03*(1-k)+.50*k,1.0*(1-k)+.02)
        for o,iz,L,r in BD: k=E((front-iz-.55*r-.35)/.5); o.scale=(1,1,L*max(.01,k)); o.hide_render=k<.02
        return
    MELT.node_tree.nodes["NO"].inputs["W"].default_value=t*.35; HEAT.node_tree.nodes["NO"].inputs["W"].default_value=t*.5
    # melt level and heat
    cold=E((t-MLTT)/.55)*(1-E((t-MLTT-1.0)/2.0)); lv=1-.72*E((t-MLTT)/.7)*(1-E((t-MLTT-1.5)/2.0)); MG.scale=(1,1,lv); bset(MELT,1.35*(1-.93*cold)); bset(HEAT,2.2*(1-.6*cold))
    for o,p,s,r in CHK:
        a=E((t-MLTT-.15-.35*r)/.5); m=E((t-MLTT-1.45-1.25*(1-(p.z+1.0)/1.25)*.5-.5*r)/1.0); o.hide_render=a<.01 or m>.98 or t<MLTT or t>TOU; o.location=p+V((0,0,3.6*(1-a)**2-.35*m)); o.scale=s*max(.01,1-m)
    ck=E((t-MLTT-1.2)/1.8); P(CHU).inputs["Emission Color"].default_value=(1,.16,.02,1); P(CHU).inputs["Emission Strength"].default_value=1.6*ck
    # crystal
    L=grown(t); lift=0
    if t<MLTT+1.0: lift=7.5*E((t-MLTT+.35)/1.1)
    elif t<TOU: L=0; lift=3.4*(1-E((t-SEED)/(TOU-SEED)))+.0
    fin=.75*E((t-X2+.6)/1.4) if t>=X2 else 0
    z=L+lift+fin; CRY.location=(0,0,z); CRY.rotation_euler=(0,0,t*.85)
    # cutting from below: the wire moves up, everything under it is loose slices
    cu=E((t-CUT)/(w_("slices")-.1-CUT)) if t>CUT else 0; zc=.75+(LB)*cu; away=E((t-w_("slices")+.25)/1.0); 
    setcry(max(.002,L-(zc-.75) if t>CUT else L)); CRY.location.z=z+6*away; down=E((t-CUT+.55)/1.2); FUR.location=(0,0,-6.5*down); fh=down>.99; 
    if fh: [setattr(o,"hide_render",True) for o in FK]
    if away>.98: [setattr(o,"hide_render",True) for o in CK]
    MEN.location=(0,0,.012); rr_=float(prof(L))+.012; MEN.scale=(rr_,rr_,1); MEN.hide_render=not(L>.01 and lift<.02 and fin<.01)
    WIRE.location=(0,0,zc); WIRE.hide_render=not(.01<cu<.985)
    for k,o in enumerate(RIP): s=(t-TOU+.05-.22*k)/1.3; o.hide_render=not(0<s<1); o.scale=(.1+1.1*max(0,s),)*2+(1,); o.location=(0,0,.015)
    bset(RIPM,1.2*(1-E((t-TOU-.3)/1.2)))
    fo=E((t-WAF+.05)/1.15)
    for k,e in enumerate(SLI):
        z0=zs(t,k); vis=t>CUT and z0<zc-.03; o=e.children[0]; o.hide_render=not vis or fo>.985; g=E((zc-z0-.03)/.5) if t>CUT else 0; e.location=((.16*math.sin(k*1.3)*g)+(k-8)*.0,-.0,.75+LB/2+(z0-.75-LB/2)*(1+.42*g*1.0)-7.5*fo*(1 if k!=8 else 0)); e.rotation_euler=(math.radians(9)*g*math.sin(k*.9+t*.8),math.radians(9)*g*math.cos(k*.7+t*.7),t*.85)
        if k==8 and fo>.0: o.hide_render=True
    # one slice turns to us and gets its chips
    WG.location=V((0,0,.75+LB/2+.0)).lerp(V((0,-1.5,2.05)),fo); a=fo; WG.rotation_euler=(math.radians(74)*a+math.radians(5)*math.sin(t*1.1)*a,math.radians(12)*a*math.sin(t*.9+.6),(1-a)*t*.85); WG.scale=(.86+.14*a,)*3; [setattr(o,"hide_render",fo<.005) for o in WK]
    WL[0].data.energy=62*fo; WL[1].data.energy=34*fo; p=(t-PRT)*30
    for n,(e,m,ch) in enumerate(DIES):
        on=p>n; [setattr(o,"hide_render",not on or fo<.005) for o in ch]; P(m).inputs["Emission Strength"].default_value=1.3*math.exp(-max(0,p-n)/5) if on else 0
SHOTS=[(0,V((-3.4,-7.6,4.7)),V((-2.2,-6.6,4.0)),V((-.75,0,1.35)),V((-.6,0,1.0)),50,4.,V((0,-.8,.8))),
 (MLTT-.1,V((-1.9,-5.9,4.4)),V((-1.0,-5.2,4.1)),V((0,-.1,-.25)),V((0,-.05,-.15)),50,4.,V((0,-.6,0))),
 (SEED+.1,V((-1.4,-3.8,1.9)),V((-.9,-3.1,1.45)),V((0,0,.28)),V((0,0,.16)),50,4.,V((0,0,.08))),
 (RIS+.25,V((-2.0,-5.6,2.7)),V((-2.9,-7.6,3.5)),V((0,0,.55)),V((0,0,1.25)),50,4.,V((0,-.6,.5))),
 (X1,V((.6,54.2,.6)),V((-.6,54.6,.2)),V((0,60,-.1)),V((0,60,-.75)),50,5.,V((0,59.6,-.3))),
 (X2,V((-1.7,-3.4,4.95)),V((-1.2,-3.3,4.75)),V((0,0,4.35)),V((0,0,4.2)),50,4.,V((0,-.05,4.5))),
 (w_("few")-.2,V((-1.4,-4.4,4.6)),V((-3.2,-8.4,3.6)),V((0,0,3.9)),V((0,0,2.3)),50,4.,V((0,-.4,3.2))),
 (CUT-.1,V((-2.9,-7.3,3.6)),V((-1.6,-6.4,3.7)),V((0,0,2.1)),V((0,0,2.05)),50,4.,V((0,-.8,2))),
 (WAF,V((-1.0,-6.9,2.9)),V((.5,-6.9,2.6)),V((0,-1.2,2.05)),V((0,-1.5,2.05)),50,4.,V((0,-1.5,2.05)))]
TR=[0,1.4,1.4,1.3,0,0,1.0,1.1,1.1]
def pa(i,t): s=SHOTS[i]; t1=SHOTS[i+1][0] if i+1<len(SHOTS) else TOTAL; u=min(1,max(0,(t-s[0])/(t1-s[0]))); u=.7*u+.3*u*u*(3-2*u); return s[1].lerp(s[2],u),s[3].lerp(s[4],u),s[5],s[6],s[7]
def shot(t):
    i=max(k for k in range(len(SHOTS)) if SHOTS[k][0]<=t); c,g,l,f,fo=pa(i,t); T=TR[i]
    if T and t<SHOTS[i][0]+T: w=E((t-SHOTS[i][0])/T); q=pa(i-1,SHOTS[i][0]-1e-3); c=q[0].lerp(c,w); g=q[1].lerp(g,w); l=q[2]+(l-q[2])*w; f=q[3]+(f-q[3])*w; fo=q[4].lerp(fo,w)
    return c,g,l,f,fo
def cam(t): c,g,l,f,fo=shot(t); camera(c,g,l,f,fo)
MOV=[CRY,FUR,WG]+SLI+[x[0] for x in CHK]
def key(fr,ob):
    for o in ob+[sc.camera]: o.keyframe_insert("location",frame=fr); o.keyframe_insert("rotation_euler",frame=fr)
    sc.camera.data.dof.keyframe_insert("focus_distance",frame=fr)
r=sc.render; r.use_motion_blur=True; r.motion_blur_shutter=.45; bpy.context.preferences.edit.keyframe_new_interpolation_type="LINEAR"
def anchors(t):
    pose(t); cam(t); bpy.context.view_layer.update()
    def Q_(v): q=w2c(sc,sc.camera,V(v)); return [round(q.x*1080,1),round((1-q.y)*1920,1)]
    z=CRY.location.z; return {"seed":Q_((.05,-.05,z+.22)),"neck":Q_((.036,0,z-.45)),"melt":Q_((.7,-.5,0)),"wafer":Q_((.6,-1.6,2.6))}
def rend(t,p,n):
    for o in MOV+[x[0] for x in AT]+[sc.camera]: o.animation_data_clear()
    sc.camera.data.animation_data_clear(); h=.5/FPS; ob=[] if world(t)=="atm" else MOV; t0,t1=max(0,t-h),min(TOTAL,t+h)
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
