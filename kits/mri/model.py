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

# ======== scanner: bore axis = local z, front = +z, turned so it looks at the camera (-y) ========
WHT=plain("wht",(.52,.54,.58),.26,.6); WHB=plain("whb",(.30,.32,.36),.30,.4); FLO=plain("flo",(.010,.011,.015),.42,0); PAD=plain("pad",(.016,.018,.026),.55,.0); EPX=plain("epx",(.62,.60,.52),.35,.4); STEEL=metal("steel",(.30,.32,.36),.28,scr=.05); RING=emat("ring",(.16,.50,1),5)
SC=empty("sc"); SC.matrix_world=Matrix.Rotation(math.pi/2,4,'X')
RB=1.02                                                # bore radius
def tube(n,r0,r1,z0,z1,mat,par,e=.02,N=200): return lathe(n,[(r0,z0),(r1,z0),(r1,z1),(r0,z1),(r0,z0)],mat,par,N,e)
COVER=empty("cover",SC); face=sbox(-2.55,-2.45,2.55,2.45).buffer(-.95).buffer(.95)
def fprof(): return [(1.02,.96),(1.04,1.05),(1.10,1.14),(1.22,1.21),(1.40,1.25)]
lathe("lip",[(1.02,.70)]+fprof(),WHT,COVER,220,.0); flat("fc",face.difference(Point(0,0).buffer(1.36,128)),1.17,.16,WHT,COVER,.07); flat("fside",face.difference(face.buffer(-.10)),-.55,3.35,WHT,COVER,.03)
lathe("lr",[(1.425,1.258),(1.44,1.268),(1.475,1.268),(1.49,1.258)],RING,COVER,220,0)
flat("logo",Point(0,0).buffer(.05),0,.01,DRK,COVER,0).location=(0,-9,0)
for x,y in((1.95,1.55),(1.95,1.25)): lathe("btn",[(0,1.27),(.09,1.27),(.10,1.255)],BLK if y<1.4 else MAG,COVER,40,0).location=(x,y,0)
# magnet: outer steel case with the superconducting coils, cut open towards the upper right
A0,A1=72.,378.
def arc(n,pr,mat,par,a0=A0,a1=A1,N=200,e=.02,cap=None):
    pr=fillet(pr,e); K=N+1; vs=[(r*math.cos(math.radians(a0+(a1-a0)*j/N)),r*math.sin(math.radians(a0+(a1-a0)*j/N)),z) for r,z in pr for j in range(K)]; obj(n,vs,[(i*K+j,i*K+j+1,(i+1)*K+j+1,(i+1)*K+j) for i in range(len(pr)-1) for j in range(N)],mat,40,par)
    for a in(a0,a1): c_,s_=math.cos(math.radians(a)),math.sin(math.radians(a)); obj(n+"c",[(r*c_,r*s_,z) for r,z in pr],[tuple(range(len(pr)))],cap or mat,30,par)
MAGN=empty("magn",SC); Z0,Z1=-2.1,.92
arc("case",[(1.62,Z0),(2.22,Z0),(2.22,Z1),(1.62,Z1),(1.62,Z0)],STEEL,MAGN,0,360)
for k in range(24): a=math.radians(15*k); screw(1.92*math.cos(a)*1.10,1.92*math.sin(a)*1.10,Z1+.0,.045,SIL,MAGN,k*31,.05)
for r in(1.70,2.02): lathe("gr",[(r,Z1+.001),(r+.01,Z1+.012),(r+.03,Z1+.012),(r+.04,Z1+.001)],DRK,MAGN,200,0)
for zz in(-1.8,-.9,.0,.6): lathe("rib",[(2.215,zz-.05),(2.26,zz-.04),(2.26,zz+.04),(2.215,zz+.05)],DRK,MAGN,200,.005)
# gradient tube with thick copper coils printed on it (saddle spirals = the real fingerprint shape)
GRAD=empty("grad",SC); tube("gt",1.10,1.44,-2.0,.98,EPX,GRAD,.03); tube("gt2",1.44,1.455,-2.0,.985,BLK,GRAD,.0)
tube("liner",1.02,1.075,-2.1,.70,WHB,COVER,.01)
COILS=[]
def spiral(a0,z0,n=5,ra=.62,rz=.62,R=1.485):
    pts=[]
    for i in range(n*72+1):
        u=i/(n*72); k_=1-.86*u; q=2*math.pi*n*u; c_,s_=math.cos(q),math.sin(q); m=(abs(c_)**3.2+abs(s_)**3.2)**(-1/3.2); a=a0+ra*k_*c_*m; pts.append((R*math.cos(a),R*math.sin(a),z0+rz*k_*s_*m))
    return pts
for z0 in(.20,-1.22):
    for k in range(4): COILS.append((spiral(math.radians(45+90*k),z0),(k+(z0<0))%2))
CO=[]; CGL=beamat("cgl",(1,.10,.04),1.3)
for p,s in COILS: o=curve("coil",p,.032,CUP,GRAD,4); CO.append((o,p,s))
CGO=[]
for p,s in COILS: o=curve("cg",p,.050,CGL,GRAD,3); o.visible_shadow=False; CGO.append(o)
FRZ=[]   # front end rings (z coil), seen from the front
for r in(1.17,1.24,1.31,1.38): FRZ.append(lathe("fz",[(r-.022,.98),(r-.022,1.0),(r,1.022),(r+.022,1.0),(r+.022,.98)],CUP,GRAD,200,0))
FGL=[]
for r in(1.17,1.24,1.31,1.38): o=lathe("fg",[(r+.034*math.cos(a),1.0+.034*math.sin(a)) for a in np.linspace(0,2*math.pi,12)],CGL,GRAD,160,0,80); o.visible_shadow=False; FGL.append(o)
# table
TAB=empty("tab"); flat("tb",sbox(-.62,-3.0,.62,3.4).buffer(-.15).buffer(.15),-.62,.10,WHB,TAB,.04).location=(0,-1.5,-.62); o=flat("pd",sbox(-.52,-2.9,.52,3.3).buffer(-.12).buffer(.12),-.53,.09,PAD,TAB,.04); o.location=(0,-1.5,-.53); o=flat("pil",sbox(-.36,-.30,.36,.30).buffer(-.12).buffer(.12),0,.14,PAD,TAB,.06); o.location=(0,1.0,-.42)
box("ped",(.9,2.1,1.75),(0,-3.0,-1.58),WHT,b=.12,par=TAB); box("ped2",(.92,2.12,.05),(0,-3.0,-1.0),MAG,b=.01,par=TAB)
flat("floor",Point(0,0).buffer(16,64),-2.52,.1,FLO,None,.01)
# sound waves and the pushing force
WAV=beamat("wav",(.95,.12,.06),1.1); WV=[]
for _ in range(6): o=lathe("wv",[(1+.020*math.cos(a),.020*math.sin(a)) for a in np.linspace(0,2*math.pi,12)],WAV,SC,140,0,80); o.visible_shadow=False; WV.append(o)
BFL=beamat("bfl",(.14,.46,1),1.2); BL=[]
for k in range(16):
    a=2*math.pi*k/16; r=1.30 if k%2 else 1.56; o=curve("bl",[(r*math.cos(a),r*math.sin(a),z) for z in np.linspace(-2.4,2.6,30)],.012,BFL,SC,3); o.visible_shadow=False; BL.append(o)
LG=[area((-6.5,-7,5),(0,0,0),3.6,520,(.82,.91,1),8),area((6.5,-4,5),(0,0,0),2.6,360,(.86,.93,1),7.5),area((5,-7,-1.2),(0,0,-.5),1.8,150,(1,.60,.32),5),area((0,5,5),(0,0,1),3.5,380,(.70,.84,1),7)]
# picture on a plate: a simple brain-like slice made of soft lines (drawn, not a real scan)
SCR=empty("scr"); PIC=beamat("pic",(.45,.75,1),.8); PL=[]
Q2=np.linspace(0,2*math.pi,220)
def ov(sx,sy,am=0,n=0,ph=0): r=1+am*np.sin(n*Q2+ph)+am*.5*np.sin((n*2+3)*Q2+1.3*ph); return [(float(sx*a*math.cos(b)),0,float(sy*a*math.sin(b))) for a,b in zip(r,Q2)]
def cres(s): return [(s*(.10+.17*math.sin(u)*(1-.35*abs(math.cos(u)))),0,.42*math.cos(u)) for u in np.linspace(0,math.pi,40)]+[(s*(.09+.06*math.sin(u)),0,.42*math.cos(u)) for u in np.linspace(math.pi,0,40)]
def half(s,a,n,ph): # one folded half of the brain
    p=[]
    for u in np.linspace(-math.pi/2+.10,math.pi/2-.10,150): r=1+a*math.sin(n*u+ph)+a*.6*math.sin(n*2.1*u+ph*2); p.append((s*(.05+.80*r*math.cos(u)),0,1.02*r*math.sin(u)))
    return p+[(s*.045,0,float(z)) for z in np.linspace(.98,-.98,30)]
for q_,w_0 in((ov(1.12,1.36),.026),(ov(1.03,1.26),.010),(half(1,.045,13,.4),.016),(half(-1,.045,13,1.5),.016),(half(1,.07,9,2.2),.0),(cres(1),.013),(cres(-1),.013),([(x*.62,0,z*.66) for x,_,z in half(1,.10,8,.9)[:150]],.011),([(x*.62,0,z*.66) for x,_,z in half(-1,.10,8,2.1)[:150]],.011)):
    if w_0: o=curve("pc",q_,w_0,PIC,SCR,2); o.visible_shadow=False; PL.append(o)
def bg_plane():
    m=bpy.data.materials.new("bdm"); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N=t.nodes.new; e=N("ShaderNodeEmission"); o=N("ShaderNodeOutputMaterial"); tc=N("ShaderNodeTexCoord"); g=N("ShaderNodeTexGradient"); g.gradient_type="SPHERICAL"; mp=N("ShaderNodeMapping"); mp.vector_type="TEXTURE"; mp.inputs["Scale"].default_value=(24,34,1); c=N("ShaderNodeValToRGB"); c.color_ramp.interpolation="EASE"; q=c.color_ramp.elements; q[0].color=(.0010,.0011,.0017,1); q[1].color=(.020,.026,.042,1)
    for a,b in ((tc.outputs["Object"],mp.inputs[0]),(mp.outputs[0],g.inputs[0]),(g.outputs[0],c.inputs[0]),(c.outputs[0],e.inputs[0]),(e.outputs[0],o.inputs[0])): t.links.new(a,b)
    camera((0,-5,1),(0,0,1),50,2); q=obj("bdp",[(-90,-110,0),(90,-110,0),(90,110,0),(-90,110,0)],[(0,1,2,3)],m,par=sc.camera); q.location=(0,0,-70); q.visible_glossy=False; q.visible_diffuse=False
bg_plane(); setup(540,960,int(os.environ.get("SMP","8"))); sc.view_settings.exposure=-.30; sc.cycles.adaptive_threshold=.08; sc.cycles.adaptive_min_samples=4; sc.cycles.transparent_max_bounces=28
def kids(o): return [c for k in o.children for c in [k]+kids(k)]
