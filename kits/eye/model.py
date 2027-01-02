import sys; sys.path.insert(0,"/home/claude/real")
from wkit import *
import time
random.seed(9); V=Vector
bg=studio_env(base=(.006,.007,.011),boxes=[(-158,16,7,40,6,(.80,.90,1),5),(8,14,5,30,3,(.72,.85,1),5),(64,10,8,40,5,(.78,.88,1),8),(175,55,34,7,2.6,(1,.97,.93),10),(140,0,10,30,4.0,(1,.58,.30),8),(-122,10,8,40,1.9,(.75,.86,1),12),(-60,38,20,16,.85,(.62,.78,1),20),(30,62,16,8,.5,(.7,.82,1),12)])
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
def image(n,A,cs="Non-Color"):
    H,W=A.shape[:2]; im=bpy.data.images.new(n,W,H,float_buffer=True); im.colorspace_settings.name=cs; im.pixels.foreach_set(A.astype(np.float32).ravel()); im.pack(); return im

def iris_pic(S=1400):
    yy,xx=np.mgrid[0:S,0:S]; x=(xx+.5)/S*2-1; y=(yy+.5)/S*2-1; r=np.hypot(x,y); a=np.arctan2(y,x); R=np.random.RandomState(4); rp=.36; u=np.clip((r-rp)/(1-rp),0,1); f=np.zeros_like(r); 
    for k in range(7): # fibres: many soft spokes that wander
        n=[46,70,104,150,210,300,420][k]; p=R.rand(n); w=np.interp((a+math.pi)/(2*math.pi)*n+ .9*np.sin(u*(3+k)+R.rand()*6)*(.6+.3*k),np.arange(-4,n+5),np.r_[p[-4:],p,p[:5]]); f+=w*[.22,.20,.18,.14,.12,.08,.06][k]
    f=np.clip((f-.30)/.42,0,1)**1.25; ring=np.exp(-((u-.26-.035*np.sin(a*9+1)-.02*np.sin(a*23))/.07)**2); c1=np.array((.030,.085,.13)); c2=np.array((.22,.44,.55)); cA=np.array((.46,.27,.10))
    c=c1+(c2-c1)*f[...,None]; am=np.clip(1-(u/.34),0,1)**.8; c=c*(1-.75*am[...,None])+cA*(.35+.8*f[...,None])*(.75*am[...,None]); c=c*(1+.45*ring[...,None]); c*=(1-.86*np.clip((u-.80)/.2,0,1)**1.4)[...,None]; c*=np.clip((r-rp+.015)/.05,0,1)[...,None]
    for k in range(26): # small open places in the fibres
        q=R.rand()*6.283; rr=rp+(1-rp)*(.36+.36*R.rand()); d=((x*math.cos(q)+y*math.sin(q)-rr)/.055)**2+((-x*math.sin(q)+y*math.cos(q))/.022)**2; c*=(1-.55*np.exp(-d**1.5))[...,None]
    o=np.ones((S,S,4)); o[...,:3]=np.clip(c,0,1); h=np.ones((S,S,4)); h[...,:3]=(f*.8+ring*.5-am*.3)[...,None]; return o,h
ROOT=empty("root"); EYE=empty("eye",ROOT); EYE.rotation_mode="XYZ"
SCL=plain("scl",(.66,.60,.57),.16,1.); I=P(SCL).inputs; I["Subsurface Weight"].default_value=.35; I["Subsurface Radius"].default_value=(.5,.18,.12); I["Subsurface Scale"].default_value=.12
t=SCL.node_tree; tc=t.nodes.new("ShaderNodeTexCoord"); sx=t.nodes.new("ShaderNodeSeparateXYZ"); t.links.new(tc.outputs["Object"],sx.inputs[0]); cr=t.nodes.new("ShaderNodeValToRGB"); t.links.new(sx.outputs[2],cr.inputs[0]); e=cr.color_ramp.elements; e[0].position=.0; e[0].color=(.52,.30,.26,1); e[1].position=.55; e[1].color=(.68,.63,.60,1); q=e.new(.80); q.color=(.66,.62,.60,1); q=e.new(.868); q.color=(.20,.22,.24,1); t.links.new(cr.outputs[0],P(SCL).inputs["Base Color"])
ZL=math.sqrt(1-.25); a1=math.asin(.5)
lathe("scl",[(math.sin(a),math.cos(a)) for a in np.linspace(math.pi-.02,a1,90)]+[(.485,ZL-.012),(.47,ZL-.06)],SCL,EYE,180,.004)
ip,ih=iris_pic(); IRM=bpy.data.materials.new("iris"); IRM.use_nodes=True; t=IRM.node_tree; b=P(IRM); tc=t.nodes.new("ShaderNodeTexCoord"); mp=t.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(1/1.0,1/1.0,1); mp.inputs["Location"].default_value=(.5,.5,0)
t1=t.nodes.new("ShaderNodeTexImage"); t1.image=image("iris",ip,"Linear Rec.709"); t2=t.nodes.new("ShaderNodeTexImage"); t2.image=image("irish",ih); bp=t.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=.9; bp.inputs["Distance"].default_value=.02
for a,b_ in((tc.outputs["Object"],mp.inputs[0]),(mp.outputs[0],t1.inputs[0]),(mp.outputs[0],t2.inputs[0]),(t1.outputs[0],b.inputs["Base Color"]),(t2.outputs[0],bp.inputs["Height"]),(bp.outputs[0],b.inputs["Normal"]),(t1.outputs[0],b.inputs["Emission Color"])): t.links.new(a,b_)
b.inputs["Roughness"].default_value=.38; b.inputs["Emission Strength"].default_value=.10
ir=lathe("iris",[(.172,-.045),(.20,-.030),(.30,-.008),(.42,-.022),(.495,-.05)],IRM,EYE,180,.004); ir.location=(0,0,ZL-.02)
PUP=plain("pup",(.0015,.0015,.002),.3); lathe("pup",[(0,-.10),(.30,-.10)],PUP,EYE,64,0).location=(0,0,ZL-.02)
COR=glass("cor",(.985,.99,1),(.75,.85,1)); COR.node_tree.nodes["Layer Weight"].inputs[0].default_value=.07; RC=.65; ZC=ZL-math.sqrt(RC*RC-.25); AP=ZC+RC
co=lathe("cor",[(RC*math.sin(a),ZC+RC*math.cos(a)) for a in np.linspace(.0001,math.asin(.505/RC),48)],COR,EYE,160,0); co.visible_shadow=False
def onc(x,y,lift=.0): return V((x,y,ZC+math.sqrt(max(.01,RC*RC-x*x-y*y))+lift))
VEI=plain("vei",(.56,.24,.20),.35,.4); R=np.random.RandomState(12)
for i in range(19): # fine vessels, fading before the iris
    az=i/19*6.283+R.rand()*.2; th=1.75; pts=[]; d=(R.rand()-.5)*.3; end=.72+.32*R.rand(); n=46
    for k in range(n): u=k/(n-1); d+=(R.rand()-.5)*.16; d*=.95; az+=d*.055; a=th+(end-th)*u; pts.append((1.001*math.sin(a)*math.cos(az),1.001*math.sin(a)*math.sin(az),1.001*math.cos(a)))
    cu=curve("v",pts,.0034,VEI,EYE,2); [setattr(s_,"radius",1-.82*(k/(n-1))) for k,s_ in enumerate(cu.data.splines[0].points)]
    if i%2: # a side branch
        k0=14+R.randint(12); p=V(pts[k0]); b2=[]; az2=math.atan2(p.y,p.x); a=math.acos(min(1,p.z)); s2=1 if R.rand()>.5 else -1
        for k in range(18): b2.append((1.001*math.sin(a)*math.cos(az2),1.001*math.sin(a)*math.sin(az2),1.001*math.cos(a))); a-=.014; az2+=s2*(.016+.01*R.rand())
        cu=curve("v",b2,.0022,VEI,EYE,2); [setattr(s_,"radius",1-.8*k/17) for k,s_ in enumerate(cu.data.splines[0].points)]
# ---------- holder ----------
HM=metal("hm",(.14,.145,.165),.22,scr=.05); HM2=metal("hm2",(.40,.42,.46),.18,scr=.05)
lathe("cup",[(1.03,-.10),(1.03,.10),(1.10,.16),(1.22,.16),(1.30,.08),(1.30,-.30),(1.12,-.75),(.75,-1.05),(.60,-1.12)],HM,ROOT,180,.03); lathe("crg",[(1.305,-.02),(1.33,-.02),(1.33,.03),(1.305,.03)],MAG,ROOT,180,.004)
lathe("stm",[(0,-1.10),(.62,-1.10),(.62,-1.25),(.42,-1.32),(.42,-1.55),(1.5,-1.62),(1.62,-1.70),(1.62,-1.84),(0,-1.84)],HM,ROOT,160,.03)
for i in range(12): a=i*math.pi/6+.13; screw(1.19*math.cos(a),1.19*math.sin(a),.155,.035,HM2,ROOT,20*i,.015)
flat("flr",Point(0,0).buffer(60,96),-1.90,.1,plain("flo",(.009,.011,.015),.24,.5),None,.01)
# ---------- optics head: two moving mirrors ----------
HD=empty("head",ROOT); ZM=4.05; XM=-1.25; M1=V((XM,0,ZM)); M2=V((0,0,ZM)); SRC=V((XM,0,6.3))
PY=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
pl_=flat("plate",sbox(-2.45,2.55,1.15,6.6).buffer(-.3).buffer(.3).difference(sbox(-1.0,4.75,.75,6.2).buffer(-.15).buffer(.15)),0,.16,HM,HD,.03); pl_.matrix_local=Matrix.Translation((0,.95,0))@PY
col=flat("col",sbox(-1.55,-1.9,.25,3.2).buffer(-.12).buffer(.12),0,.34,HM,HD,.04); col.matrix_local=Matrix.Translation((0,1.9,0))@PY; box("brg",(1.2,.9,.3),(-.65,1.45,3.0),HM,b=.03,par=HD)
for x,z in((-2.2,2.85),(.9,2.85),(-2.2,6.3),(.9,6.3)): s_=lathe("ps",[(0,0),(.07,0),(.07,.04),(0,.04)],HM2,HD,32,.008); s_.matrix_local=Matrix.Translation((x,.87,z))@Matrix.Rotation(math.pi/2,4,'X')
MIR=metal("mir",(.86,.88,.92),.035,scr=.01); MOT=metal("mot",(.20,.21,.235),.22,scr=.05)
def galvo(n,c,nor,ax,side): # mirror blade with its motor; local z = turning axis, local y = mirror face
    e=empty(n,HD); ax=V(ax).normalized(); nor=V(nor).normalized(); x=nor.cross(ax); M_=Matrix((x,nor,ax)).transposed().to_4x4(); e.matrix_local=Matrix.Translation(c)@M_; m=empty(n+"r",e)
    o=flat("bl",sbox(-.30,-.40,.30,.36).buffer(-.10).buffer(.10),0,.045,MIR,m,.008); o.matrix_local=Matrix.Translation((0,-.024,0))@Matrix.Rotation(-math.pi/2,4,'X'); o=flat("bb",sbox(-.31,-.41,.31,.37).buffer(-.10).buffer(.10),0,.03,HM,m,.006); o.matrix_local=Matrix.Translation((0,-.064,0))@Matrix.Rotation(-math.pi/2,4,'X')
    s=side; zz=lambda a,b: (min(s*a,s*b),max(s*a,s*b)); lathe("clm",[(0,zz(.34,.52)[0]),(.13,zz(.34,.52)[0]),(.13,zz(.34,.52)[1]),(0,zz(.34,.52)[1])],HM2,m,48,.02).location=(0,-.05,0); z0,z1=zz(.54,1.30); lathe("mt",[(0,z0),(.25,z0),(.25,z1),(0,z1)],MOT,e,96,.03).location=(0,-.05,0); z0,z1=zz(.66,.72); lathe("mr",[(.252,z0),(.262,z0),(.262,z1),(.252,z1)],MAG,e,96,.003).location=(0,-.05,0); return m
G1=galvo("g1",M1,(1,0,1),(1,0,-1),-1); G2=galvo("g2",M2,(-1,0,-1),(0,1,0),1)
# laser source tube
lathe("src",[(.07,6.05),(.20,6.05),(.26,6.15),(.26,7.4),(0,7.4)],MOT,HD,96,.02).location=(XM,0,0); box("sb",(.3,.8,.5),(XM,.5,6.45),HM,b=.03,par=HD); lathe("srr",[(.262,6.3),(.272,6.3),(.272,6.36),(.262,6.36)],MAG,HD,96,.003).location=(XM,0,0)
# light ring that watches the pupil
ZR=2.95; RR_=.72; lathe("rng",[(RR_-.11,ZR-.05),(RR_+.11,ZR-.05),(RR_+.15,ZR+.0),(RR_+.15,ZR+.12),(RR_-.15,ZR+.12),(RR_-.15,ZR+.0),(RR_-.11,ZR-.05)],HM,HD,160,.02)
IRL=emat("irl",(.14,.50,1),0); 
for i in range(16): a=i/16*6.283; lathe("led",[(0,-.012),(.036,-.012),(.040,0),(0,0)],IRL,HD,24,.004).location=(RR_*math.cos(a),RR_*math.sin(a),ZR-.048)
box("arm",(.22,.75,.10),(0,1.05-.05,ZR+.04),HM,b=.02,par=HD); box("arm2",(.22,.12,.6),(0,1.0,ZR-.1+.2),HM,b=.02,par=HD) if False else None
cm=lathe("cam",[(0,-.16),(.085,-.16),(.10,-.13),(.10,.12),(0,.12)],MOT,HD,64,.01); cm.location=(-.60,-.60,ZR+.02); lathe("cl",[(0,-.005),(.06,-.0),(.072,.01)],plain("lens",(.004,.006,.012),.03,1.),HD,48,0).location=(-.60,-.60,ZR-.15)
# ---------- light ----------
LAS=beamat("las",(1,.05,.02),1.5); LSC=beamat("lsc",(1,.55,.42),1.2); IRB=beamat("irb",(.12,.45,1),1.1)
def rod(n,mat,r): o=lathe(n,[(r,0),(r,1)],mat,ROOT,20,0); o.visible_shadow=False; return o
BE=[(rod("b",LAS,.026),rod("bc",LSC,.008)) for _ in range(3)]; CONES=[]
for i in range(4): CONES.append((rod("ir",IRB,.03),i*math.pi/2+math.pi/4))
def place(o,a,b,tap=1.): d=b-a; o.location=a; o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); o.scale=(1,1,d.length)
HUD=emat("hud",(.20,.62,1),3.); HR=empty("hr",EYE); _zh=onc(.235,0,.012).z; hr_=curve("h",[(.235*math.cos(a),.235*math.sin(a),_zh) for a in np.linspace(0,6.2832,97)],.0042,HUD,HR,3); hr_.visible_shadow=False; HKS=[hr_]
for i in range(4):
    a=i*math.pi/2; o=curve("k",[tuple(onc(r_*math.cos(a),r_*math.sin(a),.012)) for r_ in(.255,.28,.31,.335)],.0042,HUD,HR,3); o.visible_shadow=False; HKS.append(o)
# places where the laser worked
SPM=bpy.data.materials.new("spm"); SPM.use_nodes=True; t=SPM.node_tree; t.nodes.clear(); N=t.nodes.new; oi=N("ShaderNodeObjectInfo"); em=N("ShaderNodeEmission"); tr=N("ShaderNodeBsdfTransparent"); ad=N("ShaderNodeAddShader"); ou=N("ShaderNodeOutputMaterial"); t.links.new(oi.outputs["Color"],em.inputs[0]); t.links.new(oi.outputs["Alpha"],em.inputs[1]); t.links.new(em.outputs[0],ad.inputs[0]); t.links.new(tr.outputs[0],ad.inputs[1]); t.links.new(ad.outputs[0],ou.inputs[0])
PTS=[]; n=61
for i in range(n): r_=.215*math.sqrt((i+.5)/n); a=i*2.39996; PTS.append((r_*math.cos(a),r_*math.sin(a)))
R=np.random.RandomState(6); ORD=list(R.permutation(n)); SPO=[]; s0=None
for i in range(n):
    x,y=PTS[i]; c=onc(x,y,.0035); nn=(c-V((0,0,ZC))).normalized()
    if s0 is None: o=lathe("sp",[(0,0),(.0155,0)],SPM,EYE,20,0); s0=o.data
    else: o=bpy.data.objects.new("sp",s0); sc.collection.objects.link(o); o.parent=EYE
    o.location=c; o.rotation_euler=nn.to_track_quat('Z','Y').to_euler(); o.visible_shadow=False; SPO.append(o)
HIT=bpy.data.lights.new("hit","POINT"); HIT.color=(1,.16,.06); HIT.shadow_soft_size=.04; HIO=bpy.data.objects.new("hit",HIT); sc.collection.objects.link(HIO); HIO.visible_glossy=False
LG=[area((-5,-6,7),(0,0,1),3.0,430,(.84,.92,1),7),area((6,-4,4),(0,0,1.5),2.6,260,(.80,.90,1),9),area((2,7,6),(0,0,2),4.,330,(.62,.80,1),8),area((4.5,-5,.2),(0,0,.4),1.3,120,(1,.60,.32),4)]; LG[2].visible_glossy=False
def bg_plane():
    m=bpy.data.materials.new("bdm"); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N=t.nodes.new; e=N("ShaderNodeEmission"); o=N("ShaderNodeOutputMaterial"); tc=N("ShaderNodeTexCoord"); g=N("ShaderNodeTexGradient"); g.gradient_type="SPHERICAL"; mp=N("ShaderNodeMapping"); mp.vector_type="TEXTURE"; mp.inputs["Scale"].default_value=(24,34,1); c=N("ShaderNodeValToRGB"); c.color_ramp.interpolation="EASE"; q=c.color_ramp.elements; q[0].color=(.0010,.0011,.0017,1); q[1].color=(.020,.026,.042,1)
    for a,b in ((tc.outputs["Object"],mp.inputs[0]),(mp.outputs[0],g.inputs[0]),(g.outputs[0],c.inputs[0]),(c.outputs[0],e.inputs[0]),(e.outputs[0],o.inputs[0])): t.links.new(a,b)
    camera((0,-5,1),(0,0,1),50,2); q=obj("bdp",[(-90,-110,0),(90,-110,0),(90,110,0),(-90,110,0)],[(0,1,2,3)],m,par=sc.camera); q.location=(0,0,-60); q.visible_glossy=False; q.visible_diffuse=False
bg_plane(); setup(540,960,int(os.environ.get("SMP","8"))); sc.view_settings.exposure=-.30; sc.cycles.adaptive_threshold=.08; sc.cycles.adaptive_min_samples=4; sc.cycles.transparent_max_bounces=28
def kids(o): return [c for k in o.children for c in [k]+kids(k)]
