import sys; sys.path.insert(0,"/home/claude/real")
from wkit import *
import time
random.seed(9); V=Vector
bg=studio_env(base=(.006,.007,.011),boxes=[(-158,16,7,40,6,(.80,.90,1),5),(8,14,5,30,3,(.72,.85,1),5),(64,10,8,40,5,(.78,.88,1),8),(175,55,34,7,2.6,(1,.97,.93),10),(140,0,10,30,4.0,(1,.58,.30),8),(-122,10,8,40,.10,(.75,.86,1),12),(-60,38,20,16,.85,(.62,.78,1),20),(30,62,16,8,.5,(.7,.82,1),12)])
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
GL=glass("gl",(.95,.97,1),(.20,.30,.44)); GLP=glass("glp",(.80,.72,.95),(.75,.45,1))
def bx(n,x,y,z,mat,par,r=.05,b=.02): return flat(n,sbox(-x/2,-y/2,x/2,y/2).buffer(-r).buffer(r),0,z,mat,par,b)
def glowmat(n,col,pw=2.2,rim=False,noise=None):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N=t.nodes.new; L_=t.links.new; e=N("ShaderNodeEmission"); e.inputs[0].default_value=(*col,1); tr=N("ShaderNodeBsdfTransparent"); ad=N("ShaderNodeAddShader"); lw=N("ShaderNodeLayerWeight"); lw.inputs[0].default_value=.5; inv=N("ShaderNodeMath"); inv.operation="SUBTRACT"; inv.inputs[0].default_value=1; pwn=N("ShaderNodeMath"); pwn.operation="POWER"; pwn.inputs[1].default_value=pw; mu=N("ShaderNodeMath"); mu.operation="MULTIPLY"; mu.name="S"; o=N("ShaderNodeOutputMaterial"); L_(lw.outputs["Facing"],inv.inputs[1]); L_(lw.outputs["Facing"] if rim else inv.outputs[0],pwn.inputs[0]); s=pwn.outputs[0]
    if noise:
        tc=N("ShaderNodeTexCoord"); no=N("ShaderNodeTexNoise"); no.noise_dimensions="4D"; no.name="NO"; no.inputs["Scale"].default_value=noise; no.inputs["Detail"].default_value=5; no.inputs["Distortion"].default_value=.8; mr=N("ShaderNodeMapRange"); mr.inputs[1].default_value=.38; mr.inputs[2].default_value=.70; a=N("ShaderNodeMath"); a.operation="MULTIPLY"; L_(tc.outputs["Object"],no.inputs[0]); L_(no.outputs[0],mr.inputs[0]); L_(s,a.inputs[0]); L_(mr.outputs[0],a.inputs[1]); s=a.outputs[0]
    L_(s,mu.inputs[0]); mu.inputs[1].default_value=1; L_(mu.outputs[0],e.inputs[1]); L_(e.outputs[0],ad.inputs[0]); L_(tr.outputs[0],ad.inputs[1]); L_(ad.outputs[0],o.inputs[0]); return m
def togl(m,col=(.90,.94,1),rim=(.34,.46,.72)):
    """adds a switch: solid to clear glass"""
    t=m.node_tree; out=[n for n in t.nodes if n.type=="OUTPUT_MATERIAL"][0]; s=out.inputs[0].links[0].from_socket; N=t.nodes.new; mix=N("ShaderNodeMixShader"); mix.name="GL"; gl=N("ShaderNodeBsdfTransparent"); gl.inputs[0].default_value=(*col,1); g2=N("ShaderNodeBsdfGlossy"); g2.inputs["Roughness"].default_value=.05; g2.inputs[0].default_value=(*rim,1); lw=N("ShaderNodeLayerWeight"); lw.inputs[0].default_value=.24; m2=N("ShaderNodeMixShader"); t.links.new(lw.outputs["Fresnel"],m2.inputs[0]); t.links.new(gl.outputs[0],m2.inputs[1]); t.links.new(g2.outputs[0],m2.inputs[2]); t.links.new(s,mix.inputs[1]); t.links.new(m2.outputs[0],mix.inputs[2]); t.links.new(mix.outputs[0],out.inputs[0]); mix.inputs[0].default_value=0; return m
def gset(m,v): m.node_tree.nodes["GL"].inputs[0].default_value=v
def cyls(n,pts,r,z0,z1,mat,par,N=10):
    vs=[];fs=[]
    for x,y in pts:
        b=len(vs); vs+=[(x+r*math.cos(2*math.pi*i/N),y+r*math.sin(2*math.pi*i/N),z) for z in(z0,z1) for i in range(N)]; fs+=[(b+i,b+(i+1)%N,b+N+(i+1)%N,b+N+i) for i in range(N)]+[tuple(b+N+i for i in range(N)),tuple(b+N-1-i for i in range(N))]
    return obj(n,vs,fs,mat,40,par)

CARD=empty("card"); HST=empty("host"); TWR=empty("twr"); OX=40.; TWR.location=(OX,0,0)
# ---------- memory card and reader ----------
SHL=togl(plain("shl",(.014,.016,.022),.26,.7),(.90,.94,1),(.34,.46,.72)); FLO=plain("flo",(.010,.012,.017),.20,.5); HB=metal("hb",(.15,.158,.18),.24,scr=.05); HB2=metal("hb2",(.36,.38,.42),.20,scr=.05); SLT=plain("slt",(.003,.003,.004),.6); STR=plain("stripe",(.62,.010,.016),.20,1.); GB=plain("gb",(.010,.055,.050),.32,.5); CH=plain("chb",(.016,.017,.021),.20,.7)
CW,CHH,CT=2.1,2.9,.20; SY=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
def up(o,x,y,z): o.matrix_local=Matrix.Translation((x,y,z))@SY; return o      # plate standing, facing -y
shape=Polygon([(-CW/2,0),(CW/2,0),(CW/2,CHH-.42),(CW/2-.42,CHH),(-CW/2,CHH)]).buffer(-.09).buffer(.09)
shape=shape.difference(sbox(-CW/2-.05,CHH-1.15,-CW/2+.055,CHH-.85).buffer(-.02).buffer(.02))
up(flat("bdy",shape,0,CT,SHL,CARD,.03),0,0,0)
DEC=[up(flat("str",sbox(-CW/2+.16,CHH-.62,CW/2-.50,CHH-.50).buffer(-.03).buffer(.03),0,.02,STR,CARD,.005),0,-CT/2-.006,0)]
for i in range(8): up(flat("gc",sbox(-.085,0,.085,.50).buffer(-.03).buffer(.03),0,.02,GOLD,CARD,.005),-.84+.24*i,-CT/2-.004,.07)
up(flat("pcb",sbox(-.92,.10,.92,2.30).buffer(-.05).buffer(.05),0,.035,GB,CARD,.005),0,.03,0)
up(flat("chp",sbox(-.66,.82,.66,2.12).buffer(-.03).buffer(.03),0,.05,CH,CARD,.008),0,-.02,0); up(flat("ctl",sbox(-.30,-.0,.30,.0+.01),0,.01,CH,CARD,0),0,.05,.7)
for i in range(7): box("pc",(.05,.03,.09),(-.72+.24*i,-.005,.70),TIN_ if False else SIL,b=.006,par=CARD)
for i in range(8): o=curve("tr",[(-.84+.24*i,.008,.56),(-.84+.24*i,.008,.62),(-.56+.16*i,.008,.76),(-.56+.16*i,.008,.84)],.007,GOLD,CARD,2)
DOT=emat("dot",(1,.07,.025),0); R=np.random.RandomState(2); vs=[];fs=[]
for i in range(30):
    for j in range(30):
        if R.rand()<.52: x=-.60+1.20*i/29; z=.88+1.18*j/29; b=len(vs); s_=.0125; vs+=[(x-s_,-.052,z-s_),(x+s_,-.052,z-s_),(x+s_,-.052,z+s_),(x-s_,-.052,z+s_)]; fs.append((b,b+1,b+2,b+3))
DT=obj("dots",vs,fs,DOT,par=CARD); DT.visible_shadow=False
hs=sbox(-2.5,-1.15,2.5,1.15).buffer(-.25).buffer(.25).difference(sbox(-CW/2-.05,-CT/2-.045,CW/2+.05,CT/2+.045))
flat("hst",hs,-.33,.66,HB,HST,.05); flat("hsl",sbox(-CW/2-.14,-CT/2-.13,CW/2+.14,CT/2+.13).buffer(-.06).buffer(.06).difference(sbox(-CW/2-.05,-CT/2-.045,CW/2+.05,CT/2+.045)),.008,.025,HB2,HST,.006); box("hbt",(CW+.2,.4,.02),(0,0,-.62),SLT,b=0,par=HST)
LED=emat("led",(.25,.75,1),6); box("led",(.34,.012,.035),(-1.9,-1.148,-.30),LED,b=.004,par=HST)
flat("flr",Point(0,0).buffer(60,96),-.71,.1,FLO,None,.01)
# ---------- the tower of cells ----------
NL=64; PZ=.12; PT=.074; XW=2.0; DP=1.55; PX=.40; RH=.150; RT=.135; RW=.110; RC=.076; RK=.036; HZ=NL*PZ
GAT=metal("gat",(.42,.44,.49),.24,scr=.05); INS=plain("ins",(.030,.034,.044),.22,.5); TRP=metal("trp",(.62,.30,.075),.30,scr=.05); WAL_=plain("wal",(.10,.25,.42),.07,1.); WAL_.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value=(.20,.55,1,1); CHN=metal("chn",(.060,.11,.16),.26,scr=.05); COR=plain("cor",(.012,.014,.018),.5,.2); COPP=metal("copp",(.80,.42,.20),.20,scr=.04); BASE=metal("bas",(.13,.135,.155),.20,scr=.05); BLK_=plain("blo",(.10,.11,.14),.3,.5)
NX=9; XS=[(i-(NX-1)/2)*PX for i in range(NX)]; holes=unary_union([Point(x,0).buffer(RH,48) for x in XS]); STEP=.055; SEL=40; SZ=.10+SEL*PZ+PT/2
me0=None
def lay(k): return XW+.12+(NL-1-k)*STEP
PL=[]
for k in range(NL):
    g=sbox(-XW,0,lay(k),DP).difference(holes); o=flat("gt",g,.10+k*PZ+PT/2,PT,GAT,TWR,.006,2); PL.append(o); g2=sbox(-XW,.006,lay(k),DP).difference(holes); flat("in",g2,.10+k*PZ+PT+(PZ-PT)/2,PZ-PT-.004,INS,TWR,0,1)
GSEL=metal("gsel",(.42,.44,.49),.24,scr=.05); P(GSEL).inputs["Emission Color"].default_value=(.16,.55,1,1); PL[SEL].data.materials.clear(); PL[SEL].data.materials.append(GSEL)
half=lambda r1,r0,x: Point(x,0).buffer(r1,48).difference(Point(x,0).buffer(r0,48)).intersection(sbox(x-1,.0,x+1,1)) if r0 else Point(x,0).buffer(r1,48).intersection(sbox(x-1,.0,x+1,1))
for x in XS:
    for n,r1,r0,m_,dy in(("bo",RH-.001,RT,BLK_,.004),("tp",RT,RW,TRP,.016),("wl",RW,RC,WAL_,-.006),("cn",RC,RC-.016,CHN,.004)): flat(n,half(r1,r0,x).intersection(sbox(x-1,dy,x+1,2)) if dy>0 else half(r1,r0,x).union(sbox(x-r1,dy,x-r0,.001)).union(sbox(x+r0,dy,x+r1,.001)),.06+HZ/2,HZ+.02,m_,TWR,.0015 if n!="bo" else 0,2)
TOPZ=.08+HZ
rows=[(x+(PX/2 if r%2 else 0),.36*(r)) for r in range(1,5) for x in XS if -XW+.1<x+(PX/2 if r%2 else 0)<XW-.05 and .36*r<DP-.1]
cyls("tpil",rows,.085,TOPZ-.06,TOPZ+.05,CHN,TWR,24); cyls("tpl2",[(x,.0) for x in XS] and rows,.045,TOPZ+.05,TOPZ+.11,COPP,TWR,16)
for i in range(18): x=-XW+.2+.215*i; box("bl",(.05,DP-.06,.035),(x,DP/2+.02,TOPZ+.13),COPP,b=.006,par=TWR)
cp=[]; 
for k in range(NL-1): x=lay(k)-STEP*.5; cp.append((x,(.25,.65,1.05)[k%3],.10+k*PZ+PT))
vs=[];fs=[]; N=10
for x,y,z in cp:
    b=len(vs); vs+=[(x+.016*math.cos(2*math.pi*i/N),y+.016*math.sin(2*math.pi*i/N),q) for q in(z,TOPZ+.02) for i in range(N)]; fs+=[(b+i,b+(i+1)%N,b+N+(i+1)%N,b+N+i) for i in range(N)]+[tuple(b+N+i for i in range(N))]
obj("cts",vs,fs,COPP,40,TWR)
flat("bsl",sbox(-XW-1.2,-.9,XW+5.2,DP+1.2).buffer(-.1).buffer(.1),-.07,.20,BASE,TWR,.03)
flat("fl2",Point(0,0).buffer(50,64),-.25,.1,FLO,TWR,.01)
# electrons in the chosen cell
ELM=emat("elm",(1,.06,.02),7); NE=26; EL=[]; R=np.random.RandomState(5); e0=None
for i in range(NE):
    if e0 is None: o=lathe("el",[(0,-.0105),*[(.0105*math.cos(a),.0105*math.sin(a)) for a in np.linspace(-1.5,1.5,12)],(0,.0105)],ELM,TWR,16,0); e0=o.data
    else: o=bpy.data.objects.new("el",e0); sc.collection.objects.link(o); o.parent=TWR
    o.visible_shadow=False; s_=1 if i%2 else -1; EL.append((o,s_,(RK+.008+R.rand()*(RC-RK-.016)),(R.rand()-.5)*.52,(RW+.0125+ (RT-RW-.025)*R.rand()),((i//2)+.5)/(NE/2)*PT*1.5-PT*.75,R.rand()*.9,R.rand()*6.28))
ELL=bpy.data.lights.new("ell","POINT"); ELL.color=(1,.14,.05); ELL.shadow_soft_size=.05; ELO=bpy.data.objects.new("ell",ELL); sc.collection.objects.link(ELO); ELO.parent=TWR; ELO.location=(0,-.16,SZ); ELO.visible_glossy=False
# worn spots in the wall
WR=emat("wr",(1,.55,.20),2.); WS=[]; R=np.random.RandomState(8)
for i in range(22):
    s_=1 if i%2 else -1; x=s_*(RC+.006+R.rand()*(RW-RC-.012)); z=SZ+(R.rand()-.5)*PT*1.7; q=.0018+.0022*R.rand(); o=obj("ws",[(x+q*a*(1+.5*R.rand()),-.0066,z+q*b_*(1.6+.8*R.rand())) for a,b_ in((1,0),(.3,.8),(-.7,.6),(-1,-.1),(-.2,-.9),(.7,-.5))],[tuple(range(6))],WR,par=TWR); o.visible_shadow=False; WS.append((o,i/22))
LG=[area((-5,-7,6.5),(0,0,1),3.4,520,(.82,.91,1),9),area((6.5,-4.5,4),(0,0,1),2.6,300,(.80,.90,1),8),area((1,7,5),(0,0,1.5),4.,300,(.62,.80,1),8),area((4.,-6,.6),(0,0,.8),1.3,110,(1,.60,.32),5)]
LG2=[area((OX-6,-9,9),(OX,0,4),4.5,1250,(.82,.91,1),12),area((OX+9,-6,8),(OX+1.5,0,4),3.5,900,(.80,.90,1),11),area((OX+2,8,10),(OX,0,6),4.,500,(.62,.80,1),8),area((OX+7,-8,1.2),(OX+1,0,2),2.,330,(1,.60,.32),6)]
CELL=area((OX-1.0,-1.0,SZ+.8),(OX,0,SZ),.35,0,(.86,.93,1),.5); LG[2].visible_glossy=LG2[2].visible_glossy=False
def bg_plane():
    m=bpy.data.materials.new("bdm"); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N=t.nodes.new; e=N("ShaderNodeEmission"); o=N("ShaderNodeOutputMaterial"); tc=N("ShaderNodeTexCoord"); g=N("ShaderNodeTexGradient"); g.gradient_type="SPHERICAL"; mp=N("ShaderNodeMapping"); mp.vector_type="TEXTURE"; mp.inputs["Scale"].default_value=(24,34,1); c=N("ShaderNodeValToRGB"); c.color_ramp.interpolation="EASE"; q=c.color_ramp.elements; q[0].color=(.0010,.0011,.0017,1); q[1].color=(.020,.026,.042,1)
    for a,b in ((tc.outputs["Object"],mp.inputs[0]),(mp.outputs[0],g.inputs[0]),(g.outputs[0],c.inputs[0]),(c.outputs[0],e.inputs[0]),(e.outputs[0],o.inputs[0])): t.links.new(a,b)
    camera((0,-5,1),(0,0,1),50,2); q=obj("bdp",[(-90,-110,0),(90,-110,0),(90,110,0),(-90,110,0)],[(0,1,2,3)],m,par=sc.camera); q.location=(0,0,-60); q.visible_glossy=False; q.visible_diffuse=False
bg_plane(); setup(540,960,int(os.environ.get("SMP","8"))); sc.view_settings.exposure=-.30; sc.cycles.adaptive_threshold=.08; sc.cycles.adaptive_min_samples=4; sc.cycles.transparent_max_bounces=28
def kids(o): return [c for k in o.children for c in [k]+kids(k)]
