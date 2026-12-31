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
def glowmat(n,col,pw=2.2,rim=False,noise=None):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N=t.nodes.new; L_=t.links.new; e=N("ShaderNodeEmission"); e.inputs[0].default_value=(*col,1); tr=N("ShaderNodeBsdfTransparent"); ad=N("ShaderNodeAddShader"); lw=N("ShaderNodeLayerWeight"); lw.inputs[0].default_value=.5; inv=N("ShaderNodeMath"); inv.operation="SUBTRACT"; inv.inputs[0].default_value=1; pwn=N("ShaderNodeMath"); pwn.operation="POWER"; pwn.inputs[1].default_value=pw; mu=N("ShaderNodeMath"); mu.operation="MULTIPLY"; mu.name="S"; o=N("ShaderNodeOutputMaterial"); L_(lw.outputs["Facing"],inv.inputs[1]); L_(lw.outputs["Facing"] if rim else inv.outputs[0],pwn.inputs[0]); s=pwn.outputs[0]
    if noise:
        tc=N("ShaderNodeTexCoord"); no=N("ShaderNodeTexNoise"); no.noise_dimensions="4D"; no.name="NO"; no.inputs["Scale"].default_value=noise; no.inputs["Detail"].default_value=5; no.inputs["Distortion"].default_value=.8; mr=N("ShaderNodeMapRange"); mr.inputs[1].default_value=.38; mr.inputs[2].default_value=.70; a=N("ShaderNodeMath"); a.operation="MULTIPLY"; L_(tc.outputs["Object"],no.inputs[0]); L_(no.outputs[0],mr.inputs[0]); L_(s,a.inputs[0]); L_(mr.outputs[0],a.inputs[1]); s=a.outputs[0]
    L_(s,mu.inputs[0]); mu.inputs[1].default_value=1; L_(mu.outputs[0],e.inputs[1]); L_(e.outputs[0],ad.inputs[0]); L_(tr.outputs[0],ad.inputs[1]); L_(ad.outputs[0],o.inputs[0]); return m

SIC=metal("sic",(.25,.265,.31),.13,scr=.03); GRA=plain("gra",(.016,.016,.019),.42,.25); GRC=plain("grc",(.030,.028,.030),.5,.1); QTZ=plain("qtz",(.60,.55,.50),.30,.6); INSU=plain("insu",(.05,.052,.06),.75,.0); CHU=metal("chu",(.36,.37,.40),.22,scr=.05)
def hotmat(n,col,s,sc_=2.2):
    m=plain(n,(.02,.006,.002),.30,.10); P(m).inputs["Specular IOR Level"].default_value=.12; t=m.node_tree; N=t.nodes.new; no=N("ShaderNodeTexNoise"); no.noise_dimensions="4D"; no.name="NO"; no.inputs["Scale"].default_value=sc_; no.inputs["Detail"].default_value=3; no.inputs["Distortion"].default_value=.6; tc=N("ShaderNodeTexCoord"); mr=N("ShaderNodeMapRange"); mr.inputs[1].default_value=.3; mr.inputs[2].default_value=.7; mr.inputs[3].default_value=.62; mr.inputs[4].default_value=1.25; mu=N("ShaderNodeMath"); mu.operation="MULTIPLY"; mu.name="S"; mu.inputs[1].default_value=s; P(m).inputs["Emission Color"].default_value=(*col,1)
    for a_,b_ in((tc.outputs["Object"],no.inputs[0]),(no.outputs[0],mr.inputs[0]),(mr.outputs[0],mu.inputs[0]),(mu.outputs[0],P(m).inputs["Emission Strength"])): t.links.new(a_,b_)
    return m
MELT=hotmat("melt",(1,.150,.014),1.4); HEAT=hotmat("heat",(1,.16,.02),2.2,5.)
A0,A1=-38.,262.      # everything around the melt is cut open towards the camera
def arc(n,pr,mat,par,a0=A0,a1=A1,N=180,e=.015,cap=None):
    pr=fillet(pr,e) if e else pr; K=N+1; vs=[(r*math.cos(math.radians(a0+(a1-a0)*j/N)),r*math.sin(math.radians(a0+(a1-a0)*j/N)),z) for r,z in pr for j in range(K)]; o=obj(n,vs,[(i*K+j,i*K+j+1,(i+1)*K+j+1,(i+1)*K+j) for i in range(len(pr)-1) for j in range(N)],mat,40,par); out=[o]
    for a in(a0,a1): c_,s_=math.cos(math.radians(a)),math.sin(math.radians(a)); out.append(obj(n+"c",[(r*c_,r*s_,z) for r,z in pr],[tuple(range(len(pr)))],cap or mat,30,par))
    return out
closed=lambda p:p+[p[0]]
FUR=empty("fur")
cr=lambda r,b,h:[(r*math.sin(a),b+.55-.55*math.cos(a)) if False else (max(0,r-.45+.45*math.sin(a)) if a>0 else 0,b+.45-.45*math.cos(a)) for a in np.linspace(0,math.pi/2,14)]+[(r,h)]
def bowl(n,r0,r1,b0,b1,h,mat): p=[(0,b0)]+cr(r0,b0,h)+cr(r1,b1,h)[::-1]+[(0,b1)]; return arc(n,closed(p),mat,FUR,e=0)
bowl("quartz",1.50,1.57,-1.25,-1.32,.36,QTZ); bowl("graph",1.585,1.72,-1.335,-1.50,.24,GRC)
HTR=[]
for k in range(25):
    a=A0+4+(A1-A0-8)*k/24; HTR+=arc(f"h{k}",closed([(1.84,-1.35),(1.95,-1.35),(1.95,.28),(1.84,.28)]),HEAT,FUR,a-4.3,a+4.3,8,.01)
arc("ins",closed([(2.14,-1.75),(2.62,-1.75),(2.62,.52),(2.14,.52)]),INSU,FUR); arc("ins2",closed([(2.66,-1.85),(2.76,-1.85),(2.76,.62),(2.10,.62),(2.10,.55),(2.66,.55)]),DRK,FUR); arc("rim",closed([(2.765,.30),(2.785,.30),(2.785,.40),(2.765,.40)]),MAG,FUR,e=.004)
lathe("shaft",[(0,-1.52),(.62,-1.52),(.62,-1.62),(.34,-1.70),(.34,-3.4),(0,-3.4)],GRA,FUR,120,.02); arc("fl",closed([(.36,-1.86),(2.76,-1.86),(2.76,-1.98),(.36,-1.98)]),SIL,FUR)
MG=empty("mg",FUR); MG.location=(0,0,-1.245); mp_=[(0,1.245),(1.0,1.245),(1.40,1.247),(1.495,1.265)]+[(max(0,1.495-.45+.45*math.sin(a)),.45-.45*math.cos(a)) for a in np.linspace(math.pi/2,0,14)]+[(0,.0)]
MLT=arc("melt",mp_,MELT,MG,e=0)
RIP=[]; RIPM=glowmat("ripm",(1,.62,.26),.8)
def tor(n,R_,r,m,par,sq=1.,N=140): o=lathe(n,[(R_+r*math.cos(a),sq*r*math.sin(a)) for a in np.linspace(0,2*math.pi,16)],m,par,N,0,80); o.visible_shadow=False; return o
for k in range(3): RIP.append(tor("rip",1.,.030,RIPM,None,.4))
MEN=tor("men",1.,.022,emat("menm",(1,.55,.20),5),None,1.)
# the crystal: a turned shape whose lower end is always at the melt surface (or at the cut)
NS,NA=170,120; LN,LC,LB,LT=.95,.62,2.55,.0; RC=.86; LTOT=LN+LC+LB
def prof(s): # radius at distance s below the seed
    s=np.asarray(s,float); u=np.clip((s-LN)/LC,0,1); cone=.036+(RC-.036)*np.sin(u*math.pi/2)**1.25; r=np.where(s<.10,.060-.024*np.clip(s/.10,0,1),np.where(s<LN,.036+.0012*np.sin(s*46),cone)); return r+np.where(s>LN+LC*.6,.0045*np.sin(s*34)+.003*np.sin(s*13+1),0)
CRY=empty("cry"); ang=2*math.pi*np.arange(NA)/NA; facet=1+.012*np.maximum(0,np.cos(2*ang))**24+.012*np.maximum(0,np.cos(2*ang+math.pi))**24
vs=[(0,0,-i) for i in range(NS) for j in range(NA)]+[(0,0,-NS)]
CM=obj("cm",vs,[(i*NA+j,(i+1)*NA+j,(i+1)*NA+(j+1)%NA,i*NA+(j+1)%NA) for i in range(NS-1) for j in range(NA)]+[((NS-1)*NA+j,NS*NA,(NS-1)*NA+(j+1)%NA) for j in range(NA)],SIC,60,CRY)
def setcry(L): # visible length below the seed
    s=np.linspace(0,1,NS)*max(L,.002); R_=prof(s)[:,None]*(1+(facet[None,:]-1)*np.clip((s[:,None]-LN-LC*.5)/.4,0,1)); co=np.stack([R_*np.cos(ang)[None,:],R_*np.sin(ang)[None,:],np.repeat(-s[:,None],NA,1)],-1).reshape(-1,3); co=np.r_[co,[[0,0,-s[-1]]]]; CM.data.vertices.foreach_set("co",co.astype(np.float32).ravel()); CM.data.update()
bx("seed",.11,.11,.62,SIC,CRY,.012,.006).location=(0,0,.31); lathe("chuck",[(0,.42),(.12,.42),(.15,.46),(.15,.80),(.10,.92),(.04,.98),(0,.98)],GRA,CRY,80,.012); lathe("chr",[(.151,.58),(.156,.585),(.156,.635),(.151,.64)],MAG,CRY,80,0); lathe("cab",[(0,.95),(.022,.95),(.022,9),(0,9)],SIL,CRY,24,0)
# raw silicon chunks
CHK=[]
import mathutils
for k in range(64):
    r=1.18*math.sqrt(random.random()); a=math.radians(random.uniform(A0+16,A1-16)); z=random.uniform(-1.0,.22); s=random.uniform(.13,.27); bm=__import__("bmesh").new(); __import__("bmesh").ops.create_icosphere(bm,subdivisions=1,radius=1)
    for v in bm.verts: v.co*=random.uniform(.72,1.12)
    me=bpy.data.meshes.new("ck"); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new("ck",me); sc.collection.objects.link(o); me.materials.append(CHU); o.location=(r*math.cos(a),r*math.sin(a),z); o.scale=(s,s*random.uniform(.7,1),s*random.uniform(.6,1)); o.rotation_euler=[random.uniform(0,6) for _ in range(3)]; o.parent=FUR; b_=o.modifiers.new("b","BEVEL"); b_.width=.05; b_.segments=2; CHK.append((o,V(o.location),V(o.scale),random.random()))
# slices and the finished wafer
SLI=[]; NSL=17
for k in range(NSL): e=empty("sl",None); lathe("sd",[(0,-.018),(RC-.006,-.018),(RC,-.012),(RC,.012),(RC-.006,.018),(0,.018)],SIC,e,140,0); SLI.append(e)
WIRE=tor("wire",RC+.05,.010,emat("wirm",(1,.10,.05),7),None)
WG=empty("wg"); RW=1.0; WM=metal("wm",(.15,.155,.19),.07,scr=.01); flat("wf",Point(0,0).buffer(RW,160).difference(Point(0,-RW-.012).buffer(.045)),0,.024,WM,WG,.004); DS=.196; DIES=[]
for iy in range(9):
    for ix in range(9):
        x,y=(ix-4)*DS,(4-iy)*DS
        if max(math.hypot(x+a*DS/2,y+b*DS/2) for a in(-1,1) for b in(-1,1))>RW-.035: continue
        m=metal(f"dm{ix}{iy}",(.20,.20,.25),.12,scr=.02); P(m).inputs["Thin Film Thickness"].default_value=330+42*math.hypot(ix-4,iy-4)+12*ix; P(m).inputs["Thin Film IOR"].default_value=1.7; P(m).inputs["Emission Color"].default_value=(.35,.45,1,1)
        e=empty("de",WG); e.location=(x,y,.0135); d=DS-.022; flat("d",sbox(-d/2,-d/2,d/2,d/2),0,.003,m,e,0); q=random.Random(5)
        for bx_,by_,bw,bh in((-.045,.045,.07,.06),(.043,.05,.06,.05),(-.05,-.035,.055,.08),(.03,-.04,.085,.07)): flat("db",sbox(bx_-bw/2,by_-bh/2,bx_+bw/2,by_+bh/2),.003,.003,WM,e,0)
        DIES.append((e,m,list(e.children)))
# atoms: the liquid locks onto the crystal
ATG=empty("atg"); ATG.location=(0,60,0); ATM=bpy.data.materials.new("atm"); ATM.use_nodes=True; t=ATM.node_tree; pb=P(ATM); oi=t.nodes.new("ShaderNodeObjectInfo"); pb.inputs["Roughness"].default_value=.16; pb.inputs["Coat Weight"].default_value=.6; t.links.new(oi.outputs["Color"],pb.inputs["Base Color"]); t.links.new(oi.outputs["Color"],pb.inputs["Emission Color"]); t.links.new(oi.outputs["Alpha"],pb.inputs["Emission Strength"])
bm=__import__("bmesh").new(); __import__("bmesh").ops.create_uvsphere(bm,u_segments=28,v_segments=16,radius=.105); sph=bpy.data.meshes.new("sph"); bm.to_mesh(sph); bm.free(); sph.materials.append(ATM); [setattr(p,"use_smooth",True) for p in sph.polygons]
BON=metal("bon",(.42,.45,.52),.24,scr=.03); cylm=None; AT=[]; g_=.40
for lay in range(3):
    for iz in range(13):
        for ix in range(-4,5):
            x=ix*g_+(g_/2 if (iz%2) else 0); z=1.9-iz*g_*.86; y=lay*.42-.42+(.12 if ix%2 else -.0); o=bpy.data.objects.new("at",sph); sc.collection.objects.link(o); o.parent=ATG; rn=random.Random(k*7+ix*31+iz*101+lay*977); AT.append((o,V((x,y,z)),iz,rn.uniform(-1,1),[rn.uniform(0,6.28) for _ in range(6)],lay,ix))
BD=[]; look={(l,iz,ix):p for _,p,iz,_,_,l,ix in AT}; jit={(l,iz,ix):r for _,_,iz,r,_,l,ix in AT}
for (l,iz,ix),p in look.items():
    for q in((l,iz+1,ix),(l,iz+1,ix-1 if iz%2==0 else ix+1),(l+1,iz,ix)):
        if q in look: d=look[q]-p; o=lathe("bd",[(.026,0),(.026,1)],BON,ATG,12,0); o.location=p; o.rotation_euler=d.to_track_quat("Z","Y").to_euler(); BD.append((o,max(iz,q[1]),d.length,max(jit[(l,iz,ix)],jit[q])))
LG=[area((-6,-6,6),(0,0,1.2),3.2,330,(.82,.91,1),8.5),area((6,-3,6),(0,0,1.2),2.4,230,(.86,.93,1),8),area((0,6,5),(0,0,1.5),3.0,300,(.70,.84,1),7.5)]
WL=[area((-1.3,-7.4,4.6),(0,-1.5,2.05),2.4,0,(.80,.90,1),3.4),area((1.5,-7.2,4.2),(0,-1.5,2.05),1.0,0,(1,.62,.42),3.0)]
LA=[area((-4,54,4),(0,60,0),2.6,180,(.82,.91,1),6),area((4,55,3),(0,60,0),1.8,120,(.86,.93,1),6),area((0,57.5,-4.5),(0,60,-1.4),2.4,150,(1,.36,.08),5)]
def bg_plane():
    m=bpy.data.materials.new("bdm"); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N=t.nodes.new; e=N("ShaderNodeEmission"); o=N("ShaderNodeOutputMaterial"); tc=N("ShaderNodeTexCoord"); g=N("ShaderNodeTexGradient"); g.gradient_type="SPHERICAL"; mp=N("ShaderNodeMapping"); mp.vector_type="TEXTURE"; mp.inputs["Scale"].default_value=(24,34,1); c=N("ShaderNodeValToRGB"); c.color_ramp.interpolation="EASE"; q=c.color_ramp.elements; q[0].color=(.0010,.0011,.0017,1); q[1].color=(.020,.026,.042,1)
    for a,b in ((tc.outputs["Object"],mp.inputs[0]),(mp.outputs[0],g.inputs[0]),(g.outputs[0],c.inputs[0]),(c.outputs[0],e.inputs[0]),(e.outputs[0],o.inputs[0])): t.links.new(a,b)
    camera((0,-5,1),(0,0,1),50,2); q=obj("bdp",[(-90,-110,0),(90,-110,0),(90,110,0),(-90,110,0)],[(0,1,2,3)],m,par=sc.camera); q.location=(0,0,-70); q.visible_glossy=False; q.visible_diffuse=False
bg_plane(); setup(540,960,int(os.environ.get("SMP","8"))); sc.view_settings.exposure=-.30; sc.cycles.adaptive_threshold=.08; sc.cycles.adaptive_min_samples=4; sc.cycles.transparent_max_bounces=28
def kids(o): return [c for k in o.children for c in [k]+kids(k)]
