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
# ======== the camera module, optical axis = z ========
MOD=empty("mod")
FIX=empty("fix",MOD); LENS=empty("lens",MOD); CAN=empty("can",MOD)
# base board with sensor
bx("pcb",4.5,4.5,.12,PCB,FIX,.10).location=(0,0,-1.22); bx("base",4.1,4.1,.16,BLK,FIX,.25).location=(0,0,-1.08)
bx("sfr",1.9,1.6,.06,DRK,FIX,.05).location=(0,0,-.92)
SENS=bpy.data.materials.new("sens"); SENS.use_nodes=True; t=SENS.node_tree; pb=P(SENS); pb.inputs["Metallic"].default_value=1; pb.inputs["Roughness"].default_value=.16; pb.inputs["Base Color"].default_value=(.20,.10,.42,1)
lw=t.nodes.new("ShaderNodeLayerWeight"); cr=t.nodes.new("ShaderNodeValToRGB"); e_=cr.color_ramp.elements; e_[0].color=(.10,.10,.50,1); e_[1].color=(.10,.55,.42,1); q=cr.color_ramp.elements.new(.45); q.color=(.55,.10,.45,1); t.links.new(lw.outputs["Facing"],cr.inputs[0]); t.links.new(cr.outputs[0],pb.inputs["Base Color"])
bx("sen",1.55,1.25,.03,SENS,FIX,.02,.0).location=(0,0,-.86)
for s in(-1,1):
    for k in range(18): bx("pad",.07,.15,.02,GOLD,FIX,.01,0).location=(-1.9+3.8*k/17,s*2.13,-1.10)
for k in range(14):
    x=-1.7+.26*k; bx("cp",.12,.07,.06,CUP if k%3 else SIL,FIX,.01,.005).location=(x,1.98,-.92)
# flex cable to the side with the gyro chip
flat("flex",Polygon([(2.2,-.9),(3.0,-.9),(3.5,-.55),(6.6,-.55),(6.6,.55),(3.5,.55),(3.0,.9),(2.2,.9)]).buffer(-.05).buffer(.05),-1.22,.035,PCB,FIX,.005)
for k in range(7): y=-.42+.14*k; bx("trc",3.6,.030,.006,GOLD,FIX,.003,0).location=(4.4,y,-1.178)
GYR=empty("gyr",FIX); GYR.location=(5.35,0,-1.18); bx("gy",.86,.86,.20,CHIP,GYR,.03,.02); bx("gyl",.86,.86,.012,DRK,GYR,.03,0).location=(0,0,.197)
GLED=emat("gled",(.16,.55,1),0); ring_=Point(0,0).buffer(.24,64).difference(Point(0,0).buffer(.205,64)); flat("gri",ring_,.212,.008,GLED,GYR,0); flat("gdt",Point(0,0).buffer(.05,32),.212,.008,GLED,GYR,0)
for s in(-1,1):
    for k in range(6): bx("gp",.06,.10,.02,GOLD,GYR,.008,0).location=(-.33+.132*k,s*.47,0)
# four magnets with steel backs, on a square yoke
yk=sbox(-2.02,-2.02,2.02,2.02).buffer(-.22).buffer(.22); yo=yk.difference(sbox(-1.90,-1.90,1.90,1.90).buffer(-.16).buffer(.16)); 
CANM=metal("canm",(.17,.18,.20),.24,scr=.06)
YOK=flat("yoke",yo,-.92,1.02,DRK,FIX,.012)
MGS=[]
for k in range(4):
    g=empty("mg",FIX); g.rotation_euler.z=k*math.pi/2; p=Polygon([(-1.0,1.86),(1.0,1.86),(.78,1.56),(-.78,1.56)]).buffer(-.03).buffer(.03); flat("m",p,-.52,.54,MAG,g,.015); flat("m2",p,-.70,.18,MAG2,g,.015); MGS.append(g)
for a in(45,135,225,315): c=1.72*1.414*.985*.86; bx("post",.26,.26,1.12,BLK,FIX,.04,.02).location=(c*math.cos(math.radians(a)),c*math.sin(math.radians(a)),-.92)
# the moving part: holder, coil, barrel, glass
lathe("hold",[(.98,-.62),(1.16,-.62),(1.18,-.58),(1.18,.16),(1.14,.20),(.98,.20),(.98,-.62)],BLK,LENS,160,.012)
CUR=emat("cur",(.80,.36,.16),0); 
def coilp(n,off,z): # octagon-ish loops
    return [(q[0],q[1],z) for q in list(sbox(-1.44,-1.44,1.44,1.44).buffer(-.62).buffer(.62+off,quad_segs=10).exterior.coords)[:-1]]
for k in range(9):
    for j in range(3): o=curve("co",coilp("c",-.09+.05*j,-.50+.056*k),.0245,CUP,LENS,3); o.data.splines[0].use_cyclic_u=True
CG=[]; CGM=beamat("cgm",(.12,.5,1),1.4)
for z in(-.50,-.38,-.26,-.14,-.05): o=curve("cg",coilp("c",.045,z),.036,CGM,LENS,4); o.data.splines[0].use_cyclic_u=True; o.visible_shadow=False; CG.append(o)
for a in range(0,360,45): o=bx("arm",.30,.16,.10,BLK,LENS,.02,.01); o.matrix_local=Matrix.Rotation(math.radians(a),4,'Z')@Matrix.Translation((1.21,0,-.60))
lathe("bar",[(.86,-.70),(.95,-.70),(.95,.50),(.93,.54),(.93,.86),(.90,.90),(.62,.90),(.52,.80),(.50,.78),(.50,.74),(.84,.70),(.84,-.62),(.86,-.70)],GLO,LENS,180,.012)
lathe("rg1",[(.70,.902),(.72,.908),(.735,.902)],SIL,LENS,160,0); lathe("rg2",[(.952,.30),(.962,.30),(.962,.36),(.952,.36)],SIL,LENS,160,0)
for k in range(60): a=2*math.pi*k/60; o=bx("kn",.03,.02,.16,GLO,LENS,.004,.0); o.matrix_local=Matrix.Rotation(a,4,'Z')@Matrix.Translation((.945,0,.62))
def lens(n,z,r,h1,h2,th,mat):
    p=[(0,h1+th/2)]+[(r*i/14,th/2+h1*(1-(i/14)**2)) for i in range(1,15)]+[(r,-th/2)]+[(r*i/14,-th/2-h2*(1-(i/14)**2)) for i in range(13,0,-1)]+[(0,-th/2-h2)]; o=lathe(n,[(max(a,0),b+z) for a,b in p],mat,LENS,96,0); o.visible_shadow=False; return o
LN=[lens("l1",.62,.80,.13,.02,.05,GLP),lens("l2",.34,.80,-.05,.09,.13,GL),lens("l3",.05,.80,.08,.06,.05,GL),lens("l4",-.22,.80,-.06,-.08,.20,GLP),lens("l5",-.50,.80,.05,-.05,.10,GL)]
lathe("iris",[(.40,.46),(.80,.46),(.80,.48),(.40,.48),(.40,.46)],BLK,LENS,120,0)
# springs: four thin zig-zag arms from the posts to the holder (rebuilt each frame so they stay joined)
SPM=[]
def spring_pts(k,zf,zl,dx,dy,dz):
    a0=math.radians(45+90*k); R=lambda x,y:(x*math.cos(a0)-y*math.sin(a0),x*math.sin(a0)+y*math.cos(a0)); pts=[]; n=5; x0,x1=2.02,1.30
    zz=[(x0,0)]+[(x0-(x0-x1)*(j+.5)/n+(.0),(.36 if j%2 else -.36)*(1-.18*j/n)) for j in range(n)]+[(x1-.10,0)]
    # round the corners by dense resampling
    p=np.array(zz); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; s=np.linspace(0,d[-1],70); q=np.c_[np.interp(s,d,p[:,0]),np.interp(s,d,p[:,1])]
    for _ in range(3): q[1:-1]=.5*q[1:-1]+.25*(q[:-2]+q[2:])
    for i,(x,y) in enumerate(q): u=i/69; u=u*u*(3-2*u); X,Y=R(x,y); pts.append((X+dx*u,Y+dy*u,zf+(zl-zf+dz)*u))
    return pts
for zf,zl in((.215,.215),(-.66,-.66)):
    for k in range(4): SPM.append((curve("sp",spring_pts(k,zf,zl,0,0,0),.017,SPR,MOD,3),k,zf,zl))
lathe("spr",[(1.0,.205),(1.19,.205),(1.19,.225),(1.0,.225),(1.0,.205)],SPR,LENS,120,0)
def set_springs(dx,dy,dz):
    for o,k,zf,zl in SPM:
        p=spring_pts(k,zf,zl,dx,dy,dz)
        for sp in o.data.splines:
            if sp.type=="POLY" or len(sp.points): 
                for i,q in enumerate(p): sp.points[i].co=(*q,1)
            else:
                for i,q in enumerate(p): b=sp.bezier_points[i]; b.co=q
# metal can with a round window
cs=sbox(-2.12,-2.12,2.12,2.12).buffer(-.28).buffer(.28); flat("canw",cs.difference(cs.buffer(-.06)),-.90,1.42,CANM,CAN,.02); flat("cant",cs.difference(Point(0,0).buffer(1.10,64)),.48,.06,CANM,CAN,.02)
# ======== phone back with the camera bump ========
PHO=empty("pho"); pb_=sbox(-5.2,-14.5,5.2,6.2).buffer(-1.5).buffer(1.5); hs=[(-2.4,3.2),(-2.4,-.75)]
bump=sbox(-4.35,-4.4,-.45,5.15).buffer(-1.94).buffer(1.94); hol=[Point(x,y).buffer(1.55,64) for x,y in hs]; f=bump
for h in hol: f=f.difference(h)
flat("bk",pb_.difference(bump.buffer(-.2)),-.9,.5,PHB,PHO,.12); flat("bmp",f,-.6,.55,GLO,PHO,.10)
rim=pb_.buffer(.10).difference(pb_.buffer(-.02)); flat("rim",rim,-2.0,1.45,SIL,PHO,.05)
for x,y in hs: lathe("rn",[(1.42,-.8),(1.42,.16),(1.46,.20),(1.62,.20),(1.70,.12),(1.70,-.10)],SIL,PHO,160,.03).location=(x,y,0)
COV=[lathe("cov",[(0,.10),(1.42,.10),(1.42,.05),(0,.05)],glass("cg_",(.90,.92,.98),(.6,.75,1)),PHO,120,0) for _ in hs]
for o,(x,y) in zip(COV,hs): o.location=(x,y,0); o.visible_shadow=False
for x,y in hs[1:]:
    lathe("ob",[(1.42,-.7),(1.0,-.62),(.86,-.40),(.80,-.34),(.55,-.36),(.50,-.46)],BLK,PHO,140,.02).location=(x,y,0); lathe("og",[(.55*i/10,-.42+.10*(1-(i/10)**2)) for i in range(11)],GLO,PHO,100,0).location=(x,y,0)
FLM=emat("flm",(1,.86,.62),.4); lathe("fl",[(0,.0),(.42,.0),(.46,-.04)],FLM,PHO,80,0).location=(-2.4,-3.35,.0)
PHO.location=(-hs[0][0],-hs[0][1],1.2)    # our module sits exactly under the first window
# picture card: a small photo that is sharp or blurred (drawn later by comp), here only a frame
LG=[area((-6,-5,7),(0,0,0),3.4,360,(.82,.91,1),7.5),area((6,3,5),(0,0,0),2.4,230,(.86,.93,1),6.5),area((4.5,-6,1.0),(0,0,-.2),1.6,120,(1,.62,.34),5),area((7.5,-3,3.5),(5.3,0,-1),1.4,90,(.85,.92,1),3)]
WAV=beamat("wav",(.16,.55,1),1.2); WV=[lathe("wv",[(1+.035*math.cos(a),.035*math.sin(a)) for a in np.linspace(0,2*math.pi,14)],WAV,FIX,100,0,80) for _ in range(3)]
for o in WV: o.visible_shadow=False; o.location=(5.35,0,-.92)
ARR=beamat("arr",(.20,.58,1),1.); FL=[]
for k in range(4):
    for j in range(3):   # magnetic field loops from the magnets to the coil
        a=math.radians(90*k+90); w=.16+.13*j; pts=[(1.50+w*math.cos(q)*1.0,.0,-.34+w*1.5*math.sin(q)) for q in np.linspace(0,2*math.pi,40)]; o=curve("fl",[(x*math.cos(a),x*math.sin(a),z) for x,y,z in pts],.020,ARR,FIX,3); o.visible_shadow=False; FL.append(o)
def bg_plane():
    m=bpy.data.materials.new("bdm"); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N=t.nodes.new; e=N("ShaderNodeEmission"); o=N("ShaderNodeOutputMaterial"); tc=N("ShaderNodeTexCoord"); g=N("ShaderNodeTexGradient"); g.gradient_type="SPHERICAL"; mp=N("ShaderNodeMapping"); mp.vector_type="TEXTURE"; mp.inputs["Scale"].default_value=(24,34,1); c=N("ShaderNodeValToRGB"); c.color_ramp.interpolation="EASE"; q=c.color_ramp.elements; q[0].color=(.0010,.0011,.0017,1); q[1].color=(.020,.026,.042,1)
    for a,b in ((tc.outputs["Object"],mp.inputs[0]),(mp.outputs[0],g.inputs[0]),(g.outputs[0],c.inputs[0]),(c.outputs[0],e.inputs[0]),(e.outputs[0],o.inputs[0])): t.links.new(a,b)
    camera((0,-5,1),(0,0,1),50,2); q=obj("bdp",[(-90,-110,0),(90,-110,0),(90,110,0),(-90,110,0)],[(0,1,2,3)],m,par=sc.camera); q.location=(0,0,-70); q.visible_glossy=False; q.visible_diffuse=False
bg_plane(); setup(540,960,int(os.environ.get("SMP","8"))); sc.view_settings.exposure=-.30; sc.cycles.adaptive_threshold=.08; sc.cycles.adaptive_min_samples=4; sc.cycles.transparent_max_bounces=28
def kids(o): return [c for k in o.children for c in [k]+kids(k)]
