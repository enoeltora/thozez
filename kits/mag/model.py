import sys; sys.path.insert(0,"/home/claude/real")
from wkit import *
import time
random.seed(9); V=Vector
bg=studio_env(base=(.006,.007,.011),boxes=[(-62,14,7,56,6,(.80,.90,1),5),(66,8,5,56,8,(.78,.88,1),4),(175,55,34,7,3.2,(1,.97,.93),10),(140,0,10,30,4.0,(1,.58,.30),8),(-140,10,12,40,.7,(.75,.86,1),12),(0,84,40,5,2.6,(.85,.92,1),8),(20,-60,50,12,.7,(.7,.8,1),18)])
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
# shell that can turn to glass
SHM=metal("shm",(.46,.42,.38),.25,scr=.06); t=SHM.node_tree; out=[n for n in t.nodes if n.type=="OUTPUT_MATERIAL"][0]; mix=t.nodes.new("ShaderNodeMixShader"); mix.name="GL"; gl=t.nodes.new("ShaderNodeBsdfTransparent"); gl.inputs[0].default_value=(.93,.95,1,1); g2=t.nodes.new("ShaderNodeBsdfGlossy"); g2.inputs["Roughness"].default_value=.04; g2.inputs[0].default_value=(.30,.36,.48,1); lw=t.nodes.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value=.30; m2=t.nodes.new("ShaderNodeMixShader"); t.links.new(lw.outputs["Facing"],m2.inputs[0]); t.links.new(gl.outputs[0],m2.inputs[1]); t.links.new(g2.outputs[0],m2.inputs[2]); t.links.new(P(SHM).outputs[0],mix.inputs[1]); t.links.new(m2.outputs[0],mix.inputs[2]); t.links.new(mix.outputs[0],out.inputs[0]); mix.inputs[0].default_value=0

CONC=plain("conc",(.060,.064,.072),.62,0); CONL=plain("conl",(.11,.115,.125),.5,.1); PAN=plain("pan",(.012,.013,.017),.30,.5); RUB=plain("rub",(.012,.012,.013),.55,.1); WIN=plain("win",(.004,.005,.008),.05,1.); LINE=emat("line",(.16,.62,1),5); BODW=plain("bodw",(.42,.44,.48),.16,1.); LAMP=emat("lamp",(.72,.86,1),7); HLT=emat("hlt",(.85,.93,1),14)
# painted shell that can turn to glass
SHM2=SHM; P(SHM2).inputs["Metallic"].default_value=0; 
for l in list(P(SHM2).inputs["Base Color"].links)+list(P(SHM2).inputs["Roughness"].links): SHM2.node_tree.links.remove(l)
P(SHM2).inputs["Base Color"].default_value=(.055,.062,.080,1); P(SHM2).inputs["Roughness"].default_value=.22; P(SHM2).inputs["Coat Weight"].default_value=1.
def gset(v): SHM2.node_tree.nodes["GL"].inputs[0].default_value=v
TR_=empty("train"); Y0,Y1=-6.6,9.5
def sect(y): # half width, bottom, top at this place along the train
    u=np.clip((y-Y0)/4.6,0,1); w=.93*(1-(1-u)**2.6)**.62; b=.34+.20*(1-u)**3; t_=.62+1.88*(1-(1-u)**2.0)**.95; return max(w,.02),b,max(t_,b+.03)
def surf(y,a,off=0.): 
    w,b,t_=sect(y); zc=b+(t_-b)*.44; n=2/3.4; c_,s_=math.cos(a),math.sin(a); x=w*math.copysign(abs(c_)**n,c_); h=(t_-zc) if s_>0 else (zc-b); z=zc+h*math.copysign(abs(s_)**n,s_); k=1+off/max(w,.2); return (x*k,y,zc+(z-zc)*k)
def strip(n,y0,y1,a0,a1,mat,off=.004,ny=90,na=14,ends=True):
    vs=[surf(y0+(y1-y0)*i_/ny,a0+(a1-a0)*j_/na,off) for i_ in range(ny+1) for j_ in range(na+1)]; return obj(n,vs,[(i_*(na+1)+j_,(i_+1)*(na+1)+j_,(i_+1)*(na+1)+j_+1,i_*(na+1)+j_+1) for i_ in range(ny) for j_ in range(na)],mat,60,TR_)
BODY=empty("body",TR_); NA=96; ys=[Y0+4.8*(q/60)**1.7 for q in range(61)]+[Y0+4.8+(Y1-Y0-4.8)*q/40 for q in range(1,41)]
vs=[surf(y,2*math.pi*j_/NA) for y in ys for j_ in range(NA)]; SH=obj("shell",vs,[(i_*NA+j_,i_*NA+(j_+1)%NA,(i_+1)*NA+(j_+1)%NA,(i_+1)*NA+j_) for i_ in range(len(ys)-1) for j_ in range(NA)]+[tuple(range(NA))],SHM2,60,TR_)
D2=math.radians
DET=[strip("winR",-2.6,Y1,D2(17),D2(40),WIN),strip("winL",-2.6,Y1,D2(140),D2(163),WIN),strip("cock",-4.7,-3.0,D2(52),D2(128),WIN,.005,30,24),strip("redR",-4.4,Y1,D2(6),D2(8.2),LINE,.004,120,3),strip("redL",-4.4,Y1,D2(171.8),D2(174),LINE,.004,120,3),strip("nose",-6.5,-5.9,D2(20),D2(160),MAG,.004,20,30)]
for sx in(1,-1):
    a=D2(8) if sx>0 else D2(172); DET.append(strip("hl",-5.75,-5.25,min(a+.10*sx,a+.34*sx),max(a+.10*sx,a+.34*sx),HLT,.005,20,6))
for y in np.arange(-.9,Y1,2.4): DET.append(strip("jt",y,y+.012,0,2*math.pi,BLK,.002,1,96))
# the running gear with magnets (seen when the shell turns to glass)
BOG=empty("bog",TR_); BOG.location=(0,1.0,0)
box("fr",(.95,3.3,.12),(0,0,.80),DRK,b=.03,par=BOG); box("fr2",(.30,3.6,.16),(0,0,.95),SIL,b=.03,par=BOG)
for y in(-1.35,-.45,.45,1.35): box("cr",(1.55,.14,.12),(0,y,.72),DRK,b=.03,par=BOG)
for y in(-1.0,1.0): lathe("air",[(0,0),(.17,0),(.21,.05),(.17,.10),(.21,.15),(.17,.20),(.21,.25),(.17,.30),(0,.30)],RUB,BOG,64,.01).location=(0,y,1.05)
SX=Matrix(((0,0,1,0),(1,0,0,0),(0,1,0,0),(0,0,0,1)))    # plate in the (y,z) plane
CRYO=metal("cryo",(.34,.36,.40),.20,scr=.06); COLD=emat("cold",(.10,.46,1),4.); FROST=beamat("frost",(.30,.62,1),1.3); MGS=[]
race=lambda ly,lz,w: sbox(-ly,-lz,ly,lz).buffer(-lz*.98).buffer(lz*.98).difference(sbox(-ly+w,-lz+w,ly-w,lz-w).buffer(-(lz-w)*.96).buffer((lz-w)*.96))
for sx in(1,-1):
    o=flat("cas",sbox(-1.62,-.25,1.62,.25).buffer(-.10).buffer(.10),0,.13,CRYO,BOG,.025); o.matrix_local=Matrix.Translation((sx*.74,0,.62))@SX
    for k in range(4):
        y=-1.215+.81*k; o=flat("mg",race(.37,.185,.085),0,.03,MAG if k%2 else COLD,BOG,.008); o.matrix_local=Matrix.Translation((sx*.818,y,.62))@SX; MGS.append((y,k%2,sx,o))
        lathe("gl",[(0,0)],COLD,BOG,8) if False else None
    for y in(-1.62,-.81,0,.81,1.62): o=lathe("bt",[(0,0),(.028,0),(.028,.02),(0,.02)],SIL,BOG,20,.004); o.matrix_local=Matrix.Translation((sx*.806,y*.985,.62+.0))@Matrix.Rotation(sx*math.pi/2,4,'Y')
FRO=[]
for sx in(1,-1):
    for k in range(4): o=curve("fg",[(sx*.845,-1.215+.81*k+.33*math.cos(q)*1.02,.62+.145*math.sin(q)*1.02) for q in np.linspace(0,2*math.pi,40)],.05,FROST,BOG,4); o.visible_shadow=False; FRO.append(o)
WHL=[]
for y in(-1.75,1.75):
    e=empty("ax",BOG); e.location=(0,y,.30); lathe_=lathe("axl",[(0,-.66),(.05,-.66),(.05,.66),(0,.66)],SIL,e,32,.004); lathe_.matrix_local=Matrix.Rotation(math.pi/2,4,'Y')
    for sx in(1,-1):
        w=empty("wh",e); w.location=(sx*.60,0,0); o=lathe("ty",[(.13,-.10),(.215,-.10),(.24,-.075),(.24,.075),(.215,.10),(.13,.10),(.13,-.10)],RUB,w,96,.01); o.matrix_local=Matrix.Rotation(math.pi/2,4,'Y'); o=lathe("rm",[(0,-.085),(.10,-.085),(.14,-.10),(.14,.10),(.10,.085),(0,.085)],SIL,w,64,.008); o.matrix_local=Matrix.Rotation(math.pi/2,4,'Y'); o=lathe("rr",[(.142,.101),(.150,.106),(.158,.101)],MAG,w,64,0); o.matrix_local=Matrix.Rotation(sx*math.pi/2,4,'Y')
        for q in range(6): a=q*math.pi/3; o=lathe("lb",[(0,0),(.016,0),(.016,.018),(0,.018)],DRK,w,12,.002); o.matrix_local=Matrix.Translation((sx*.088,.07*math.cos(a),.07*math.sin(a)))@Matrix.Rotation(sx*math.pi/2,4,'Y')
        WHL.append(w)
    for sx in(1,-1): box("arm",(.07,.16,.55),(sx*.40,0,.24),DRK,b=.02,par=e)
AXE=[c for c in BOG.children if c.name.startswith("ax")]
# the track, one repeating piece after another
PIT=.9; PER=3.6; GW=empty("gw"); WX=1.10
GWL=empty("gwl",GW)
for sx in(1,):
    box("wall",(.42,61.2,1.24),(sx*(WX+.24),0,.60),CONC,b=.03,par=GW); box("cap",(.50,61.2,.05),(sx*(WX+.24),0,1.245),CONL,b=.015,par=GW); box("pnl",(.03,61.2,.96),(sx*(WX+.018),0,.62),PAN,b=.006,par=GW)
for sx in(1,-1): box("run",(.36,61.2,.06),(sx*.60,0,.03),CONL,b=.01,par=GW)
o=box("glp",(.030,61.2,1.02),(-(WX+.012),0,.61),GL,b=0,par=GWL); o.visible_shadow=False; box("glc",(.05,61.2,.03),(-(WX+.012),0,1.135),SIL,b=.006,par=GWL); box("edge",(.02,61.2,.03),(-1.312,0,-.02),MAG,b=.004,par=GW)
box("flr",(2.6,61.2,.2),(0,0,-.10),CONC,b=.02,par=GW)
for q in range(-8,9):
    for sx in(1,): box("gap",(.52,.03,1.26),(sx*(WX+.24),q*PER,.61),BLK,b=.002,par=GW); box("lmp",(.03,.62,.025),(sx*(WX-.02),q*PER+1.8,1.215),LAMP,b=.004,par=GW)
    box("gp2",(2.0,.03,.004),(0,q*PER,.002),BLK,b=0,par=GW)
CUM=metal("cum",(.80,.36,.16),.20,scr=.04); t=CUM.node_tree; oi=t.nodes.new("ShaderNodeObjectInfo"); t.links.new(oi.outputs["Color"],P(CUM).inputs["Emission Color"]); t.links.new(oi.outputs["Alpha"],P(CUM).inputs["Emission Strength"])
def rrp(w,h,r,n=8): return list(sbox(-w,-h,w,h).buffer(-r).buffer(r,quad_segs=n).exterior.coords)[:-1]
COI=[]; c0=None
for sx in(1,-1):
    for q in range(-34,34):
        e=[]; 
        for zc in(.415,.825):
            for w,h in((.355,.165),(.305,.115),(.255,.065)):
                if c0 is None or (zc,w) not in c0:
                    o=curve("cl",[(0,a_,b_) for a_,b_ in rrp(w,h,min(h*.8,.10))],.0205,CUM,GW,3); o.data.splines[0].use_cyclic_u=True; c0=c0 or {}; c0[(zc,w)]=o.data
                else: o=bpy.data.objects.new("cl",c0[(zc,w)]); sc.collection.objects.link(o)
                o.parent=GW if sx>0 else GWL
                o.location=(sx*(WX-.018),q*PIT+PIT/2,zc); e.append(o)
        COI.append((e,sx,q*PIT+PIT/2))
flat("ground",Point(0,0).buffer(40,64),-.80,.1,plain("flo",(.007,.008,.011),.7,0),None,.01)
for q in range(-8,9): box("pil",(1.5,.7,.62),(0,q*PER,-.50),CONC,b=.04,par=GW)
# lift arrows and field lines
UPM=emat("upm",(1,.05,.03),3.2); ARW=[]
for sx in(1,-1):
    for y in(0.,2.0): e=empty("ar",TR_); e.location=(sx*1.42,y,.85); s_=lathe("s",[(0,0),(.030,0),(.030,1),(0,1)],UPM,e,32,0); h_=lathe("h",[(0,0),(.085,0),(0,.16)],UPM,e,40,0); ARW.append((s_,h_))
BFL=beamat("bfl",(.16,.52,1),1.2); BL=[]
for sx in(1,-1):
    for k in range(4):
        for m_ in range(1): r=.10+.075*m_; o=curve("bl",[(sx*(1.0+r*1.0*math.cos(q)),1.0-1.215+.81*k,.62+.30*(1+m_*.35)*math.sin(q)) for q in np.linspace(0,2*math.pi,36)],.009,BFL,TR_,3); o.visible_shadow=False; BL.append(o)
LG=[area((-6,-9,7),(0,-2,.8),4.0,760,(.84,.92,1),10),area((7,-5,5),(0,0,.8),2.8,420,(.80,.90,1),9),area((3,9,6),(0,1,1),3.6,560,(.62,.80,1),9),area((4.5,-9,1.0),(0,-4,.8),1.6,150,(1,.60,.32),6)]
IL=area((-4.2,-.6,2.6),(-.6,1,.55),1.6,0,(.86,.93,1),4); UG=[area((0,y,.40),(0,y,0),.9,0,(.12,.50,1),2.2) for y in(-3.2,-.6,2.2,5.)]; [setattr(o,'parent',None) for o in UG]
IL2=area((0,1.,2.2),(0,1,.3),1.2,0,(.82,.91,1),2)
def bg_plane():
    m=bpy.data.materials.new("bdm"); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N=t.nodes.new; e=N("ShaderNodeEmission"); o=N("ShaderNodeOutputMaterial"); tc=N("ShaderNodeTexCoord"); g=N("ShaderNodeTexGradient"); g.gradient_type="SPHERICAL"; mp=N("ShaderNodeMapping"); mp.vector_type="TEXTURE"; mp.inputs["Scale"].default_value=(24,34,1); c=N("ShaderNodeValToRGB"); c.color_ramp.interpolation="EASE"; q=c.color_ramp.elements; q[0].color=(.0010,.0011,.0017,1); q[1].color=(.020,.026,.042,1)
    for a,b in ((tc.outputs["Object"],mp.inputs[0]),(mp.outputs[0],g.inputs[0]),(g.outputs[0],c.inputs[0]),(c.outputs[0],e.inputs[0]),(e.outputs[0],o.inputs[0])): t.links.new(a,b)
    camera((0,-5,1),(0,0,1),50,2); q=obj("bdp",[(-90,-110,0),(90,-110,0),(90,110,0),(-90,110,0)],[(0,1,2,3)],m,par=sc.camera); q.location=(0,0,-70); q.visible_glossy=False; q.visible_diffuse=False
bg_plane(); setup(540,960,int(os.environ.get("SMP","8"))); sc.view_settings.exposure=-.30; sc.cycles.adaptive_threshold=.08; sc.cycles.adaptive_min_samples=4; sc.cycles.transparent_max_bounces=28
def kids(o): return [c for k in o.children for c in [k]+kids(k)]
