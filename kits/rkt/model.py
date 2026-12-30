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

WHT=plain("wht",(.56,.58,.62),.24,.7); SOOT=plain("soot",(.12,.115,.115),.42,.3); CARB=plain("carb",(.014,.015,.018),.28,.7); NOZ=metal("noz",(.34,.30,.27),.26,scr=.05); TIT=metal("tit",(.36,.35,.35),.30,scr=.08); PADM=plain("padm",(.020,.021,.025),.50,0); PADL=plain("padl",(.42,.44,.48),.5,0)
RK=empty("rk"); R=.26; TOP=4.95
lathe("body",[(R-.01,.02),(R,.03),(R,.62)],SOOT,RK,160,0); lathe("body2",[(R,.62),(R,3.95)],WHT,RK,160,0); lathe("inter",[(R+.001,3.95),(R+.001,TOP-.02),(R-.012,TOP),(R-.03,TOP),(R-.03,4.6),(0,4.6)],CARB,RK,160,.004)
for z,m,h in((.62,SIL,.012),(1.55,SIL,.006),(2.35,SIL,.006),(3.15,SIL,.006),(3.95,SIL,.014)): lathe("rg",[(R,z-h),(R+.005,z-h*.6),(R+.005,z+h*.6),(R,z+h)],m,RK,160,0)
lathe("band",[(R,3.55),(R+.003,3.555),(R+.003,3.765),(R,3.77)],MAG,RK,160,0)
for a in(25,205): curve("race",[((R+.012)*math.cos(math.radians(a)),(R+.012)*math.sin(math.radians(a)),z) for z in np.linspace(.66,3.9,12)],.016,WHT,RK,4)
lathe("base",[(0,.02),(R-.012,.02),(R-.012,-.012),(R-.03,-.02),(0,-.02)],CARB,RK,120,.004)
def nozzle(x,y,s): 
    e=empty("nz",RK); e.location=(x,y,0); lathe("n",[(.018*s,-.02),(.030*s,-.05),(.022*s,-.075),(.034*s,-.105),(.050*s,-.150),(.060*s,-.200),(.064*s,-.225),(.060*s,-.225),(.046*s,-.150),(.018*s,-.08)],NOZ,e,72,0)
    for z,r in((-.115,.038),(-.150,.051),(-.185,.058)): lathe("nr",[(r*s,z-.004),(r*s+.004,z),(r*s,z+.004)],CUP,e,64,0)
    return e
nozzle(0,0,1.18)
for k in range(6): a=math.radians(60*k+30); nozzle(.158*math.cos(a),.158*math.sin(a),.92)
# steering fins: open metal grids
FIN=[]; g=sbox(.05,-.19,.47,.19).buffer(-.02).buffer(.02); hol=[]
for i in range(9):
    for j in range(9):
        x,y=.05+.06*i,-.24+.06*j; q=affinity.rotate(sbox(x-.0182,y-.0182,x+.0182,y+.0182),45,origin=(x,y)); hol+= [q]
for i in range(9):
    for j in range(9):
        x,y=.08+.06*i,-.21+.06*j; q=affinity.rotate(sbox(x-.0182,y-.0182,x+.0182,y+.0182),45,origin=(x,y)); hol+=[q]
inner=sbox(.068,-.172,.452,.172); gp=g.difference(unary_union([q.intersection(inner) for q in hol if q.intersects(inner)]).buffer(0))
for k in range(4):
    e=empty("fh",RK); e.location=(0,0,4.42); e.rotation_euler.z=math.radians(90*k+45); f=empty("fin",e); f.location=(R,0,0); flat("gf",gp,0,.075,TIT,f,.0025); o=lathe("hinge",[(0,-.02),(.038,-.02),(.038,.07),(0,.07)],SIL,f,40,.005); o.matrix_local=Matrix.Rotation(math.pi/2,4,'Y'); box("hb",(.05,.16,.16),(.0,0,0),CARB,b=.02,par=f); FIN.append(f)
# legs
LEG=[]; LG_=1.35; lp=Polygon([(-.115,0),(.115,0),(.085,.5),(.030,1.22),(.030,1.32),(-.030,1.32),(-.030,1.22),(-.085,.5)]).buffer(-.012).buffer(.012)
for k in range(4):
    e=empty("lh",RK); e.rotation_euler.z=math.radians(90*k); h=empty("leg",e); h.location=(R+.012,0,.32); o=flat("lgp",lp,0,.030,CARB,h,.008); o.matrix_local=Matrix(((0,0,1,.012),(1,0,0,0),(0,1,0,0),(0,0,0,1))); o=lathe("foot",[(0,-.018),(.085,-.018),(.10,0),(.085,.018),(0,.018)],SIL,h,48,.006); FT=o; o.location=(.02,0,1.35); st=lathe("strut",[(0,0),(.022,0),(.022,.55),(.015,.555),(.015,1),(0,1)],SIL,e,32,0); LEG.append((h,st,FT))
def legs(u):
    th=math.radians(2+123*u)
    for h,st,FT in LEG:
        h.rotation_euler=(0,th,0); FT.rotation_euler=(0,-th,0); a=V((R+.01,0,1.42)); b=V((R+.012,0,.32))+Matrix.Rotation(th,3,'Y')@V((.0,0,.98)); d=b-a; L=max(.05,d.length); st.location=a; st.rotation_euler=d.to_track_quat("Z","Y").to_euler(); st.scale=(1,1,L); st.hide_render=u<.03
FOOTZ=-.454-.02
# flame
FL1=glowmat("fl1",(1,.30,.06),1.3,noise=5.0); FL2=glowmat("fl2",(1,.62,.28),1.6,noise=7.0); FL3=glowmat("fl3",(1,.88,.70),1.2)
FE=empty("fe",RK); FE.location=(0,0,-.225)
def flame(n,r0,r1,L,m): p=[(r0+(r1-r0)*math.sin(min(1,u*2.2)*math.pi/2)*(1-u**2.2)**.8,-L*u) for u in np.linspace(0,1,30)]; o=lathe(n,p,m,FE,64,0,80); o.visible_shadow=False; return o
FLS=[flame("f1",.060,.150,1.9,FL1),flame("f2",.055,.095,1.45,FL2),flame("f3",.045,.050,.95,FL3)]
DM=[]
for k in range(5): o=lathe("dm",[(.036*math.sin(a),.075*-math.cos(a)) for a in np.linspace(0,math.pi,14)],FL3,FE,40,0,80); o.location=(0,0,-.16-.17*k); o.scale=(1-.13*k,)*3; o.visible_shadow=False; DM.append(o)
LP=bpy.data.lights.new("fl","POINT"); LP.color=(1,.48,.18); LP.shadow_soft_size=.12; LPO=bpy.data.objects.new("fl",LP); sc.collection.objects.link(LPO); LPO.parent=RK; LPO.location=(0,0,-.75)
# landing pad (own design)
PADE=empty("pad"); flat("pd",Point(0,0).buffer(4.6,96),-.12,.24,PADM,PADE,.03); 
for r0,r1,m in((1.95,2.05,PADL),(1.10,1.16,MAG),(3.55,3.60,PADL)): flat("pr",Point(0,0).buffer(r1,128).difference(Point(0,0).buffer(r0,128)),.004,.006,m,PADE,0)
for k in range(4): o=flat("pt",sbox(2.2,-.05,3.4,.05),.004,.006,PADL,PADE,0); o.rotation_euler.z=math.radians(90*k+45)
PLM=emat("plm",(1,.72,.40),6)
for k in range(24): a=math.radians(15*k); lathe("pl",[(0,.0),(.05,0),(.05,.05),(.03,.07),(0,.07)],PLM,PADE,24,.005).location=(4.25*math.cos(a),4.25*math.sin(a),0)
flat("gnd",Point(0,0).buffer(40,64),-.32,.1,plain("gnd",(.007,.008,.011),.6,0),PADE,.01)
DUM=glowmat("dum",(1,.62,.36),1.2,noise=1.8); DU=[]
def tor(n,R_,r,m,par,sq=.6): o=lathe(n,[(R_+r*math.cos(a),sq*r*math.sin(a)) for a in np.linspace(0,2*math.pi,20)],m,par,96,0,80); o.visible_shadow=False; return o
for k in range(5): DU.append(tor("du",1.0,.34,DUM,PADE))
# air streaks
AIRM=emat("airm",(.55,.75,1),2.2); STK=[]
for k in range(150):
    a=random.uniform(0,2*math.pi); r=random.uniform(.55,3.6); o=lathe("sk",[(.005*math.sin(q),.5*-math.cos(q)) for q in np.linspace(0,math.pi,8)],AIRM,None,8,0,80); STK.append((o,r*math.cos(a),r*math.sin(a),random.random(),random.uniform(.8,1.3)))
# force arrows
def arrow(n,m,par): 
    e=empty(n,par); s_=lathe(n+"s",[(0,0),(.050,0),(.050,1),(0,1)],m,e,40,0); h_=lathe(n+"h",[(0,0),(.13,0),(.0,.24)],m,e,48,0); return e,s_,h_
UPM=emat("upm",(1,.05,.03),3.2); DNM=emat("dnm",(.10,.42,1),3.2); UP=arrow("up",UPM,RK); DN=arrow("dn",DNM,RK)
def setarrow(A,x,z,L,up): e,s_,h_=A; e.location=(x,0,z); e.rotation_euler=(0 if up else math.pi,0,0); s_.scale=(1,1,max(.01,L)); h_.location=(0,0,L); q=min(1,L*3); h_.scale=(q,q,q); s_.hide_render=h_.hide_render=L<.02
ALT=[area((-6,-6,6),(0,0,2.4),3.4,480,(.82,.91,1),9),area((6,-3,5),(0,0,2.4),2.4,330,(.86,.93,1),8.5),area((4.5,-6,.0),(0,0,1.5),1.8,110,(1,.60,.32),5),area((0,6,4),(0,0,2.5),3.2,380,(.70,.84,1),8)]
def bg_plane():
    m=bpy.data.materials.new("bdm"); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N=t.nodes.new; e=N("ShaderNodeEmission"); o=N("ShaderNodeOutputMaterial"); tc=N("ShaderNodeTexCoord"); g=N("ShaderNodeTexGradient"); g.gradient_type="SPHERICAL"; mp=N("ShaderNodeMapping"); mp.vector_type="TEXTURE"; mp.inputs["Scale"].default_value=(24,34,1); c=N("ShaderNodeValToRGB"); c.color_ramp.interpolation="EASE"; q=c.color_ramp.elements; q[0].color=(.0010,.0011,.0017,1); q[1].color=(.020,.026,.042,1)
    for a,b in ((tc.outputs["Object"],mp.inputs[0]),(mp.outputs[0],g.inputs[0]),(g.outputs[0],c.inputs[0]),(c.outputs[0],e.inputs[0]),(e.outputs[0],o.inputs[0])): t.links.new(a,b)
    camera((0,-5,1),(0,0,1),50,2); q=obj("bdp",[(-90,-110,0),(90,-110,0),(90,110,0),(-90,110,0)],[(0,1,2,3)],m,par=sc.camera); q.location=(0,0,-70); q.visible_glossy=False; q.visible_diffuse=False
bg_plane(); setup(540,960,int(os.environ.get("SMP","8"))); sc.view_settings.exposure=-.30; sc.cycles.adaptive_threshold=.08; sc.cycles.adaptive_min_samples=4; sc.cycles.transparent_max_bounces=28
def kids(o): return [c for k in o.children for c in [k]+kids(k)]
