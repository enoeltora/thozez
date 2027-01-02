import sys; sys.path.insert(0,"/home/claude/eye")
from model import *
import json
from mathutils import Euler
from bpy_extras.object_utils import world_to_camera_view as w2c
A=sys.argv[sys.argv.index("--")+1:]; MODE=A[0]; D_="/home/claude/eye/"; FPS=24; TOTAL=27.75
WORDS=json.load(open(D_+"narration_words.json"))
def w_(k,i=0): return [w[1] for w in WORDS if w[0].lower().strip(".,?:'")==k][i]
EVE=w_("even")-.2; SO=w_("so")-.15; INV=w_("invisible")-.2; WHN=w_("when",1)-.2; FOL=w_("laser",1)-.15; EAC=w_("each")-.2; TOO=w_("too")-.05; PAU=w_("paused")-.25; IT=w_("it",3)-.2
IT=[w[1] for w in WORDS if w[0]=="It"][0]-.2
# small quick jumps (bigger than real, so that you can see them)
R=random.Random(3); JP=[]; t=.9; g=(0.,0.)
while t<TOTAL:
    big=1.0 if t<SO else (.6 if t<WHN else (1.35 if t<EAC else (.45 if t<TOO-.6 else .8))); 
    JP.append((t,(R.uniform(-.105,.105)*big,R.uniform(-.105,.105)*big))); t+=R.uniform(.34,.75) if t<SO else R.uniform(.5,.95)
JP=[j for j in JP if not TOO-.25<j[0]<IT+.1]+[(TOO,(.10,.47)),(IT-.15,(.0,.02))]; JP.sort()
def gaze(t):
    g=V((0,0)); 
    for a,b in JP:
        if t<a: break
        q=V(b); g=g.lerp(q,E((t-a)/(.07 if b[1]<.4 else .16)))
    return g.x+.010*math.sin(t*2.1),g.y+.010*math.sin(t*1.7+1)
L0=FOL-2.0; L0=WHN+.35     # the laser works from here
def lon(t): return E((t-L0)/.3)*(1-E((t-PAU+.45)/.18)*(1-E((t-IT-.25)/.3)))*(1-E((t-TOTAL+.75)/.5))
HZ_=7.
def idx(t): return int(max(0,(t-L0))*HZ_)
def pose(t):
    gx,gy=gaze(t); EYE.rotation_euler=(gx,gy,0); M_=Euler((gx,gy,0)).to_matrix(); HR.rotation_euler=(0,0,.15*math.sin(t*.8))
    ho=E((t-INV-.9)/.6)*(1-E((t-EAC)/.6)*.0)*(1-E((t-TOTAL+1.0)/.6)); estr(HUD,3.2*ho*(1 if not TOO+.1<t<IT else .8+.5*math.sin(t*9))); [setattr(o,'hide_render',ho<.03) for o in HKS]
    ir=E((t-INV-.3)/.7)*(1-E((t-TOTAL+1.0)/.7)); estr(IRL,9*ir); fo=ir*(1-.75*E((t-WHN)/.8)); bset(IRB,.30*fo*(.8+.2*math.sin(t*7)))
    pc=M_@V((0,0,AP-.05))
    for o,a in CONES: o.hide_render=fo<.03; place(o,V((RR_*math.cos(a),RR_*math.sin(a),ZR-.06)),pc+V((.10*math.cos(a),.10*math.sin(a),0)))
    i=idx(t); k=ORD[i%61]; k0=ORD[max(0,i-1)%61]; ph=(max(0,t-L0)*HZ_)%1; w=E(ph/.35); q=V(PTS[k0]).lerp(V(PTS[k]),w); T=M_@onc(q.x,q.y,.004)
    on=lon(t); far=E((t-TOO)/.16)*(1-E((t-IT+.15)/.2)); 
    if far>0 and t>TOO: T=T.lerp(V((0.28,0,AP-.06)),0) 
    pu=on*(.55+.45*math.sin(math.pi*min(1,max(0,(ph-.25)/.75)))); dx,dy=T.x,T.y; P2=M2+V((0,dy*.28,0)); pts=[(SRC,M1),(M1,P2),(P2,T)]
    for (o,c),(a,b) in zip(BE,pts): place(o,a,b); place(c,a,b); o.hide_render=c.hide_render=on<.03
    bset(LAS,1.5*pu); bset(LSC,2.4*pu); G2.rotation_euler=(0,0,-dx*.42); G1.rotation_euler=(0,0,dy*.42)
    HIO.location=T+V((0,0,.07)); HIT.energy=1.1*pu; HIO.hide_render=on<.03
    for j,o in enumerate(SPO): o.hide_render=True
    for j in range(min(i+1,61*3)):
        tb=L0+(j+.45)/HZ_; age=t-tb; o=SPO[ORD[j%61]]
        if age<0 or not lon(tb)>.5: continue
        h=math.exp(-age*3.2); fad=1-E((t-TOTAL+1.2)/.9)
        if fad<.02: continue
        o.hide_render=False; o.color=(.35+.65*h,.55-.35*h,.85-.75*h,(.10+2.8*h)*fad)
SHOTS=[(0,V((-.75,-2.5,4.45)),V((-.45,-2.25,4.1)),V((0,-.06,.80)),V((0,-.05,.84)),50,4.,V((0,-.25,.95))),
 (EVE+.3,V((-.8,-1.75,3.25)),V((-1.1,-1.75,3.0)),V((0,-.02,.90)),V((0,-.02,.90)),50,4.5,V((0,-.2,.9))),
 (SO,V((-5.4,-10.6,4.6)),V((-4.6,-10.0,4.0)),V((-.55,0,2.45)),V((-.5,0,2.35)),50,7.,V((-.3,-.3,2.0))),
 (INV+.25,V((-2.5,-5.3,2.3)),V((-1.9,-4.9,2.6)),V((-.05,0,1.95)),V((0,0,1.75)),50,5.,V((-.1,-.4,1.6))),
 (WHN,V((-3.3,-4.9,3.1)),V((-3.1,-5.1,3.3)),V((-.60,0,4.10)),V((-.55,0,3.95)),50,5.,V((-.6,-.1,4.05))),
 (FOL,V((-2.9,-6.9,3.0)),V((-2.4,-6.3,2.9)),V((-.25,0,2.35)),V((-.15,0,2.0)),50,6.,V((0,-.1,1.6))),
 (EAC,V((-1.1,-2.0,1.95)),V((-.8,-1.8,2.05)),V((0,-.02,1.02)),V((0,-.02,1.0)),50,5.,V((0,-.12,1.06))),
 (TOO-.9,V((-2.0,-4.2,3.1)),V((-1.8,-4.4,3.3)),V((.02,0,1.15)),V((.05,0,1.2)),50,4.5,V((0,-.2,1.0))),
 (IT+.1,V((-1.0,-2.5,4.0)),V((-.75,-2.5,4.45)),V((0,0,.90)),V((0,-.06,.80)),50,4.,V((0,-.25,.95)))]
TR=[0,1.5,1.6,1.5,1.5,1.3,1.5,1.3,1.5]
def pa(i,t): s=SHOTS[i]; t1=SHOTS[i+1][0] if i+1<len(SHOTS) else TOTAL; u=min(1,max(0,(t-s[0])/(t1-s[0]))); u=.7*u+.3*u*u*(3-2*u); return s[1].lerp(s[2],u),s[3].lerp(s[4],u),s[5],s[6],s[7]
def shot(t):
    i=max(k for k in range(len(SHOTS)) if SHOTS[k][0]<=t); c,g,l,f,fo=pa(i,t); T=TR[i]
    if T and t<SHOTS[i][0]+T: w=E((t-SHOTS[i][0])/T); q=pa(i-1,SHOTS[i][0]-1e-3); c=q[0].lerp(c,w); g=q[1].lerp(g,w); l=q[2]+(l-q[2])*w; f=q[3]+(f-q[3])*w; fo=q[4].lerp(fo,w)
    return c,g,l,f,fo
def cam(t): c,g,l,f,fo=shot(t); camera(c,g,l,f,fo)
MOV=[EYE,HR,G1,G2]+[x for p in BE for x in p]+[c for c,_ in CONES]
def key(fr):
    for o in MOV+[sc.camera]: o.keyframe_insert("location",frame=fr); o.keyframe_insert("rotation_euler",frame=fr)
    for o in MOV[4:]: o.keyframe_insert("scale",frame=fr)
    sc.camera.data.dof.keyframe_insert("focus_distance",frame=fr)
r=sc.render; r.use_motion_blur=True; r.motion_blur_shutter=.45; bpy.context.preferences.edit.keyframe_new_interpolation_type="LINEAR"
def anchors(t):
    pose(t); cam(t); bpy.context.view_layer.update()
    def Q_(v): q=w2c(sc,sc.camera,V(v)); return [round(q.x*1080,1),round((1-q.y)*1920,1)]
    M_=EYE.matrix_world
    return {"pupil":Q_(M_@V((.10,0,AP-.02))),"ring":Q_((.60,-.55,ZR)),"m1":Q_(M1+V((.05,-.3,.1))),"m2":Q_(M2+V((.12,-.25,.12))),"cor":Q_(M_@onc(.22,-.1)),"eye":Q_(M_@V((.15,0,AP)))}
def rend(t,p,n):
    for o in MOV+[sc.camera]: o.animation_data_clear()
    sc.camera.data.animation_data_clear(); h=.5/FPS
    pose(max(0,t-h)); cam(max(0,t-h)); key(9); old=[o.rotation_euler.copy() for o in MOV+[sc.camera]]; x=min(TOTAL,t+h); pose(x); cam(x)
    for o,q in zip(MOV+[sc.camera],old): e=o.rotation_euler.copy(); e.make_compatible(q); o.rotation_euler=e
    key(11)
    pose(t); sc.frame_set(10); sc.cycles.seed=n; sc.render.filepath=p; bpy.ops.render.render(write_still=True)
if MODE=="bad":
    L=[]
    for fi in range(int(TOTAL*FPS)):
        t=fi/FPS; h=.5/FPS; rt=MOV[4:]; pose(max(0,t-h)); a=[(o.hide_render,o.rotation_euler.copy()) for o in rt]; pose(min(TOTAL,t+h)); d=0
        for (hd,e),o in zip(a,rt):
            if hd or o.hide_render: continue
            m=Euler([(p+q)/2 for p,q in zip(e,o.rotation_euler)]).to_matrix()@V((0,0,1)); w=(e.to_matrix()@V((0,0,1))+o.rotation_euler.to_matrix()@V((0,0,1))).normalized(); d=max(d,math.degrees(m.angle(w)))
        if d>1.2: L.append(fi)
    print("BAD",len(L),*L)
elif MODE=="mask":
    HERO=set(kids(EYE)+[o for o in kids(ROOT) if o.name.split(".")[0] in("cup","crg","stm","sc","scb","rng","led","cam","cl","bl","bb","clm","mt","mr","src","sb","srr")]); w=bpy.data.materials.new("w"); w.use_nodes=True; n=w.node_tree; n.nodes.clear(); e=n.nodes.new("ShaderNodeEmission"); o=n.nodes.new("ShaderNodeOutputMaterial"); n.links.new(e.outputs[0],o.inputs[0])
    for o in list(sc.objects):
        if o.type in("MESH","CURVE") and o not in HERO: bpy.data.objects.remove(o) if o not in MOV and o not in HKS+SPO else None
    for l in [o for o in sc.objects if o.type=="LIGHT"]: l.data.energy=0
    bpy.context.view_layer.material_override=w; sc.render.film_transparent=True; sc.render.resolution_x,sc.render.resolution_y=270,480; sc.cycles.samples=4; sc.cycles.use_denoising=False; sc.cycles.max_bounces=0; sc.render.use_motion_blur=False; sc.render.image_settings.color_mode="RGBA"; os.makedirs(D_+"mask",exist_ok=True)
    RNG_=[o for o in HERO if o.name.split(".")[0] in("rng","led","cam","cl")]
    LATE=[x for x in HKS+SPO]+[c for c,_ in CONES]+[x for p in BE for x in p]
    for fi in range(int(A[1]),int(A[2]),int(A[3]) if len(A)>3 else 1):
        p=f"{D_}mask/m_{fi:05d}.png"
        if os.path.exists(p): continue
        t=fi/FPS; pose(t); cam(t); [setattr(x,"hide_render",True) for x in LATE]; [setattr(x,"hide_render",t<SO+.75 or t>IT+.35) for x in RNG_]; sc.render.filepath=p; bpy.ops.render.render(write_still=True)
elif MODE=="test":
    for a in A[1:]: t=float(a); t0=time.time(); f=int(t*FPS); rend(t,f"{D_}test/t_{t:05.2f}.png",f); json.dump({"v":(0,0),"p":anchors(t)},open(f"{D_}anch/a_{f:05d}.json","w")); print("T",t,round(time.time()-t0,1),flush=True)
else:
    for fi in range(int(A[1]),int(A[2])):
        p=f"{D_}frames/f_{fi:05d}.png"
        if os.path.exists(p): continue
        t=fi/FPS; rend(t,p,fi); json.dump({"v":(0,0),"p":anchors(t)},open(f"{D_}anch/a_{fi:05d}.json","w"))
