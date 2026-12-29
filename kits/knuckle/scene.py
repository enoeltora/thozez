import sys; sys.path.insert(0,"/home/claude/knuckle")
from kit3 import *
import json,time,subprocess
from bpy_extras.object_utils import world_to_camera_view as w2c
A=sys.argv[sys.argv.index("--")+1:]; MODE=A[0]; D_="/home/claude/knuckle/"; FPS=30; TOTAL=24.0; V=Vector
WORDS=json.load(open(D_+"narration_words.json"))
def w_(k,i=0): return [w[1] for w in WORDS if w[0].lower().strip(".,?:")==k][i]
bg=studio_env(base=(.030,.028,.038),boxes=[(-70,30,32,22,5.5,(1,.90,.80),8),(178,12,7,60,2.2,(1,.95,.9),5),(75,20,10,45,7,(.90,.94,1),5),(160,60,45,16,3,(1,.9,.86),12),(10,-35,60,14,.9,(.86,.88,1),20),(-40,-28,38,16,3.4,(1,.90,.86),14),(120,-22,16,30,1.8,(1,.93,.9),10)])
RED=M("red",(.60,.006,.010),.26,.30,coat=1,flake=.05,edge=.30); CHR=M("chr",(.90,.86,.82),.13,1,smudge=.05); BLK=M("blk",(.012,.011,.012),.42,coat=.15,bump=(60,.08)); IVO=M("ivo",(.83,.79,.75),.32,sss=.25,coat=.3); PAPER=M("paper",(.90,.87,.83),.8,bump=(80,.06)); DESK=M("desk",(.74,.68,.64),.42,coat=.2,bump=(18,.05),smudge=.08); WALL=M("wall",(.60,.355,.235),.85,bump=(7,.25)); BRS=M("brs",(.80,.62,.38),.25,1,smudge=.05)
def wood(n,a,b):
    m=M(n,a,.36,coat=.45); t=m.node_tree; N=t.nodes.new; L=t.links.new; tc=N("ShaderNodeTexCoord"); mp=N("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(5,5,.7); wv=N("ShaderNodeTexNoise"); wv.inputs["Scale"].default_value=5; wv.inputs["Detail"].default_value=6; wv.inputs["Distortion"].default_value=1.2; c=N("ShaderNodeValToRGB"); c.color_ramp.elements[0].position=.38; c.color_ramp.elements[1].position=.62; c.color_ramp.elements[0].color=(*a,1); c.color_ramp.elements[1].color=(*b,1); L(tc.outputs["Object"],mp.inputs[0]); L(mp.outputs[0],wv.inputs[0]); L(wv.outputs[0],c.inputs[0]); L(c.outputs[0],t.nodes["Principled BSDF"].inputs["Base Color"]); return m
WD=wood("wd",(.62,.41,.23),(.74,.53,.33)); WD2=wood("wd2",(.34,.18,.09),(.44,.25,.13))
# ================= the wooden hand =================
CAR=empty("room"); HAND=empty("hand",CAR)
def limb(n,r0,r1,l,mat,par):
    pr=[(0,0)]+[(r0*math.sin(a),r0*.7-r0*.7*math.cos(a)) for a in np.linspace(.2,math.pi/2,10)]+[(r1+(r0-r1)*(1-k)*1.0+.012*math.sin(k*math.pi),r0*.7+(l-r0*.7-r1*.7)*k) for k in np.linspace(.08,.92,10)]+[(r1*math.cos(a),l-r1*.7+r1*.7*math.sin(a)) for a in np.linspace(0,math.pi/2-.2,10)]+[(0,l)]
    return lathe(n,pr,mat,par,64,.002,60)
def ball(n,r,mat,par,loc=(0,0,0)): o=lathe(n,[(r*math.sin(a),-r*math.cos(a)) for a in np.linspace(0,math.pi,24)],mat,par,48,.001,80); o.location=loc; return o
FING={}
def finger(n,base,yaw,bend,ls,r,mat):
    j0=empty(n+"0",HAND); j0.location=base; j0.rotation_euler=(bend[0],yaw,0); ball(n+"b0",r*1.02,WD2 if mat is WD else CHR,j0); p=j0; z=r*.62; out=[j0]
    for i,l in enumerate(ls):
        rr=r*(1-.10*i); limb(f"{n}s{i}",rr*1.06,rr*.95,l,mat,p).location=(0,0,z)
        if i<len(ls)-1: q=empty(f"{n}{i+1}",p); q.location=(0,0,z+l+rr*.42); q.rotation_euler=(bend[i+1],0,0); ball(f"{n}b{i+1}",rr*.92,WD2 if mat is WD else CHR,q); p=q; z=rr*.5; out.append(q)
    FING[n]=out
PALM=box("palm",(1.02,.36,1.06),(0,0,1.42),WD,(0,0,0),.15,HAND); PALM.modifiers["b"].segments=10; PALM.data.vertices[0]; 
for v in PALM.data.vertices:
    if v.co.z<0: v.co.x*=.76
lathe("wrist",[(0,.40),(.24,.40),(.25,.60),(.21,.80),(.23,.92),(0,.92)],WD2,HAND,96,.02); lathe("rod",[(0,.12),(.07,.12),(.07,.42),(0,.42)],CHR,HAND); lathe("base",[(0,0),(.56,0),(.58,.03),(.58,.10),(.54,.14),(0,.14)],BLK,HAND,128,.02)
finger("i",(-.38,-.02,2.00),-.09,(0,0,0),(.52,.36,.30),.135,RED); finger("m",(-.12,-.02,2.05),0,(.52,.85,.45),(.56,.40,.30),.14,WD); finger("r",(.13,-.02,2.02),.04,(.55,.85,.5),(.52,.38,.29),.135,WD); finger("p",(.36,-.02,1.93),.11,(.62,.8,.5),(.42,.28,.25),.118,WD); finger("t",(.0-.44,-.10,1.30),-.78,(.30,.25,0),(.40,.34),.14,WD)
# cord and ring on the red finger (as in the MRI study, the finger is pulled by a cord)
PUL=FING["i"][2]; ringz=.17
lathe("cuff",[(.118,ringz-.05),(.158,ringz-.05),(.162,ringz),(.158,ringz+.05),(.118,ringz+.05)],BLK,PUL,96,.012)
CORD=[curve("cd1",[(-.150,0,ringz+.02),(-.12,0,.42),(-.0,0,.72)],.012,BLK,PUL),curve("cd2",[(.150,0,ringz+.02),(.12,0,.42),(.0,0,.72)],.012,BLK,PUL),curve("cd3",[(0,0,.72),(0,0,5)],.013,BLK,PUL)]; ball("knot",.030,CHR,PUL,(0,0,.72))
box("desk",(9,4,.2),(0,.6,-.1),DESK,b=.03,par=CAR); box("wall",(12,.2,9),(0,2.7,3.5),WALL,par=CAR)
box("bk1",(1.5,1.05,.16),(1.12,.95,.08),BLK,(0,0,.25),.012,CAR); box("bk1p",(1.46,1.0,.12),(1.10,.93,.08),PAPER,(0,0,.25),.004,CAR); box("bk2",(1.25,.9,.13),(1.10,.98,.225),IVO,(0,0,-.10),.012,CAR)
o=lathe("vase",[(0,0),(.16,0),(.24,.06),(.27,.20),(.22,.36),(.11,.46),(.09,.56),(.115,.60),(.10,.60),(.075,.55),(.075,.46),(0,.40)],IVO,CAR,128,.012); o.location=(1.08,.98,.29)
for k,(dx,dz) in enumerate(((.10,.95),(-.16,.80),(.22,.70))): curve(f"tw{k}",[(1.08+dx*u*u*1.4,.98,.80+dz*u) for u in np.linspace(0,1,14)],.008,WD2,CAR); [ball(f"bd{k}{q}",.030-.004*q,PAPER,CAR,(1.08+dx*u*u*1.4+.02*(-1)**q,.96,.80+dz*u)) for q,u in enumerate((.98,.80,.62))]
# ================= the joint, cut in half: drawn in the x-z plane, bones behind the cut =================
JT=empty("joint"); JT.location=(0,0,1.0)
BONE=M("bone",(.80,.70,.56),.42,sss=.2,coat=.25,bump=(26,.18)); CORT=M("cort",(.88,.80,.68),.40,coat=.3,bump=(40,.05)); CART=M("cart",(.74,.80,.86),.14,coat=1); CAPS=M("caps",(.50,.27,.21),.40,coat=.5,bump=(30,.10)); FLU=M("flu",(.88,.43,.11),.05,coat=1,emit=.10); GAS=M("gas",(.90,.012,.008),.06,coat=1,emit=.32,alpha=.62); SKIN=M("skin",(.95,.85,.80),.12,coat=.6,alpha=.03)
SPO=bpy.data.materials.new("spo"); SPO.use_nodes=True; t=SPO.node_tree; N=t.nodes.new; b=t.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value=.7; tc=N("ShaderNodeTexCoord"); vo=N("ShaderNodeTexVoronoi"); vo.feature="DISTANCE_TO_EDGE"; vo.inputs["Scale"].default_value=17; c=N("ShaderNodeValToRGB"); c.color_ramp.elements[0].position=.03; c.color_ramp.elements[1].position=.16; c.color_ramp.elements[0].color=(.80,.66,.48,1); c.color_ramp.elements[1].color=(.36,.20,.13,1); bp=N("ShaderNodeBump"); bp.inputs["Strength"].default_value=.9; bp.inputs["Distance"].default_value=.03; bp.invert=True
for a_,b_ in((tc.outputs["Object"],vo.inputs[0]),(vo.outputs[0],c.inputs[0]),(c.outputs[0],b.inputs["Base Color"]),(vo.outputs[0],bp.inputs["Height"]),(bp.outputs[0],b.inputs["Normal"])): t.links.new(a_,b_)
hl=lambda r:-.95*(1-math.sqrt(max(0,1-(r/.95)**2)))          # head of the lower bone
hu=lambda r:-1.05*(1-math.sqrt(max(0,1-(r/1.05)**2)))        # socket of the upper bone
RR=np.linspace(0,.47,16)
LO=[(r,hl(r)) for r in RR]+[(.545,-.17),(.585,-.27),(.565,-.40),(.47,-.62),(.37,-.95),(.32,-1.4),(.30,-2.0),(.31,-3.4)]
UP=[(r,hu(r)) for r in RR]+[(.55,-.04),(.575,.08),(.53,.24),(.42,.50),(.33,.85),(.28,1.3),(.265,1.9),(.27,3.4)]
def smooth(p,k=6):
    from mathutils import geometry; P=[V((r,z,0)) for r,z in p]; out=[]
    for i in range(len(P)-1):
        a,b_=P[i],P[i+1]; m0=(P[i+1]-P[max(0,i-1)])*.5; m1=(P[min(len(P)-1,i+2)]-P[i])*.5
        for q in range(k): u=q/k; out.append(a*(2*u**3-3*u*u+1)+m0*(u**3-2*u*u+u)+b_*(-2*u**3+3*u*u)+m1*(u**3-u*u))
    out.append(P[-1]); return [(max(0,v.x),v.y) for v in out]
LO=smooth(LO); UP=smooth(UP)
def half(n,p,mat,par,sq=1.,K=64):
    vs=[(r*math.cos(math.pi*j/K),r*math.sin(math.pi*j/K)*sq,z) for r,z in p for j in range(K+1)]; return obj(n,vs,[(i*(K+1)+j,i*(K+1)+j+1,(i+1)*(K+1)+j+1,(i+1)*(K+1)+j) for i in range(len(p)-1) for j in range(K)],mat,70,par)
def sect(n,p,y,mat,par): q=[(r,y,z) for r,z in p]+[(-r,y,z) for r,z in p[::-1] if r>1e-4]; return obj(n,q,[tuple(range(len(q)))],mat,30,par)
def inset(p,d,top): 
    out=[]
    for i,(r,z) in enumerate(p):
        a=p[max(0,i-1)]; b_=p[min(len(p)-1,i+1)]; tx,tz=b_[0]-a[0],b_[1]-a[1]; l=math.hypot(tx,tz) or 1; nx,nz=-tz/l,tx/l
        s=-1 if top else 1; dd=d*(1.0 if abs(z)<.6 else 1.25); out.append((max(0,r-abs(0)+s*-1*nx*dd*(1 if top else 1)) if False else max(0,r+(tz/l)*dd*(-1 if top else 1)),z-(tx/l)*dd*(-1 if top else 1)))
    return out
LB=empty("lb",JT); UB=empty("ub",JT)
half("lbh",LO,BONE,LB); sect("lbs",LO,0,CORT,LB); half("ubh",UP,BONE,UB); sect("ubs",UP,0,CORT,UB)
sect("lbi",inset(LO,.075,False),-.004,SPO,LB); sect("ubi",inset(UP,.075,True),-.004,SPO,UB)
def band(n,f0,f1,y,mat,par,rm=.50,K=40): x=np.linspace(-rm,rm,K); return obj(n,[(q,y,f0(abs(q))) for q in x]+[(q,y,f1(abs(q))) for q in x],[(i,i+1,K+i+1,K+i) for i in range(K-1)],mat,30,par)
edge=lambda r:min(1,(.50-r)/.10) if r<.50 else 0
for n,f,s,par in(("cl",hl,-1,LB),("cu",hu,1,UB)): o=band(n,f,lambda r,f=f,s=s:f(r)+s*(.055 if s<0 else .088)*max(0,edge(r))**.6,-.010,CART,par); q=o.modifiers.new("s","SOLIDIFY"); q.thickness=.02; q.offset=0
# moving parts: capsule bag, fluid, gas, rebuilt every frame
KC=26
def capcurve(g,w): # inner line of the bag from the lower rim to the upper rim; w = pulled in
    p0=V((.585,-.27)); p3=V((.575,.10+g)); mid=.70-.115*w; return [p0*(1-u)**3+V((mid,-.20))*3*u*(1-u)**2+V((mid,.04+g))*3*u*u*(1-u)+p3*u**3 for u in np.linspace(0,1,KC)]
FM=bpy.data.meshes.new("fluid"); FO=bpy.data.objects.new("fluid",FM); sc.collection.objects.link(FO); FO.parent=JT; FM.materials.append(FLU)
CMo=[obj(f"cap{k}",[(0,0,0)]*(KC*2),[(i,i+1,KC+i+1,KC+i) for i in range(KC-1)],CAPS,60,JT) for k in(0,1)]
for o in CMo: q=o.modifiers.new("s","SOLIDIFY"); q.thickness=.05; q.offset=0; q=o.modifiers.new("b","BEVEL"); q.width=.012; q.segments=3
CBH=half("capback",[(0.6,k/KC) for k in range(KC)],CAPS,JT)
def setv(o,vs): o.data.vertices.foreach_set("co",np.array(vs,np.float32).ravel()); o.data.update()
GN=(28,72); GASO=obj("gaso",[(0,0,0)]*((GN[0]+1)*GN[1]),[(i*GN[1]+j,i*GN[1]+(j+1)%GN[1],(i+1)*GN[1]+(j+1)%GN[1],(i+1)*GN[1]+j) for i in range(GN[0]) for j in range(GN[1])],GAS,180,JT); GASO.location.y=-.30
random.seed(8); BUB=[]
for k in range(26): o=ball(f"bb{k}",1.0,GAS,JT); BUB.append((o,random.uniform(-.40,.40),random.uniform(.25,.8),random.uniform(0,1),random.uniform(.016,.040)))
lathe("skinl",[(.98,-3.4),(.95,-1.4),(.97,-.6),(1.02,-.1),(1.00,.4),(.93,1.2),(.90,3.4)],SKIN,JT,128,.05)
# ---- timing of the joint
TP=w_("opens")-.02; GR=.035     # the pop
def gap(t):
    a=.040*E((t-w_("pull",1)+.05)/1.0)+.030*E((t-w_("pocket",1))/1.4)+.020*E((t-w_("pressure"))/1.2); s=.225*min(1,max(0,(t-TP)/.07)); s+=.02*math.exp(-(t-TP)*9)*math.sin((t-TP)*45) if t>TP else 0
    return GR+(a+s)*(1-E((t-w_("then")-.2)/1.6))
def press(t): return 1-.40*E((t-w_("pull",1))/1.5)-.45*E((t-w_("pressure"))/1.3)      # shown as a small gauge
def pose_joint(t):
    g=gap(t); UB.location.z=g; w=E((t-w_("pull",1))/1.4)*.55+.45*E((t-w_("pressure"))/1.1); w=w*(1-.65*(t>TP)*E((t-TP)/.09))*(1-E((t-w_("then"))/1.8)); C=capcurve(g,w)
    for k,o in enumerate(CMo): s=1 if k else -1; setv(o,[(s*(p.x+.022),-.055,p.y) for p in C]+[(s*(p.x+.022),.03,p.y) for p in C])
    K=64; setv(CBH,[((p.x+.02)*math.cos(math.pi*j/K),(p.x+.02)*math.sin(math.pi*j/K),p.y) for p in C for j in range(K+1)])
    lo=[(r,hl(r)) for r in np.linspace(0,.50,18)]+[(.545,-.17),(.58,-.262)]; up=[(r,hu(r)+g) for r in np.linspace(0,.50,18)]+[(.55,-.04+g),(.572,.09+g)]
    out=[(r,z) for r,z in lo]+[(p.x,p.y) for p in C]+[(r,z) for r,z in up[::-1]]; q=[(r,-.018,z) for r,z in out]+[(-r,-.018,z) for r,z in out[::-1] if r>1e-4]
    FM.clear_geometry(); FM.from_pydata(q,[],[tuple(range(len(q)))]); FM.update()
    # gas: a flat blister that snaps open between the bones, then breaks up and dissolves
    u=min(1,max(0,(t-TP+.0)/.085)); op=1-(1-u)**3; fade=1-E((t-w_("then")-.1)/1.9); R=.37*op*(.35+.65*fade)*(1+.05*math.sin(t*7)*(t>TP)); GASO.hide_render=t<TP or fade<.02
    if not GASO.hide_render:
        vs=[]; h0=g*.5*.80*op*min(1,.25+fade)
        for i in range(GN[0]+1):
            ph=math.pi*i/GN[0]
            for j in range(GN[1]):
                a=2*math.pi*j/GN[1]; wb=1+.10*math.sin(3*a+1.2+t*1.7)+.06*math.sin(5*a-t*2.3)+.04*math.sin(9*a+t*3.1); r=R*wb*math.sin(ph)**.62; r=min(r,.46); zc=(hl(r)+hu(r)+g)/2; zh=h0*(abs(math.cos(ph))**.75)*(1 if math.cos(ph)>0 else -1)*(1+.10*math.sin(4*a+t*2)*math.sin(ph)); vs.append((r*math.cos(a),r*math.sin(a)*.55+.28,zc+zh))
        setv(GASO,vs)
    for o,x,sp,ph,r in BUB:
        a=E((t-w_("then")-.15-ph*.9)/.5)*(1-E((t-w_("fluid",2)-.5+ph*1.3)/1.1)) if t>TP else 0; o.hide_render=a<.02
        xx=x*(.75+.5*E((t-w_("then"))/3)); zc=(hl(abs(xx))+hu(abs(xx))+g)/2; o.location=(xx+.012*math.sin(t*3+ph*9),-.05,zc+.35*g*math.sin(ph*17+t*.8)); o.scale=(max(.001,r*a*min(1,g/.09)),)*3
# ================= light, backdrops, worlds =================
L=[area((-2.6,-1.6,3.6),(0,0,.8),1.4,26,(1,.90,.82)),area((2.6,.6,2.6),(0,0,1.2),.8,60,(.72,.80,1)),area((0,-3.5,1.0),(0,0,1),2.5,14,(1,.85,.8))]
S=bpy.data.lights.new("s","SUN"); S.energy=7.0; S.angle=math.radians(.12); S.color=(1,.74,.48); SO=bpy.data.objects.new("s",S); sc.collection.objects.link(SO); d=V((.80,.95,-.56)).normalized(); SO.rotation_euler=d.to_track_quat("-Z","Y").to_euler(); g=empty("g"); g.location=V((.15,1.0,1.95))-d*13; g.rotation_euler=SO.rotation_euler
for x,y,w,h in [(0,0,.07,6),(0,.35,6,.07),(-4.1,0,6,9),(4.1,0,6,9),(0,4.7,9,6),(0,-4.7,9,6)]: b=box("gb",(w,h,.02),(x,y,0),BLK,par=g); b.visible_camera=False
camera((0,-5,1),(0,0,1),50,2); CAM=sc.camera
def bdrop(n,edge,mid):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N=t.nodes.new; e=N("ShaderNodeEmission"); o=N("ShaderNodeOutputMaterial"); tc=N("ShaderNodeTexCoord"); g=N("ShaderNodeTexGradient"); g.gradient_type="SPHERICAL"; mp=N("ShaderNodeMapping"); mp.vector_type="TEXTURE"; mp.inputs["Scale"].default_value=(4.6,7.0,1); c=N("ShaderNodeValToRGB"); c.color_ramp.interpolation="EASE"; q=c.color_ramp.elements; q[0].color=(*edge,1); q[1].color=(*mid,1)
    for a,b in ((tc.outputs["Object"],mp.inputs[0]),(mp.outputs[0],g.inputs[0]),(g.outputs[0],c.inputs[0]),(c.outputs[0],e.inputs[0]),(e.outputs[0],o.inputs[0])): t.links.new(a,b)
    m.shadow_method="NONE"; q=obj(n,[(-9,-12,0),(9,-12,0),(9,12,0),(-9,12,0)],[(0,1,2,3)],m,par=CAM); q.location=(0,0,-12); return q
BL=bdrop("bl",(.30,.285,.32),(1.0,.97,1.02)); BD=bdrop("bd",(.0022,.002,.0032),(.046,.038,.046))
def kids(o): return [c for k in o.children for c in [k]+kids(k)]
CARO=kids(CAR)+[SO]+[o for o in bpy.data.objects if o.name.startswith("gb") and o.parent==g]; JO=[o for o in kids(JT) if o is not GASO and not o.name.startswith("bb")]
T1=w_("the")-.10; T2=w_("pull",1)-.10; T3=w_("so",1)-.08; XF=.22
def world(t): return "room" if t<T1 or t>=T3 else("light" if t<T2 else"dark")
def setw(w,t):
    room=w=="room"
    for o in CARO: o.hide_render=not room
    for o in JO: o.hide_render=room
    if room: GASO.hide_render=True; [setattr(o[0],"hide_render",True) for o in BUB]
    if not room: bpy.data.objects['skinl'].hide_render=w!='light'
    BL.hide_render=w!="light"; BD.hide_render=w!="dark"; L[0].data.energy=24 if room else 80; L[2].data.energy=14 if room else 26; bg.inputs[1].default_value={"room":.38,"light":.72,"dark":.60}[w]; sc.view_settings.exposure={"room":.0,"light":-.05,"dark":-.40}[w]
POPS=[.95,w_("never")+.02]
def pose(t):
    s=0
    for p in POPS: s+=.05*E((t-p+.75)/.7)*(1-E((t-p-.75)/.6))+(.050*min(1,(t-p)/.05)*(1-E((t-p-.75)/.6))+.012*math.exp(-(t-p)*10)*math.sin((t-p)*50) if t>p else 0)
    j=FING["i"][0]; j.location=(-.38,-.02,2.00+s); HAND.rotation_euler=(0,.010*s/.1,0)
    for n,k in(("m",1),("r",.8),("p",.7)): FING[n][0].rotation_euler.x={"m":.52,"r":.55,"p":.62}[n]-.35*s*k
    pose_joint(t)
SHOTS=[(0,(.55,-6.9,2.55),(.30,-6.1,2.50),(.10,0,1.82),(.05,0,1.88),50,2.0),
 (T1-.40,(-2.3,-5.6,2.0),(-1.5,-5.0,1.7),(0,0,1.0),(0,0,.98),50,4.0),
 (T2-.45,(-.55,-3.7,1.45),(-.25,-3.2,1.30),(0,0,.88),(0,0,.90),50,4.0),
 (w_("pressure")-.40,(-.2,-2.75,1.22),(-.08,-2.35,1.14),(0,0,.90),(0,0,.92),50,4.0),
 (w_("that")-.35,(.35,-2.6,1.30),(.50,-2.85,1.36),(0,0,.90),(0,0,.90),50,4.0),
 (w_("then")-.35,(.15,-2.3,1.12),(-.15,-2.2,1.10),(0,0,.90),(0,0,.90),50,4.0),
 (T3-.2,(.30,-6.2,2.5),(.55,-6.9,2.55),(.05,0,1.88),(.10,0,1.82),50,2.0)]
TR=.95
def pa(i,t): s=SHOTS[i]; t1=SHOTS[i+1][0] if i+1<len(SHOTS) else TOTAL; u=min(1,max(0,(t-s[0])/(t1-s[0]))); u=.5*u+.5*u*u*(3-2*u); return V(s[1]).lerp(V(s[2]),u),V(s[3]).lerp(V(s[4]),u),s[5],s[6]
def shot(t):
    i=max(k for k in range(len(SHOTS)) if SHOTS[k][0]<=t); c,g,l,f=pa(i,t)
    if i and t<SHOTS[i][0]+TR: w=E((t-SHOTS[i][0])/TR); q=pa(i-1,SHOTS[i][0]-1e-3); c=q[0].lerp(c,w); g=q[1].lerp(g,w); l=q[2]+(l-q[2])*w; f=q[3]+(f-q[3])*w
    return c,g,l,f
def blur_vec(t):
    if t<.05 or t+1/FPS>=TOTAL: return(0,0)
    a,b=shot(t),shot(t+1/FPS); f=b[2]/36*1920
    def pr(s,p): q=(s[1]-s[0]).to_track_quat("-Z","Y").to_matrix().transposed()@(p-s[0]); return q.x/-q.z,q.y/-q.z
    x,y=pr(a,a[1]),pr(b,a[1]); return(round(f*(y[0]-x[0]),1),round(-f*(y[1]-x[1]),1))
def anchors(t):
    bpy.context.view_layer.update(); g=gap(t)
    def P(x,z): q=w2c(sc,CAM,V((x,-.03,1+z))); return [round(q.x*1080,1),round((1-q.y)*1920,1)]
    return {"fluid":P(.60,-.10),"bag":P(-.655,-.05+g/2),"bone":P(.12,.55+g),"gas":P(.22,-.02+g/2),"press":[press(t),0]}
setup(smp=int(os.environ.get("SMP","6")))
def rend(t,p):
    pose(t); c,g_,l,f=shot(t); near=[(T,a,b) for T,a,b in((T1,"room","light"),(T2,"light","dark"),(T3,"dark","room")) if abs(t-T)<XF]
    def one(w,q): pose_joint(t); camera(c,g_,l,f,V((-.36,-.1,2.3)) if w=="room" else V((0,-.03,1.0))); [setattr(o,"scale",(50/l*1.33,50/l*1.33,1)) for o in(BL,BD)]; setw(w,t); sc.render.filepath=q; bpy.ops.render.render(write_still=True)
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
