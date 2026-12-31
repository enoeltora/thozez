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

DP="/home/claude/spin/"; TILT=Matrix.Rotation(math.radians(20),4,'Y'); G=empty("g"); G.matrix_world=TILT; RG=2.0
def img(n,cs="Non-Color"): im=bpy.data.images.load(DP+n); im.colorspace_settings.name=cs; return im
def sphere(n,r,mat,par,nu=360,nv=180,disp=None):
    th=np.linspace(0,math.pi,nv+1); ph=np.linspace(-math.pi,math.pi,nu+1); T_,P_=np.meshgrid(th,ph,indexing="ij"); R_=np.full(T_.shape,r)
    if disp is not None: R_=R_+disp
    co=np.stack([R_*np.sin(T_)*np.cos(P_),R_*np.sin(T_)*np.sin(P_),R_*np.cos(T_)],-1).reshape(-1,3); a=np.arange(nv)[:,None]*(nu+1)+np.arange(nu)[None,:]; F=np.stack([a,a+nu+1,a+nu+2,a+1],-1).reshape(-1,4); me=bpy.data.meshes.new(n); me.from_pydata(co.tolist(),[],F.tolist()); uv=me.uv_layers.new(name="u"); li=np.empty(len(me.loops),np.int32); me.loops.foreach_get("vertex_index",li); U=np.stack([(P_/(2*math.pi)+.5),1-T_/math.pi],-1).reshape(-1,2)[li]; uv.data.foreach_set("uv",U.astype(np.float32).ravel()); me.polygons.foreach_set("use_smooth",[True]*len(me.polygons)); o=bpy.data.objects.new(n,me); sc.collection.objects.link(o); me.materials.append(mat); o.parent=par; return o

def loadgray(n): im=bpy.data.images.load(DP+n); w,h=im.size; p=np.empty(w*h*4,np.float32); im.pixels.foreach_get(p); return p.reshape(h,w,4)[::-1,:,0]
HG=loadgray("hgt.png"); nu,nv=900,450; yi=np.clip((np.arange(nv+1)/nv*2047).astype(int),0,2047); xi=np.clip((np.arange(nu+1)/nu*4095).astype(int),0,4095); LA_=loadgray("lnd.png"); D=(LA_[yi][:,xi]>.5)*.012+HG[yi][:,xi]*.030; D[:,-1]=D[:,0]
EAR=plain("ear",(.5,.5,.5),.5,.0); t=EAR.node_tree; N=t.nodes.new; L_=t.links.new; ti=N("ShaderNodeTexImage"); ti.image=img("col.png","sRGB"); tl=N("ShaderNodeTexImage"); tl.image=img("lnd.png"); th_=N("ShaderNodeTexImage"); th_.image=img("hgt.png"); mr=N("ShaderNodeMapRange"); mr.inputs[3].default_value=.13; mr.inputs[4].default_value=.62; bp=N("ShaderNodeBump"); bp.inputs["Strength"].default_value=.45; bp.inputs["Distance"].default_value=.02
no=N("ShaderNodeTexNoise"); no.noise_dimensions="4D"; no.name="WAVE"; no.inputs["Scale"].default_value=34; no.inputs["Detail"].default_value=4; tc=N("ShaderNodeTexCoord"); b2=N("ShaderNodeBump"); b2.name="WB"; b2.inputs["Strength"].default_value=.10; b2.inputs["Distance"].default_value=.012
for a_,b_ in((ti.outputs[0],P(EAR).inputs["Base Color"]),(tl.outputs[0],mr.inputs[0]),(mr.outputs[0],P(EAR).inputs["Roughness"]),(th_.outputs[0],bp.inputs["Height"]),(tc.outputs["Object"],no.inputs[0]),(no.outputs[0],b2.inputs["Height"]),(b2.outputs[0],bp.inputs["Normal"]),(bp.outputs[0],P(EAR).inputs["Normal"])): L_(a_,b_)
SPIN=empty("spin",G); EO=sphere("earth",RG,EAR,SPIN,nu,nv,D)
def veil(n,imn,col,s,rough=.8):
    m=plain(n,col,rough,0); t=m.node_tree; N=t.nodes.new; ti=N("ShaderNodeTexImage"); ti.image=img(imn); mu=N("ShaderNodeMath"); mu.operation="MULTIPLY"; mu.name="AL"; mu.inputs[1].default_value=s; t.links.new(ti.outputs[0],mu.inputs[0]); t.links.new(mu.outputs[0],P(m).inputs["Alpha"]); return m
def aset(m,v): m.node_tree.nodes["AL"].inputs[1].default_value=v
CLM=veil("clm","cld.png",(.80,.83,.88),.92); STM=veil("stm","stk.png",(.72,.84,.95),.0); AIRS=empty("airs",G); CLO=sphere("cloud",RG+.060,CLM,AIRS,240,120); AIR2=empty("air2",G); STO=sphere("streak",RG+.045,STM,AIR2,240,120); CLO.visible_shadow=True; STO.visible_shadow=False
ATMO=glowmat("atmo",(.16,.42,1),2.6,rim=True); AO=sphere("atm",RG+.085,ATMO,G,160,80); AO.visible_shadow=False; bset(ATMO,.0)
# axle, brake disc and the stand
AXS=empty("axs",SPIN); lathe("ax",[(0,-3.05),(.085,-3.05),(.085,3.02),(.05,3.06),(0,3.06)],SIL,AXS,64,.006); lathe("nut",[(0,2.10),(.20,2.10),(.24,2.13),(.24,2.20),(.17,2.24),(.12,2.24),(.12,2.30),(0,2.30)],DRK,AXS,64,.01)
hl=[Point(.80*math.cos(a),.80*math.sin(a)).buffer(.026) for a in np.linspace(0,2*math.pi,36)[:-1]]+[Point(.66*math.cos(a+.09),.66*math.sin(a+.09)).buffer(.022) for a in np.linspace(0,2*math.pi,36)[:-1]]+[Point(.92*math.cos(a+.09),.92*math.sin(a+.09)).buffer(.022) for a in np.linspace(0,2*math.pi,36)[:-1]]
from shapely.ops import unary_union as uu
flat("disc",Point(0,0).buffer(1.02,160).difference(uu(hl)).difference(Point(0,0).buffer(.05)),-2.52,.055,metal("dsc",(.17,.175,.19),.32,scr=.08),AXS,.004); lathe("hat",[(0,-2.36),(.36,-2.36),(.42,-2.42),(.44,-2.50),(.30,-2.56),(0,-2.56)],DRK,AXS,96,.01); lathe("low",[(0,-2.12),(.24,-2.12),(.26,-2.16),(.26,-2.24),(0,-2.24)],DRK,AXS,64,.01)
STD=empty("std",G); RA=2.62; pts=[(RA*math.cos(a)*-1,0,RA*math.sin(a)) for a in np.linspace(math.radians(-90),math.radians(90),90)]
arcp=[]; 
for w_0 in(-.10,.10): pass
sec=[(-.055,-.13),(.055,-.13),(.055,.13),(-.055,.13)]; vs=[];fs=[]; nA=110
for i_ in range(nA+1):
    a=math.radians(-98+196*i_/nA)
    for dr,dy in sec: r_=RA+.30+dr; vs.append((-r_*math.cos(a),dy,r_*math.sin(a)))
for i_ in range(nA):
    for q in range(4): fs.append((i_*4+q,i_*4+(q+1)%4,(i_+1)*4+(q+1)%4,(i_+1)*4+q))
fs+=[(0,1,2,3),(nA*4+3,nA*4+2,nA*4+1,nA*4)]; o=obj("mer",vs,fs,DRK,30,STD); bv=o.modifiers.new("b","BEVEL"); bv.width=.018; bv.segments=3; bv.limit_method="ANGLE"
for k in range(-8,9): a=math.radians(k*10); box("tick",(.012,.012,.10 if k%3 else .20),(-(RA+.241)*math.cos(a),-.02,(RA+.241)*math.sin(a)),SIL,rot=(math.pi/2,0,0),b=.001,par=STD)
for z,s in((2.86,1),(-2.86,-1)): lathe("brg",[(.09,-.13),(.21,-.13),(.23,-.10),(.23,.10),(.21,.13),(.09,.13)],SIL,STD,64,.01).location=(0,0,z); 
CAL=empty("cal",STD); CAL.rotation_euler.z=math.radians(-62)     # caliper towards the camera
JAW=[]
for s in(1,-1): o=flat("jaw",sbox(.62,-.34,1.16,.34).buffer(-.10).buffer(.10),0,.16,MAG,CAL,.035); JAW.append((o,s)); 
PADS=[]
for s in(1,-1): PADS.append((flat("pad",sbox(.60,-.27,.98,.27).buffer(-.05).buffer(.05),0,.05,BLK,CAL,.01),s))
box("back",(.20,.60,.62),(1.17,0,-2.52),MAG,b=.05,par=CAL); 
for y in(-.17,.17): lathe("bolt",[(0,0),(.055,0),(.055,.05),(0,.05)],SIL,CAL,24,.008).location=(1.17,y,-2.21)
curve("hose",[(1.27,0,-2.6),(1.6,.05,-2.7),(1.9,.4,-2.9),(1.7,1.2,-3.1),(.6,1.8,-3.3)],.035,BLK,CAL,6)
def brake(u): 
    for o,s in JAW: o.location.z=-2.52+s*(.165+.05*(1-u))
    for o,s in PADS: o.location.z=-2.52+s*(.054+.055*(1-u))
BASE=empty("base"); bp0=TILT@V((-(RA+.30)*math.cos(math.radians(-52)),0,(RA+.30)*math.sin(math.radians(-52)))); FZ=-3.55
lathe("bs",[(0,FZ),(1.75,FZ),(1.80,FZ+.05),(1.80,FZ+.16),(1.70,FZ+.24),(.55,FZ+.34),(.30,FZ+.50),(.24,FZ+.85),(0,FZ+.85)],DRK,BASE,160,.03).location=(-.35,0,0); lathe("bs2",[(1.805,FZ+.08),(1.812,FZ+.09),(1.812,FZ+.12),(1.805,FZ+.13)],MAG,BASE,160,0).location=(-.35,0,0); lathe("post",[(0,FZ+.6),(.17,FZ+.6),(.17,FZ+1.02),(0,FZ+1.02)],SIL,BASE,64,.02).location=(-.35,0,0)
flat("floor",Point(0,0).buffer(18,64),FZ-.05,.1,plain("flo",(.009,.010,.014),.75,0),None,.01)
# the little figure
def pawn(par,s,m=MAG):
    e=empty("pw",par); lathe("p",[(0,0),(.40,0),(.44,.05),(.44,.12),(.36,.20),(.30,.24),(.22,.42),(.17,.72),(.17,.80),(.25,.84),(.25,.89),(.15,.92)]+[(.27*math.cos(a),1.13+.27*math.sin(a)) for a in np.linspace(-.9,math.pi/2,18)],m,e,72,.012); e.scale=(s,s,s); return e
PW=pawn(G,.17); PN=pawn(SPIN,.15)
def onsphere(o,lat,ang,h=0,lean=0): # feet on the ground, head away from the centre, lean = forward (east)
    up=V((math.cos(lat)*math.cos(ang),math.cos(lat)*math.sin(ang),math.sin(lat))); e_=V((-math.sin(ang),math.cos(ang),0)); u2=(up*math.cos(lean)+e_*math.sin(lean)).normalized(); x=(e_-u2*e_.dot(u2)).normalized(); y=u2.cross(x); o.location=up*(RG+.034+h); o.rotation_euler=Matrix((x,y,u2)).transposed().to_euler()
# wind lines that keep going
WLM=emat("wlm",(.62,.84,1),2.6); WLS=[]
for k in range(110):
    la=math.asin(random.uniform(-.93,.93)); r_=(RG+random.uniform(.07,.22)); ln=random.uniform(.10,.34); n=12; vs=[];fs=[]
    for i_ in range(n+1):
        q=ln*(i_/n-.5); w=.0052*math.sin(math.pi*i_/n)+.0004; p=V((r_*math.cos(la)*math.cos(q),r_*math.cos(la)*math.sin(q),r_*math.sin(la))); up=p.normalized(); nn=V((0,0,1))-up*up.z; nn.normalize()
        for a in range(5): b_=2*math.pi*a/5; vs.append(tuple(p+nn*w*math.cos(b_)+up*w*math.sin(b_)))
    for i_ in range(n):
        for a in range(5): fs.append((i_*5+a,i_*5+(a+1)%5,(i_+1)*5+(a+1)%5,(i_+1)*5+a))
    o=obj("wl",vs,fs,WLM,80,G); o.visible_shadow=False; WLS.append((o,random.uniform(0,2*math.pi),random.uniform(.9,1.35),random.random()))
LG=[area((-7,-7,6),(0,0,0),3.6,900,(.92,.95,1),10),area((7,-4,4),(0,0,0),2.0,260,(.70,.84,1),9),area((2,7,5),(0,0,.5),3.0,620,(.55,.75,1),8.5),area((5,-7,-3),(0,0,-1.5),1.6,130,(1,.62,.34),7)]
def bg_plane():
    m=bpy.data.materials.new("bdm"); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N=t.nodes.new; e=N("ShaderNodeEmission"); o=N("ShaderNodeOutputMaterial"); tc=N("ShaderNodeTexCoord"); g=N("ShaderNodeTexGradient"); g.gradient_type="SPHERICAL"; mp=N("ShaderNodeMapping"); mp.vector_type="TEXTURE"; mp.inputs["Scale"].default_value=(24,34,1); c=N("ShaderNodeValToRGB"); c.color_ramp.interpolation="EASE"; q=c.color_ramp.elements; q[0].color=(.0010,.0011,.0017,1); q[1].color=(.020,.026,.042,1)
    for a,b in ((tc.outputs["Object"],mp.inputs[0]),(mp.outputs[0],g.inputs[0]),(g.outputs[0],c.inputs[0]),(c.outputs[0],e.inputs[0]),(e.outputs[0],o.inputs[0])): t.links.new(a,b)
    camera((0,-5,1),(0,0,1),50,2); q=obj("bdp",[(-90,-110,0),(90,-110,0),(90,110,0),(-90,110,0)],[(0,1,2,3)],m,par=sc.camera); q.location=(0,0,-70); q.visible_glossy=False; q.visible_diffuse=False
bg_plane(); setup(540,960,int(os.environ.get("SMP","8"))); sc.view_settings.exposure=-.30; sc.cycles.adaptive_threshold=.08; sc.cycles.adaptive_min_samples=4; sc.cycles.transparent_max_bounces=28
def kids(o): return [c for k in o.children for c in [k]+kids(k)]
