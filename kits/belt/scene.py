import sys; sys.path.insert(0,"/home/claude/pen")
from kit3 import *
import json,time,subprocess
from bpy_extras.object_utils import world_to_camera_view as w2c
A=sys.argv[sys.argv.index("--")+1:]; MODE=A[0]; D_="/home/claude/belt/"; FPS=30; TOTAL=23.6
WORDS=json.load(open(D_+"narration_words.json"))
def w_(k,i=0): return [w[1] for w in WORDS if w[0].lower().strip(".,?:")==k][i]
bg=studio_env(base=(.030,.028,.038),boxes=[(-70,30,32,22,5.5,(1,.90,.80),8),(178,12,7,60,2.2,(1,.95,.9),5),(75,20,10,45,7,(.90,.94,1),5),(160,60,45,16,3,(1,.9,.86),12),(10,-35,60,14,.9,(.86,.88,1),20),(-40,-28,38,16,3.4,(1,.90,.86),14),(120,-22,16,30,1.8,(1,.93,.9),10)])
CHR=M("chr",(.90,.86,.82),.13,1,smudge=.05); STEEL=M("steel",(.70,.65,.60),.27,1,smudge=.07); DST=M("dst",(.30,.28,.28),.34,1,smudge=.025); BLK=M("blk",(.012,.011,.012),.42,coat=.15,bump=(60,.08)); IVO=M("ivo",(.80,.77,.73),.34,coat=.35); ROT=M("rot",(.82,.014,.008),.25,coat=.8,edge=.5,emit=.10); LEA=M("lea",(.34,.150,.075),.46,coat=.12,bump=(38,.22)); PIL=M("pil",(.66,.60,.54),.8,bump=(120,.12)); GEAR=M("gear",(.74,.71,.68),.36,coat=.4)
# ---- belt cloth: ribs, cream edge lines and a stitched bar that shows the movement
SCR=[]
def cloth(n):
    m=M(n,(.56,.006,.010),.62); t=m.node_tree; N=t.nodes.new; L=t.links.new; b=t.nodes["Principled BSDF"]; uv=N("ShaderNodeUVMap"); uv.uv_map="uv"; sp=N("ShaderNodeSeparateXYZ"); L(uv.outputs[0],sp.inputs[0]); ad=N("ShaderNodeMath"); ad.operation="ADD"; L(sp.outputs[1],ad.inputs[0]); SCR.append(ad)
    def mt(op,a,b_=None):
        q=N("ShaderNodeMath"); q.operation=op
        for i,v in enumerate((a,b_)):
            if v is None: continue
            if hasattr(v,"links"): L(v,q.inputs[i])
            else: q.inputs[i].default_value=v
        return q.outputs[0]
    rib=mt("SINE",mt("MULTIPLY",ad.outputs[0],150.)); fr=mt("FRACT",mt("MULTIPLY",ad.outputs[0],1/.62)); u=mt("ABSOLUTE",mt("SUBTRACT",sp.outputs[0],.5)); bar=mt("MULTIPLY",mt("LESS_THAN",fr,.05),mt("LESS_THAN",u,.26)); ed=mt("MULTIPLY",mt("GREATER_THAN",u,.40),mt("LESS_THAN",u,.425)); k=mt("MAXIMUM",bar,ed)
    mx=N("ShaderNodeMix"); mx.data_type="RGBA"; mx.inputs[6].default_value=(.56,.006,.010,1); mx.inputs[7].default_value=(.86,.78,.70,1); L(k,mx.inputs[0]); L(mx.outputs[2],b.inputs["Base Color"]); bp=N("ShaderNodeBump"); bp.inputs["Strength"].default_value=.35; bp.inputs["Distance"].default_value=.004; L(rib,bp.inputs["Height"]); L(bp.outputs[0],b.inputs["Normal"]); b.inputs["Sheen Weight"].default_value=.3; return m
CL1=cloth("belt")
def ribbon(n,pts,wdir,wid,mat,th=.018,par=None,nu=6):
    """strip along pts, width vector per point"""
    vs,fs,uvs=[],[],[]; l=0; P=[Vector(p) for p in pts]
    for i,p in enumerate(P):
        if i: l+=(p-P[i-1]).length
        w=(wdir(i) if callable(wdir) else Vector(wdir)).normalized()
        for k in range(nu+1): vs.append(p+w*wid*(k/nu-.5)); uvs.append((k/nu,l))
    for i in range(len(P)-1):
        for k in range(nu): a=i*(nu+1)+k; fs.append((a,a+1,a+nu+2,a+nu+1))
    o=obj(n,vs,fs,mat,60,par); u=o.data.uv_layers.new(name="uv")
    for lp in o.data.loops: u.data[lp.index].uv=uvs[lp.vertex_index]
    s=o.modifiers.new("s","SOLIDIFY"); s.thickness=th; s.offset=0; return o
def extr(n,pl,y0,y1,mat,par=None,b=.008):
    k=len(pl); o=obj(n,[(x,y0,z) for x,z in pl]+[(x,y1,z) for x,z in pl],[tuple(range(k))]+[tuple(range(2*k-1,k-1,-1))]+[(i,i+k,(i+1)%k+k,(i+1)%k) for i in range(k)],mat,35,par)
    bm=__import__("bmesh").new(); bm.from_mesh(o.data); __import__("bmesh").ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); return bev(o,b) if b else o
def lathey(n,pr,mat,par=None,N=128,e=.008): o=lathe(n,pr,mat,par,N,e); o.rotation_euler=(-math.pi/2,0,0); return o   # local z -> +y
# ================= the reel, axis along y, front = -y =================
REEL=empty("reel"); REEL.location=(0,0,1.0); G={k:empty(k,REEL) for k in("gear","spool","cup")}; SP=empty("spin",G["spool"])
NT=12; RI,RO=.80,.90
def gr(a):
    f=(a%30)/30; return RI if f<.10 else RI+(RO-RI)*(f-.10)/.90       # face at f=0, ramp grows outward to the next face
def ggear(n,y0,y1,mat,par):
    K=720; vs=[]
    for j in range(K):
        d=360*j/K+1e-4; a=math.radians(d); r=gr(d); vs+=[(r*math.cos(a),y0,r*math.sin(a)),(1.02*math.cos(a),y0,1.02*math.sin(a)),(1.02*math.cos(a),y1,1.02*math.sin(a)),(r*math.cos(a),y1,r*math.sin(a))]
    o=obj(n,vs,[(j*4+k,j*4+(k+1)%4,((j+1)%K)*4+(k+1)%4,((j+1)%K)*4+k) for j in range(K) for k in range(4)],mat,25,par); return bev(o,.006,2)
ggear("ring",-.11,.11,GEAR,G["gear"])
pl=[(-1.12,-1.12),(1.12,-1.12),(1.12,1.12),(-1.12,1.12)]
def plate(n,y,mat,par,hole=1.0):
    K=96; vs=[]
    for j in range(K):
        a=2*math.pi*j/K; c,s=math.cos(a),math.sin(a); q=1.10/max(abs(c),abs(s)); q=min(q,1.34)
        for y_ in(y,y+.05): vs+=[(hole*c,y_,hole*s),(q*c,y_,q*s)]
    fs=[]
    for j in range(K): k=(j+1)%K; a,b=j*4,k*4; fs+=[(a,a+1,b+1,b),(a+2,b+2,b+3,a+3),(a+1,a+3,b+3,b+1),(a,b,b+2,a+2)]
    return bev(obj(n,vs,fs,mat,30,par),.008)
plate("pf",.12,DST,G["gear"],.78)
for x in(-1,1):
    for z in(-1,1): lathey(f"bo{x}{z}",[(0,0),(.07,0),(.085,.02),(.085,.06),(0,.06)],CHR,G["gear"],6).location=(x*.93,.055,z*.93)
# spool: disc that carries the weight, hub, wound belt, rear flange
lathey("disc",[(0,.09),(.70,.09),(.735,.10),(.735,.15),(0,.15)],STEEL,SP); lathey("hub",[(0,-.02),(.10,-.02),(.115,0),(.115,.10),(0,.10)],CHR,SP); lathey("hub2",[(0,-.05),(.055,-.05),(.055,-.02),(0,-.02)],DST,SP)
for k in range(5): a=math.radians(200+k*32); lathey(f"dh{k}",[(0,.082),(.045,.082),(.05,.092),(0,.092)],BLK,SP).location=(.52*math.cos(a),0,.52*math.sin(a))
lathey("core",[(0,.15),(.20,.15),(.20,1.36),(0,1.36)],DST,SP); lathey("fl2",[(0,1.36),(.70,1.36),(.735,1.37),(.735,1.42),(0,1.42)],STEEL,SP)
def spiral(t0,r0,r1,turns,K=700): return [((r0+(r1-r0)*i/K)*math.cos(t0+2*math.pi*turns*i/K),0,(r0+(r1-r0)*i/K)*math.sin(t0+2*math.pi*turns*i/K)) for i in range(K+1)]
ROLL=ribbon("roll",[(x,.76,z) for x,_,z in spiral(-2*math.pi*13,.22,.62,13,1100)],(0,1,0),1.12,CL1,.020,SP,4)      # ends at angle 0 radius .62
EXIT=ribbon("exit",[(.63+.0*z,.76,z) for z in np.linspace(-.02,4.5,40)],(0,1,0),1.12,CL1,.020,G["spool"],6)
# spring cup, opening to the front
lathey("cupb",[(0,1.80),(.80,1.80),(.80,1.46),(.76,1.46),(.76,1.76),(0,1.76)],IVO,G["cup"],128,.012); SPG=ribbon("spg",[(x,1.61,z) for x,_,z in spiral(0,.14,.70,7,600)],(0,1,0),.24,CHR,.012,G["cup"],1); lathey("cc",[(0,1.44),(.12,1.44),(.12,1.76),(0,1.76)],DST,G["cup"])
# the hinged weight
PV=(.52,0.); TIPA=96.; TIPR=.735
def pol(r,a): a=math.radians(a); return (r*math.cos(a),r*math.sin(a))
ol=[(PV[0]+.095*math.cos(a),PV[1]+.095*math.sin(a)) for a in np.linspace(math.radians(-200),math.radians(20),18)]+[pol(.630+.02*(a-20)/50 if a<70 else .65+.08*((a-70)/18)**1.5,a) for a in np.linspace(20,88,24)]+[pol(TIPR,90),pol(TIPR,TIPA),pol(.665,97.),pol(.60,92)]+[pol(.50-.05*math.sin((92-a)/70*math.pi),a) for a in np.linspace(88,24,20)]
WG=empty("wg",SP); WG.location=(PV[0],0,PV[1]); extr("weight",[(x-PV[0],z-PV[1]) for x,z in ol],-.065,.065,ROT,WG,.012); lathey("pin",[(0,-.10),(.040,-.10),(.045,-.09),(.045,.09),(0,.09)],CHR,WG); lathey("pinr",[(.05,-.078),(.066,-.078),(.066,-.064),(.05,-.064)],CHR,WG)
for r,a in((.56,52),(.555,68)): x,z=pol(r,a); lathey("dim",[(0,-.074),(.030,-.074),(.034,-.066),(0,-.066)],CHR,WG,48).location=(x-PV[0],0,z-PV[1])
POST=pol(.24,62); lathey("post",[(0,-.04),(.035,-.04),(.04,-.03),(.04,.09),(0,.09)],CHR,SP,48).location=(POST[0],0,POST[1]); RS=curve("rs",[(0,0,0)]*140,.0075,CHR,SP)
def tipr(b): c,s=math.cos(-b),math.sin(-b); x,z=pol(TIPR,TIPA); dx,dz=x-PV[0],z-PV[1]; X,Z=PV[0]+c*dx-s*dz,PV[1]+s*dx+c*dz; return math.hypot(X,Z),math.degrees(math.atan2(Z,X))
def beta(R):
    lo,hi=0.,.6
    for _ in range(30): m=(lo+hi)/2; lo,hi=(m,hi) if tipr(m)[0]<R else (lo,m)
    return lo
# ================= car =================
CAR=empty("car"); wn=M("win",(1,.62,.36),emit=1.)
t=wn.node_tree; t.nodes.clear(); N=t.nodes.new; e=N("ShaderNodeEmission"); o_=N("ShaderNodeOutputMaterial"); tc=N("ShaderNodeTexCoord"); sp=N("ShaderNodeSeparateXYZ"); mr=N("ShaderNodeMapRange"); mr.inputs[1].default_value=-1; mr.inputs[2].default_value=5; c=N("ShaderNodeValToRGB"); q=c.color_ramp.elements; q[0].color=(.10,.045,.035,1); q[1].color=(.62,.50,.46,1)
for p_,c_ in((.28,(.16,.07,.05)),(.345,(.95,.50,.24)),(.50,(.98,.66,.42))): x=q.new(p_); x.color=(*c_,1)
for a,b in((tc.outputs["Object"],sp.inputs[0]),(sp.outputs[2],mr.inputs[0]),(mr.outputs[0],c.inputs[0]),(c.outputs[0],e.inputs[0]),(e.outputs[0],o_.inputs[0])): t.links.new(a,b)
obj("sky",[(-9,6,-4),(9,6,-4),(9,6,9),(-9,6,9)],[(0,1,2,3)],wn,35,CAR)
def rbox(n,s,loc,mat,b,rot=(0,0,0)): o=box(n,s,loc,mat,rot,b,CAR); o.modifiers["b"].segments=8; return o
rbox("pillar",(1.25,.9,7),(.78,1.02,1.6),PIL,.16,(0,.05,0)); rbox("bez",(.66,.06,.20),(.70,.56,.30),BLK,.03); rbox("bezh",(.52,.03,.07),(.70,.525,.32),DST,.012)
rbox("sill",(9,.8,1.6),(-1,1.7,-.55),BLK,.2)
rbox("back",(1.75,.85,3.0),(-1.55,1.05,.05),LEA,.30,(-.08,0,0)); rbox("bol",(.42,.95,2.6),(-.72,.88,-.05),LEA,.19,(-.08,.03,0)); rbox("head",(1.05,.5,.72),(-1.55,1.18,2.13),LEA,.22,(-.08,0,0))
for x in(-1.8,-1.3): curve("hp",[(x,1.15,1.4),(x,1.17,1.95)],.035,CHR,CAR)
for z in(.35,.85): curve(f"st{z}",[(x,.618+.0*x,z) for x in np.linspace(-2.2,-.98,20)],.008,BLK,CAR)
DR=Vector((.70,.40,2.62)); LOW=Vector((.70,.49,.32)); FAR=Vector((-2.3,-1.35,-1.55)); dd=(FAR-DR).normalized()
wd=(dd.cross(Vector((.25,1,.25))).normalized())
ribbon("run1",[LOW.lerp(DR,k/30) for k in range(31)],(1,0,0),.46,CL1,.016,CAR)
def bend(k): # over the guide bar
    a=k/14; p=DR+Vector((0,-.07*math.sin(math.pi*a),.075*math.sin(math.pi*a))); return p+dd*.16*max(0,a-.5)
ribbon("run2",[bend(k) for k in range(15)]+[DR+dd*(.08+.0+x) for x in np.linspace(.05,5.4,60)],lambda i:Vector((1,0,0)).lerp(wd if wd.x>0 else -wd,E(i/22)),.46,CL1,.016,CAR)
# guide ring: chrome bar in a black loop
curve("gb",[(DR.x-.29,DR.y-.03,DR.z+.035),(DR.x+.29,DR.y-.03,DR.z+.035)],.035,CHR,CAR); lp=[(DR.x+(.24+.10*abs(math.cos(a)))*math.copysign(1,math.cos(a))*abs(math.cos(a))**.35,DR.y+.02,DR.z+.17+.21*math.sin(a)) for a in np.linspace(0,2*math.pi,60)]; curve("gl",lp,.045,BLK,CAR); lathey("gbolt",[(0,0),(.12,0),(.14,.03),(.14,.14),(0,.14)],CHR,CAR).location=(DR.x,DR.y-.02,DR.z+.42)
TNG=empty("tng",CAR); zz=(wd if wd.x>0 else -wd); nn=dd.cross(zz).normalized(); TB=Matrix((zz,nn,-dd)).transposed().to_4x4()
def tb(n,s,l,m_,b): o=box(n,s,l,m_,(0,0,0),b,TNG); return o
tb("t1",(.62,.09,.16),(0,0,.09),BLK,.035); tb("t2",(.62,.09,.10),(0,0,-.10),BLK,.035); tb("t3",(.10,.09,.30),(-.27,0,0),BLK,.03); tb("t4",(.10,.09,.30),(.27,0,0),BLK,.03); tb("t5",(.34,.035,.50),(-.0,0,-.36),CHR,.015); tb("t6",(.16,.045,.12),(0,0,-.46),BLK,.01)
# ================= light and worlds =================
L=[area((-2.6,-1.6,3.6),(0,0,.8),1.4,26,(1,.90,.82)),area((2.6,.6,2.6),(0,0,1.2),.8,60,(.72,.80,1)),area((0,-3.5,1.0),(0,0,1),2.5,14,(1,.85,.8))]
S=bpy.data.lights.new("s","SUN"); S.energy=5.5; S.angle=math.radians(.12); S.color=(1,.72,.46); SO=bpy.data.objects.new("s",S); sc.collection.objects.link(SO); d=Vector((.85,.80,-.55)).normalized(); SO.rotation_euler=d.to_track_quat("-Z","Y").to_euler(); g=empty("g"); g.location=Vector((.0,.6,1.35))-d*13; g.rotation_euler=SO.rotation_euler
for x,y,w,h in [(0,-.75,9,.16),(-4.2,0,6,9),(4.4,0,6,9),(0,4.6,9,6),(0,-4.9,9,6),(-.35,0,.10,7)]: b=box("gb",(w,h,.02),(x,y,0),BLK,par=g); b.visible_camera=False
camera((0,-5,1),(0,0,1),50,2); CAM=sc.camera
def bdrop(n,edge,mid):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N=t.nodes.new; e=N("ShaderNodeEmission"); o=N("ShaderNodeOutputMaterial"); tc=N("ShaderNodeTexCoord"); g=N("ShaderNodeTexGradient"); g.gradient_type="SPHERICAL"; mp=N("ShaderNodeMapping"); mp.vector_type="TEXTURE"; mp.inputs["Scale"].default_value=(4.6,7.0,1); c=N("ShaderNodeValToRGB"); c.color_ramp.interpolation="EASE"; q=c.color_ramp.elements; q[0].color=(*edge,1); q[1].color=(*mid,1)
    for a,b in ((tc.outputs["Object"],mp.inputs[0]),(mp.outputs[0],g.inputs[0]),(g.outputs[0],c.inputs[0]),(c.outputs[0],e.inputs[0]),(e.outputs[0],o.inputs[0])): t.links.new(a,b)
    m.shadow_method="NONE"; q=obj(n,[(-9,-12,0),(9,-12,0),(9,12,0),(-9,12,0)],[(0,1,2,3)],m,par=CAM); q.location=(0,0,-12); return q
BL=bdrop("bl",(.30,.285,.32),(1.0,.97,1.02)); BD=bdrop("bd",(.0022,.002,.0032),(.046,.038,.046))
def kids(o): return [c for k in o.children for c in [k]+kids(k)]
CARO=kids(CAR)+[SO]+[o for o in bpy.data.objects if o.name.startswith("gb") and o.parent==g]; REELO=kids(REEL)
T1=w_("the")-.12; T2=w_("sits")-.05; T3=w_("no")-.10; XF=.22
def world(t): return "room" if t<T1 or t>=T3 else("light" if t<T2 else"dark")
def setw(w):
    room=w=="room"
    for o in CARO: o.hide_render=not room
    for o in REELO: o.hide_render=room
    BL.hide_render=w!="light"; BD.hide_render=w!="dark"; L[0].data.energy=22 if room else 95; L[1].data.energy=30 if room else 60; bg.inputs[1].default_value={"room":.42,"light":.72,"dark":.60}[w]; sc.view_settings.exposure={"room":.05,"light":.0,"dark":-.35}[w]
# ================= motion =================
TL=w_("hooks")+.22     # the moment the hook meets the tooth
VK=[(0,60),(T1,60),(w_("a",1)-.1,150),(w_("spring"),60),(w_("on"),20),(w_("pull",1)-.2,16),(w_("slowly"),50),(w_("free")+.2,50),(w_("yank")-.05,20),(w_("yank")+.35,620),(w_("spin")-.1,620),(w_("throws"),46),(TL-.01,30),(TL,0),(TOTAL,0)]
tt=np.linspace(0,TOTAL,20000); vv=np.interp(tt,[a for a,_ in VK],[b for _,b in VK]); PH=np.concatenate([[0],np.cumsum((vv[1:]+vv[:-1])/2*np.diff(tt))])
RL=RO-.014; BL_=beta(RL); TA=tipr(BL_)[1]; TQ=TL-.75; FACE0=329.6
def final(t): # last part: the tip rides the ramp up to the tooth face; the spool angle follows from that
    u=min(1.,(t-TQ)/(TL-TQ)); a=FACE0-26.4*(1-u); b=beta(min(RL,gr(a%360)-.012)); return a-tipr(b)[1],b
OFF=final(TQ)[0]-float(np.interp(TQ,tt,PH))
def phi(t): return float(np.interp(t,tt,PH))+OFF if t<TQ else final(t)[0]
def swing(t):
    if t>=TQ: return final(t)[1]
    return beta(TIPR+(tipr(final(TQ)[1])[0]-TIPR)*E((t-w_("throws")+.1)/(TQ-w_("throws")+.1))+.005*math.sin(t*9)*E((t-w_("yank"))/.3)*(1-E((t-w_("throws"))/.4)))
def rspring(b):
    a=math.radians(62); x,z=pol(.47,60); dx,dz=x-PV[0],z-PV[1]; c,s=math.cos(-b),math.sin(-b); q=Vector((PV[0]+c*dx-s*dz,-.0,PV[1]+s*dx+c*dz)); p=Vector((POST[0],0,POST[1])); u=(q-p); l=u.length; u.normalize(); p=p+u*.035; l-=.035; n1=Vector((0,1,0)); n2=u.cross(n1)
    for i,pt in enumerate(RS.data.splines[0].points): k=i/139; r=.036*min(1,k*12,(1-k)*12); pt.co=(*(p+u*l*k+(n1*math.cos(k*2*math.pi*7)+n2*math.sin(k*2*math.pi*7))*r),1)
def jolt(t,t0): x=t-t0; return math.exp(-x*9)*math.sin(x*38) if x>0 else 0.
def pull(t): # belt length pulled in the car
    a=.62*E((t-.10)/.42)**1.0; k=min(a,.42); s=k+.012*jolt(t,.36)-.42*E((t-.80)/.45); s+=min(.62*E((t-1.42)/.40),.42)+.012*jolt(t,1.66)
    if t>T3-XF: s=.42*0+min(.62*E((t-T3-.35)/.40),.42)+.012*jolt(t,T3+.59)-.42*E((t-T3-1.15)/.9)+.62*E((t-w_("speed")-.4)/1.6)-.62*E((t-TOTAL+1.15)/1.05)
    return s
def pose(t):
    p=phi(t); lk=.35*jolt(t,TL); SP.rotation_euler=(0,-math.radians(p+lk),0); b=swing(t); WG.rotation_euler=(0,b,0); rspring(b)
    ex=E((t-w_("spring")+.55)/.9)*(1-E((t-w_("tight")-.25)/.95)); G["gear"].location.y=-1.15*ex; G["cup"].location.y=1.25*ex
    G["spool"].location.y=0
    for a in SCR: a.inputs[1].default_value=(-(p*math.pi/180*.63) if T1-XF<=t<T3+0 else -pull(t))
    s=pull(t); TNG.matrix_world=Matrix.Translation(DR+dd*(1.55+s)+nn*0)@TB
def setscroll(t,w): 
    for a in SCR: a.inputs[1].default_value=-pull(t) if w=="room" else -(phi(t)*math.pi/180*.63)
RV=Vector
SHOTS=[(0,(-.95,-5.1,1.95),(-.55,-4.6,1.85),(-.10,.3,1.42),(.02,.3,1.45),50,2.0,.4),
 (T1-.40,(-3.5,-4.6,2.35),(-3.1,-4.5,2.2),(.05,.65,1.02),(.05,.65,1.02),50,4.0,.3),
 (w_("spring")-.75,(-5.2,-6.6,3.0),(-5.4,-6.1,2.8),(.12,.55,1.02),(.12,.55,1.02),42,4.5,.5),
 (w_("on")-.05,(-1.5,-4.2,1.55),(-.7,-3.6,1.35),(.0,0,.90),(.05,0,.93),50,3.2,-.05),
 (w_("pull",1)-.2,(-.5,-3.7,1.3),(.25,-3.6,1.25),(.03,0,.88),(.03,0,.88),50,3.2,-.05),
 (w_("throws")-.45,None,None,None,None,58,3.0,-.05),
 (w_("everything")-.25,(-1.7,-4.6,1.75),(-2.1,-4.9,1.9),(.08,.3,1.0),(.08,.3,1.05),50,3.6,.0),
 (T3-.15,(-.35,-4.4,1.8),(-.95,-5.1,1.95),(.0,.3,1.45),(-.10,.3,1.42),50,2.0,.4)]
a=math.radians(phi(TL)+TA); tp=RV((.80*math.cos(a),0,1+.80*math.sin(a))); print("speed",round((phi(TQ)-phi(TQ-.05))/.05),round((phi(TQ+.05)-phi(TQ))/.05),round((phi(TL)-phi(TL-.05))/.05)); print("lock at",round(math.degrees(a)%360,1),"tip",tp[:])
c0=RV((.35*math.cos(a),0,1+.35*math.sin(a))); SHOTS[5]=(SHOTS[5][0],c0+RV((-.35,-2.75,.25)),tp*.55+c0*.45+RV((-.1,-2.0,.15)),c0+RV((0,0,-.12)),tp*.55+c0*.45+RV((0,0,-.12)),54,3.0,-.05)
TR=.95
def pa(i,t): s=SHOTS[i]; t1=SHOTS[i+1][0] if i+1<len(SHOTS) else TOTAL; u=min(1,max(0,(t-s[0])/(t1-s[0]))); u=.5*u+.5*u*u*(3-2*u); return RV(s[1]).lerp(RV(s[2]),u),RV(s[3]).lerp(RV(s[4]),u),s[5],s[6]
def shot(t):
    i=max(k for k in range(len(SHOTS)) if SHOTS[k][0]<=t); c,g,l,f=pa(i,t)
    if i and t<SHOTS[i][0]+TR: w=E((t-SHOTS[i][0])/TR); q=pa(i-1,SHOTS[i][0]-1e-3); c=q[0].lerp(c,w); g=q[1].lerp(g,w); l=q[2]+(l-q[2])*w; f=q[3]+(f-q[3])*w
    return c,g,l,f
def focus(t,w): return {"room":RV((.2,.35,1.6)),"light":RV((0,.0,1.)),"dark":RV((0,-.05,1.))}[w]
def blur_vec(t):
    if t<.05 or t+1/FPS>=TOTAL: return(0,0)
    a,b=shot(t),shot(t+1/FPS); f=b[2]/36*1920
    def pr(s,p): q=(s[1]-s[0]).to_track_quat("-Z","Y").to_matrix().transposed()@(p-s[0]); return q.x/-q.z,q.y/-q.z
    p=a[1]; x,y=pr(a,p),pr(b,p); return(round(f*(y[0]-x[0]),1),round(-f*(y[1]-x[1]),1))
def anchors(t):
    bpy.context.view_layer.update()
    def P(o,v): q=w2c(sc,CAM,o.matrix_world@RV(v)); return [round(q.x*1080,1),round((1-q.y)*1920,1)]
    a=math.radians(phi(TL)+TA); x,z=pol(.56,60); return {"spool":P(G["spool"],(-.45,.6,.42)),"spring":P(G["cup"],(-.45,1.5,.2)),"weight":P(WG,(x-PV[0],-.07,z-PV[1])),"tooth":P(G["gear"],(.85*math.cos(a+.05),-.11,.85*math.sin(a+.05)))}
setup(smp=int(os.environ.get("SMP","6")))
def rend(t,p):
    pose(t); c,g_,l,f=shot(t); near=[(T,a,b) for T,a,b in((T1,"room","light"),(T2,"light","dark"),(T3,"dark","room")) if abs(t-T)<XF]
    def one(w,q): camera(c,g_,l,f,focus(t,w)); [setattr(o,"scale",(l and 50/l*1.33,50/l*1.33,1)) for o in(BL,BD)]; setw(w); setscroll(t,w); sc.render.filepath=q; bpy.ops.render.render(write_still=True)
    if near:
        T,a,b=near[0]; k=E((t-T+XF)/(2*XF)); ims=[p[:-4]+f"_{i}_.png" for i in(0,1)]; one(a,ims[0]); one(b,ims[1]); subprocess.run(["python3",D_+"mixim.py",*ims,str(k),p],check=True); [os.remove(q) for q in ims]
    else: one(world(t),p)
if MODE=="test":
    for a in A[1:]: t=float(a); t0=time.time(); rend(t,f"{D_}test/t_{t:05.2f}.png"); json.dump({"v":(0,0),"p":anchors(t)},open(f"{D_}anch/a_{int(round(t*30)):05d}.json","w")); print("T",t,round(time.time()-t0,1))
else:
    for fi in range(int(A[1]),int(A[2])):
        p=f"{D_}frames/f_{fi:05d}.png"
        if os.path.exists(p): continue
        t=fi/FPS; rend(t,p); json.dump({"v":blur_vec(t),"p":anchors(t)},open(f"{D_}anch/a_{fi:05d}.json","w"))
