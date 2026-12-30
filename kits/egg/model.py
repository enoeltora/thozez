import sys; sys.path.insert(0,"/home/claude/real")
from wkit import *
import time
random.seed(9); V=Vector
bg=studio_env(base=(.006,.007,.011),boxes=[(-62,14,7,56,6,(.80,.90,1),5),(66,8,5,56,8,(.78,.88,1),4),(175,55,34,7,3.2,(1,.97,.93),10),(140,0,10,30,4.0,(1,.58,.30),8),(-140,10,12,40,2.4,(1,.68,.42),12),(0,84,40,5,2.6,(.85,.92,1),8),(20,-60,50,12,.7,(.7,.8,1),18)])
SIL=metal("sil",(.44,.455,.49),.20,scr=.06); DRK=metal("drk",(.09,.095,.11),.30,scr=.05); BLK=plain("blk",(.010,.010,.012),.42,.15); GLO=plain("glo",(.010,.010,.013),.10,1.); CUP=metal("cup",(.80,.36,.16),.20,scr=.04); GOLD=metal("gold",(.86,.60,.24),.16,scr=.04); SPR=metal("spr",(.86,.63,.30),.14,scr=.03); MAG=plain("mag",(.70,.010,.016),.24,.8); MAG2=metal("mag2",(.50,.52,.56),.22,scr=.05); PCB=plain("pcb",(.006,.020,.032),.34,.5); CHIP=plain("chip",(.014,.014,.017),.30,.5); PHB=plain("phb",(.016,.019,.028),.22,.8)
def emat(n,c,s): m=plain(n,c,.4); P(m).inputs["Emission Color"].default_value=(*c,1); P(m).inputs["Emission Strength"].default_value=s; return m
def estr(m,s): P(m).inputs["Emission Strength"].default_value=s
def beamat(n,col,pw=2.2):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N=t.nodes.new; e=N("ShaderNodeEmission"); e.inputs[0].default_value=(*col,1); tr=N("ShaderNodeBsdfTransparent"); ad=N("ShaderNodeAddShader"); lw=N("ShaderNodeLayerWeight"); lw.inputs[0].default_value=.5; inv=N("ShaderNodeMath"); inv.operation="SUBTRACT"; inv.inputs[0].default_value=1; pwn=N("ShaderNodeMath"); pwn.operation="POWER"; pwn.inputs[1].default_value=pw; mu=N("ShaderNodeMath"); mu.operation="MULTIPLY"; mu.name="S"; o=N("ShaderNodeOutputMaterial")
    for a,b in((lw.outputs["Facing"],inv.inputs[1]),(inv.outputs[0],pwn.inputs[0]),(pwn.outputs[0],mu.inputs[0]),(mu.outputs[0],e.inputs[1]),(e.outputs[0],ad.inputs[0]),(tr.outputs[0],ad.inputs[1]),(ad.outputs[0],o.inputs[0])): t.links.new(a,b)
    mu.inputs[1].default_value=1; return m
def bset(m,v): m.node_tree.nodes["S"].inputs[1].default_value=v
def glass(n,col=(.92,.96,1),tint=(.55,.75,1)):   # cheap clean glass: see-through with bright coated edges
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N=t.nodes.new; tr=N("ShaderNodeBsdfTransparent"); tr.inputs[0].default_value=(*col,1); g=N("ShaderNodeBsdfGlossy"); g.inputs["Roughness"].default_value=.03; g.inputs[0].default_value=(*tint,1); lw=N("ShaderNodeLayerWeight"); lw.inputs[0].default_value=.22; mx=N("ShaderNodeMixShader"); o=N("ShaderNodeOutputMaterial"); t.links.new(lw.outputs["Fresnel"],mx.inputs[0]); t.links.new(tr.outputs[0],mx.inputs[1]); t.links.new(g.outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],o.inputs[0]); return m
GL=glass("gl"); GLP=glass("glp",(.80,.72,.95),(.75,.45,1))
def bx(n,x,y,z,mat,par,r=.05,b=.02): return flat(n,sbox(-x/2,-y/2,x/2,y/2).buffer(-r).buffer(r),0,z,mat,par,b)
# shell that can turn to glass
SHM=metal("shm",(.46,.42,.38),.25,scr=.06); t=SHM.node_tree; out=[n for n in t.nodes if n.type=="OUTPUT_MATERIAL"][0]; mix=t.nodes.new("ShaderNodeMixShader"); mix.name="GL"; gl=t.nodes.new("ShaderNodeBsdfTransparent"); gl.inputs[0].default_value=(.93,.95,1,1); g2=t.nodes.new("ShaderNodeBsdfGlossy"); g2.inputs["Roughness"].default_value=.04; g2.inputs[0].default_value=(.8,.86,1,1); lw=t.nodes.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value=.30; m2=t.nodes.new("ShaderNodeMixShader"); t.links.new(lw.outputs["Facing"],m2.inputs[0]); t.links.new(gl.outputs[0],m2.inputs[1]); t.links.new(g2.outputs[0],m2.inputs[2]); t.links.new(P(SHM).outputs[0],mix.inputs[1]); t.links.new(m2.outputs[0],mix.inputs[2]); t.links.new(mix.outputs[0],out.inputs[0]); mix.inputs[0].default_value=0

GEL=plain("gel",(.62,.010,.014),.22,.7); P(GEL).inputs["Subsurface Weight"].default_value=.35; P(GEL).inputs["Subsurface Radius"].default_value=(.35,.05,.04); P(GEL).inputs["Subsurface Scale"].default_value=.25
EGGM=plain("eggm",(.66,.47,.34),.46,.12); P(EGGM).inputs["Subsurface Weight"].default_value=.25; P(EGGM).inputs["Subsurface Radius"].default_value=(.3,.16,.09); P(EGGM).inputs["Subsurface Scale"].default_value=.12
t=EGGM.node_tree; no=t.nodes.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value=46; bp=t.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=.10; bp.inputs["Distance"].default_value=.02; tc=t.nodes.new("ShaderNodeTexCoord"); t.links.new(tc.outputs["Object"],no.inputs[0]); t.links.new(no.outputs[0],bp.inputs["Height"]); t.links.new(bp.outputs[0],P(EGGM).inputs["Normal"]); n2=t.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value=11; n2.inputs["Detail"].default_value=3; rp=t.nodes.new("ShaderNodeValToRGB"); q=rp.color_ramp.elements; q[0].position=.30; q[0].color=(.26,.13,.07,1); q[1].position=.40; q[1].color=(.66,.47,.34,1); t.links.new(tc.outputs["Object"],n2.inputs[0]); t.links.new(n2.outputs[0],rp.inputs[0]); t.links.new(rp.outputs[0],P(EGGM).inputs["Base Color"])
REDM=metal("redm",(.52,.012,.016),.20,scr=.05); CAB=plain("cab",(.012,.012,.014),.42,.2)
EH=1.32
def eggR(h): s=np.clip(np.asarray(h)/EH,-1,1); return np.sqrt(1-s*s)*(1-.13*s)
EGG=empty("egg"); th=np.linspace(-math.pi/2,math.pi/2,80); lathe("eg",[(max(0,float(eggR(EH*math.sin(a)))),EH*math.sin(a)) for a in th],EGGM,EGG,128,0,80)
STAND=empty("stand"); lathe("st",[(0,-3.02),(1.25,-3.02),(1.30,-2.97),(1.30,-2.90),(1.22,-2.84),(.50,-2.70),(.34,-2.45),(.34,-2.05),(.52,-1.72),(.66,-1.20),(.70,-1.16),(.655,-1.15),(.60,-1.24),(.45,-1.50),(0,-1.55)],DRK,STAND,140,.02); lathe("st2",[(1.02,-2.795),(1.10,-2.815),(1.10,-2.79),(1.02,-2.77),(1.02,-2.795)],REDM,STAND,140,0)
flat("floor",Point(0,0).buffer(9,64),-3.32,.30,plain("flo",(.010,.011,.015),.50,.0),STAND,.02)
HAND=empty("hand")
lathe("palm",[(0,2.92),(.62,2.92),(.70,2.98),(1.20,3.02),(1.28,3.10),(1.28,3.44),(1.20,3.52),(1.02,3.58),(1.02,3.90),(.90,3.98),(.78,4.02),(.78,5.6),(.88,5.66),(.88,6.0),(.70,6.1),(.70,9),(0,9)],DRK,HAND,160,.03); lathe("pr",[(1.03,3.66),(1.06,3.68),(1.06,3.80),(1.03,3.82)],REDM,HAND,160,0); lathe("pr2",[(.79,4.5),(.83,4.52),(.83,4.60),(.79,4.62)],SIL,HAND,160,0); lathe("pr3",[(.79,4.8),(.83,4.82),(.83,4.90),(.79,4.92)],SIL,HAND,160,0)
for k in range(12): a=math.radians(30*k+15); lathe("bo",[(0,0),(.05,0),(.05,.035),(.03,.05),(0,.05)],SIL,HAND,20,.005).location=(1.14*math.cos(a),1.14*math.sin(a),3.52)
S2=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1))); TX=Matrix(((0,0,1,0),(1,0,0,0),(0,1,0,0),(0,0,0,1)))
def FM(M,n,g,z0,th,mat,par,b=.012): o=flat(n,g,0,th,mat,par,b); o.matrix_local=M@Matrix.Translation((0,0,z0+(th/2 if M is TX else 0))); return o
def rr(y,z,r): return sbox(-y,-z,y,z).buffer(-r).buffer(r)
J1=V((.92,0,3.26)); LL=math.hypot(.98,1.61)
GU,GV=np.meshgrid(np.linspace(-1,1,41),np.linspace(-1,1,45),indexing="ij"); GY=.50*GU*np.sqrt(1-.22*GV**4); GZ=.58*GV*np.sqrt(1-.22*GU**4)
def gelmesh(n,par):
    N=GU.size; nu,nv=GU.shape; F=[]
    id_=lambda i,j:i*nv+j
    for i in range(nu-1):
        for j in range(nv-1): F.append((id_(i,j),id_(i,j+1),id_(i+1,j+1),id_(i+1,j))); F.append((N+id_(i,j),N+id_(i+1,j),N+id_(i+1,j+1),N+id_(i,j+1)))
    rim=[(i,0) for i in range(nu)]+[(nu-1,j) for j in range(1,nv)]+[(i,nv-1) for i in range(nu-2,-1,-1)]+[(0,j) for j in range(nv-2,0,-1)]
    for a in range(len(rim)): p,q=id_(*rim[a]),id_(*rim[(a+1)%len(rim)]); F.append((p,q,N+q,N+p))
    vs=[(1.0,y,z) for y,z in zip(GY.ravel(),GZ.ravel())]+[(1.34,y*.98,z*.98) for y,z in zip(GY.ravel(),GZ.ravel())]; return obj(n,vs,F,GEL,60,par)
def setgel(o,d,ez): # d: finger offset, ez: egg height relative to the finger tip
    dome=.93+.26*np.maximum(0,np.maximum(np.abs(GU),np.abs(GV))-.55)**2+.03*(GU**2+GV**2); eg=np.sqrt(np.maximum(0,eggR(GZ-ez)**2-GY**2))-d+.004; k=.03; m=np.maximum(dome,eg)+k*np.exp(-np.abs(dome-eg)/k)*.35; m=np.minimum(m,1.30)
    co=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get("co",co); co=co.reshape(-1,3); co[:GU.size,0]=m.ravel(); o.data.vertices.foreach_set("co",co.ravel()); o.data.update()
FING=[]
LEDM=[emat("lr",(1,.05,.03),9),emat("lg",(.06,1,.18),7),emat("lb",(.06,.20,1),11)]
for fi,ang in enumerate((-34,86,206)):
    F=empty(f"F{fi}",HAND); F.rotation_euler.z=math.radians(ang); TIP=empty(f"T{fi}",F); hm=SHM if fi==0 else DRK
    for sy in(-1,1):   # brackets at the palm
        o=FM(Matrix.Translation((0,sy*.40,0))@S2,"br",Polygon([(.55,2.96),(1.50,2.96),(1.62,3.12),(1.62,3.36),(1.44,3.50),(.55,3.50)]).buffer(-.05).buffer(.05),0,.09,SIL,F,.012)
    G=gelmesh("gel",TIP)
    o=FM(TX,"acr",rr(.50,.58,.12),1.342,.05,GL,TIP,0); o.visible_shadow=False
    o=FM(TX,"hs",rr(.62,.70,.16).difference(rr(.55,.63,.11)),1.30,.98,hm,TIP,.015); o=FM(TX,"hb",rr(.62,.70,.16),2.28,.10,hm,TIP,.03)
    o=FM(TX,"fr",rr(.55,.63,.11).difference(rr(.47,.55,.08)),1.395,.07,BLK,TIP,.005)
    if fi==0:
        for m,(ys,zs) in zip(LEDM,(([-.36+.12*i for i in range(7)],[.585]),([-.51],[-.42+.14*i for i in range(7)]),([.51],[-.42+.14*i for i in range(7)]))):
            for y in ys:
                for z in zs: bx("led",.07,.07,.03,m,TIP,.01,0).matrix_local=Matrix.Translation((1.47,y,z))@TX
        C=empty("camu",TIP); C.matrix_local=Matrix.Translation((2.27,0,0))@Matrix.Rotation(-math.pi/2,4,'Y'); bx("cb",.52,.46,.10,PCB,C,.03,.01); bx("cb2",.34,.34,.14,CHIP,C,.03,.015).location=(0,0,.10); lathe("cl",[(.0,.24),(.15,.24),(.155,.25),(.155,.36),(.14,.38),(.10,.38),(.08,.34),(0,.34)],GLO,C,80,.006); lathe("cl2",[(0,.372),(.05,.368),(.09,.350)],GLP,C,60,0); lathe("cl3",[(.142,.382),(.150,.386),(.156,.380)],GOLD,C,80,0)
        for s in(-1,1):
            for k in range(4): bx("cc",.04,.06,.03,GOLD,C,.005,0).location=(s*.21,-.13+.09*k,.10)
    # post to the joint
    for sy in(-1,1): o=FM(Matrix.Translation((0,sy*.26,0))@S2,"po",Polygon([(1.66,.60),(2.24,.60),(2.44,1.42),(2.44,1.78),(2.30,1.90),(1.86,1.90),(1.72,1.78),(1.70,1.42)]).buffer(-.06).buffer(.06).difference(Point(1.90,1.65).buffer(.07)).difference(Point(2.22,1.65).buffer(.07)),0,.08,hm if 0 else DRK,TIP,.012)
    BARS=[]
    for off in(0,.40):
        B=empty("bar",F); pol=LineString([(0,0),(LL,0)]).buffer(.15,16); 
        for sy in(-1,1): o=FM(Matrix.Translation((0,sy*(.33 if off==0 else .17),0))@S2,"lk",pol.difference(LineString([(.32,0),(LL-.32,0)]).buffer(.055)),0,.07,SIL,B,.012)
        for x in(0,LL): o=lathe("pv",[(0,-.46),(.10,-.46),(.12,-.44),(.12,.44),(.10,.46),(0,.46)],REDM if off==0 else GOLD,B,48,.006); o.matrix_local=Matrix.Translation((x,0,0))@Matrix.Rotation(math.pi/2,4,'X')
        BARS.append((B,off))
    FING.append((F,TIP,G,BARS)); curve("cable",[(1.0,.0,3.9),(1.25,.0,4.05),(1.35,.0,4.5),(1.15,.0,5.0),(.95,.0,5.5),(.86,.0,5.9)],.045,CAB,F,6)
def grip(o_,dz): # o_: opening of the fingers, dz: egg slip relative to the hand
    x2=.98+o_; z2=-math.sqrt(LL*LL-x2*x2); lift=z2+1.61
    for F,TIP,G,BARS in FING:
        TIP.location=(o_,0,lift+.0); setgel(G,o_,dz-lift)
        for B,off in BARS: B.location=J1+V((off*.8,0,0)); B.rotation_euler=(0,math.atan2(-z2,x2),0)
AL=[area((-6,-6,5),(0,0,1),3.2,330,(.82,.91,1),8),area((6,-1,5),(0,0,1.4),2.2,230,(.86,.93,1),7.5),area((5,-6,-1.0),(0,0,.2),1.6,110,(1,.60,.32),5),area((0,6,3),(0,0,1),3.0,260,(.70,.84,1),6)]
TL=area((3.5,-4.2,.4),(1.6,-1,.2),1.0,0,(.86,.93,1),1.4)
# ======== what the tiny camera sees: the inside of the gel skin ========
INS=empty("ins"); INS.location=(0,80,0); MEM=plain("mem",(.34,.34,.35),.42,.25); MY,MZ=np.meshgrid(np.linspace(-1.05,1.05,85),np.linspace(-1.6,1.6,129),indexing="ij"); nu,nv=MY.shape
MO=obj("mem",[(0,y,z) for y,z in zip(MY.ravel(),MZ.ravel())],[(i*nv+j,(i+1)*nv+j,(i+1)*nv+j+1,i*nv+j+1) for i in range(nu-1) for j in range(nv-1)],MEM,80,INS)
def hgt(y,z,D,cz): r2=y*y+((z-cz)*.86)**2; b=D-r2*.55; k=.035; return k*np.log1p(np.exp(np.clip(b/k,-30,30)))+.02*D/.1*np.exp(-r2/.5)*0
def setmem(D,cz): co=np.c_[hgt(MY,MZ,D,cz).ravel(),MY.ravel(),MZ.ravel()]; MO.data.vertices.foreach_set("co",co.ravel()); MO.data.update()
DOTM=plain("dotm",(.004,.004,.005),.5); LNM=emat("lnm",(.80,.94,1),2.6); DOTS=[]
for i in range(9):
    for j in range(15):
        y,z=-.72+.18*i,-1.26+.18*j; q=lathe("dt",[(0,.012),(.020,.010),(.026,0)],DOTM,INS,20,0); l=box("ln",1,.011,.004,.001) if False else None; ln=obj("ln",[(0,-.005,0),(0,.005,0),(0,.002,1),(0,-.002,1)],[(0,1,2,3)],LNM,10,INS); ln.visible_shadow=False; DOTS.append((q,ln,y,z))
IL=[]
for (px,py,pz),col,e_,sx in (((.42,0,1.95),(1,.05,.03),34,2.0),((.42,-1.35,0),(.05,1,.16),15,3.2),((.42,1.35,0),(.05,.20,1),38,3.2)): IL.append((area((px,80+py,pz),(.12,80,0),.22,e_,col,sx),e_))
for o,_ in IL: o.parent=None
def bg_plane():
    m=bpy.data.materials.new("bdm"); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N=t.nodes.new; e=N("ShaderNodeEmission"); o=N("ShaderNodeOutputMaterial"); tc=N("ShaderNodeTexCoord"); g=N("ShaderNodeTexGradient"); g.gradient_type="SPHERICAL"; mp=N("ShaderNodeMapping"); mp.vector_type="TEXTURE"; mp.inputs["Scale"].default_value=(24,34,1); c=N("ShaderNodeValToRGB"); c.color_ramp.interpolation="EASE"; q=c.color_ramp.elements; q[0].color=(.0010,.0011,.0017,1); q[1].color=(.020,.026,.042,1)
    for a,b in ((tc.outputs["Object"],mp.inputs[0]),(mp.outputs[0],g.inputs[0]),(g.outputs[0],c.inputs[0]),(c.outputs[0],e.inputs[0]),(e.outputs[0],o.inputs[0])): t.links.new(a,b)
    camera((0,-5,1),(0,0,1),50,2); q=obj("bdp",[(-90,-110,0),(90,-110,0),(90,110,0),(-90,110,0)],[(0,1,2,3)],m,par=sc.camera); q.location=(0,0,-70); q.visible_glossy=False; q.visible_diffuse=False
bg_plane(); setup(540,960,int(os.environ.get("SMP","8"))); sc.view_settings.exposure=-.30; sc.cycles.adaptive_threshold=.08; sc.cycles.adaptive_min_samples=4; sc.cycles.transparent_max_bounces=28
def kids(o): return [c for k in o.children for c in [k]+kids(k)]
