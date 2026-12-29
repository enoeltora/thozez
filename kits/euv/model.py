import sys; sys.path.insert(0,"/home/claude/real")
from wkit import *
import time
random.seed(7); V=Vector
bg=studio_env(base=(.006,.007,.011),boxes=[(-62,10,7,60,6,(.80,.90,1),5),(66,5,5,62,9,(.78,.88,1),4),(175,55,34,7,3.2,(1,.97,.93),10),(140,0,10,30,4,(1,.42,.14),8),(-140,10,12,40,2.2,(1,.62,.34),12),(0,82,40,5,2.2,(.85,.92,1),8),(20,-60,50,12,.7,(.7,.8,1),18)])
STL=metal("stl",(.50,.52,.56),.22,scr=.07); ALU=metal("alu",(.62,.64,.68),.28,.5,"lathe",scr=.06); DRK=metal("drk",(.085,.09,.105),.30,scr=.08); BLK=plain("blk",(.012,.012,.014),.38,.2); GP=metal("gp",(.88,.56,.26),.14,scr=.05); TIN=metal("tin",(.86,.87,.90),.05,scr=.02); COPP=metal("copp",(.78,.36,.20),.22,scr=.06)
MIR=metal("mir",(.42,.42,.66),.05,.0,None,scr=.01); COAT=metal("coat",(.42,.40,.56),.10,.45,None,scr=.03)
def beamat(n,col,pw=2.2): # soft light body: bright where you look through the middle, clear at the edge
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N=t.nodes.new; L_=t.links.new; e=N("ShaderNodeEmission"); e.inputs[0].default_value=(*col,1); tr=N("ShaderNodeBsdfTransparent"); ad=N("ShaderNodeAddShader"); lw=N("ShaderNodeLayerWeight"); lw.inputs[0].default_value=.5; inv=N("ShaderNodeMath"); inv.operation="SUBTRACT"; inv.inputs[0].default_value=1; pwn=N("ShaderNodeMath"); pwn.operation="POWER"; pwn.inputs[1].default_value=pw; mu=N("ShaderNodeMath"); mu.operation="MULTIPLY"; mu.name="S"; o=N("ShaderNodeOutputMaterial"); L_(lw.outputs["Facing"],inv.inputs[1]); L_(inv.outputs[0],pwn.inputs[0]); L_(pwn.outputs[0],mu.inputs[0]); mu.inputs[1].default_value=1; L_(mu.outputs[0],e.inputs[1]); L_(e.outputs[0],ad.inputs[0]); L_(tr.outputs[0],ad.inputs[1]); L_(ad.outputs[0],o.inputs[0]); return m
def bset(m,v): m.node_tree.nodes["S"].inputs[1].default_value=v
def cone(n,p0,p1,r0,r1,mat,par=None): p0,p1=V(p0),V(p1); d=p1-p0; o=lathe(n,[(r0,0),(r1,d.length)],mat,par,64,0,80); o.matrix_world=Matrix.Translation(p0)@d.to_track_quat("Z","Y").to_matrix().to_4x4(); o.visible_shadow=False; o.visible_diffuse=False; return o
def tube(p0,p1,r,mat,N=32,par=None): p0,p1=V(p0),V(p1); d=p1-p0; o=lathe("tb",[(0,0),(r,0),(r,d.length),(0,d.length)],mat,par,N,r*.12); o.matrix_world=Matrix.Translation(p0)@d.to_track_quat("Z","Y").to_matrix().to_4x4(); return o
S_=V((0,0,11.4)); AP=V((0,0,7.9)); M1=V((0,0,4.6)); MK=V((2.25,0,6.0)); M3=V((-1.95,0,.9)); M4=V((1.75,0,-.7)); WF=V((.0,0,-4.55))
# ---- collector: big bowl looking down, hole for the laser in the middle
prof=[(r,14.15-r*r*.115) for r in np.linspace(.42,3.15,40)]; lathe("coll",prof+[(3.15,13.12),(3.15,13.45)]+[(r,14.62-r*r*.115) for r in np.linspace(3.05,.42,24)]+[prof[0]],COAT,None,256,.01,30)
lathe("crim",[(3.13,12.92),(3.50,12.92),(3.50,13.42),(3.13,13.50)],ALU,None,256,.03); lathe("ctop",[(.40,14.05),(.60,14.70),(.60,15.6),(.72,15.66),(.72,15.95),(.40,15.95)],STL,None,96,.03); lathe("cback",[(.65,14.75),(2.5,14.2),(3.4,13.45),(3.4,13.7),(2.5,14.55),(.65,15.1)],DRK,None,192,.03)
for k in range(24): x,y=pl(3.32,15*k); lathe("b",[(0,0),(.055,0),(.055,.05),(0,.06)],STL,None,6,.008).location=(x,y,13.42)
for k in range(8): # cooling pipes on the back
    a=45*k+20; p=[(*pl(1.0+1.9*u,a+14*math.sin(u*3)),15.05-1.35*u**1.5+.12) for u in np.linspace(0,1,30)]; curve("cp",p,.06,COPP,None,6)
# ---- droplet gun (left) and catcher (right)
def horiz(o,x,z,s=1): o.matrix_world=Matrix.Translation((x,0,z))@Matrix.Rotation(s*math.pi/2,4,'Y'); return o
horiz(lathe("noz",[(0,-1.9),(.42,-1.9),(.42,-.9),(.30,-.8),(.30,-.45),(.36,-.42),(.36,-.30),(.16,-.12),(.055,.0),(.035,.0),(.03,-.05),(0,-.05)],STL,None,128,.02),-2.75,11.4); horiz(lathe("noz2",[(.43,-1.55),(.52,-1.55),(.52,-1.05),(.43,-1.05)],GP,None,128,.02),-2.75,11.4)
for k in range(5): horiz(lathe("nf",[(.41,-.0),(.50,-.0),(.50,.04),(.41,.04)],DRK,None,96,.006),-4.55+.10*k,11.4)
horiz(lathe("cat",[(.40,-1.7),(.52,-1.7),(.52,.0),(.40,.0),(.34,-.25),(.34,-1.6),(0,-1.65),(0,-1.7)],STL,None,128,.02),2.75,11.4,-1); horiz(lathe("cat2",[(.51,-.35),(.60,-.35),(.60,-.15),(.51,-.15)],GP,None,128,.02),2.75,11.4,-1)
# ---- frame: two back columns, ring plates, brackets
for s in(-1,1):
    lathe("cl",[(0,-5.4),(.20,-5.4),(.20,15.2),(0,15.2)],STL,None,64,.02).location=(s*3.55,2.1,0)
    for z in(-4.9,-.7,.9,4.6,6.0,7.9,11.4,13.2): lathe("cc",[(.19,-.22),(.34,-.22),(.34,.22),(.19,.22)],DRK,None,64,.03).location=(s*3.55,2.1,z)
    tube((s*3.55,2.1,11.4),(s*3.55,0,11.4),.12,STL); tube((s*3.55,2.1,13.2),(s*3.2,.6,13.2),.12,STL)
def flange(n,z,r0,r1,h,mat): g=Point(0,0).buffer(r1,128).difference(Point(0,0).buffer(r0,128)); hs=[Point(*pl((r0+r1)/2+.12,15*k)).buffer(.06) for k in range(24)]; return flat(n,g.difference(unary_union(hs)),z,h,mat,None,.03,3)
flange("fa",9.35,2.35,3.15,.16,ALU); lathe("apc",[(.30,7.9),(.62,7.75),(1.6,7.75),(1.6,8.05),(1.2,8.10),(.42,8.10)],ALU,None,192,.03); flange("fb",7.78,1.55,2.5,.12,DRK)
for k in range(6): x,y=pl(2.75,60*k+30); y>-1 and tube((x*.86,y*.86,7.8),(x,y,9.3),.07,STL)
for s in(-1,1): tube((s*3.55,2.1,7.9),(s*2.2,.8,7.8),.12,STL)
def mirror(n,c,a,b,r,mat=MIR,flatm=False):
    nrm=((V(a)-c).normalized()+(V(b)-c).normalized()).normalized(); q=nrm.to_track_quat("Z","Y").to_matrix().to_4x4(); E_=empty(n); E_.matrix_world=Matrix.Translation(c)@q
    if not flatm: lathe(n+"g",[(0,0)]+[(x,.05*x*x) for x in np.linspace(.05,r,20)]+[(r,-.30),(0,-.30)],mat,E_,160,.012,30); lathe(n+"f",[(r+.015,-.36),(r+.17,-.36),(r+.17,.02),(r+.10,.07),(r+.015,.07)],DRK,E_,160,.02); lathe(n+"b",[(0,-.62),(r*.7,-.62),(r*.95,-.42),(r+.1,-.36),(0,-.36)],ALU,E_,128,.03)
    else:
        flat(n+"g",sbox(-r,-r,r,r),-.06,.12,mat,E_,.012); flat(n+"f",sbox(-r-.22,-r-.22,r+.22,r+.22).buffer(.08).difference(sbox(-r-.01,-r-.01,r+.01,r+.01)),-.08,.26,DRK,E_,.03); flat(n+"b",sbox(-r-.1,-r-.1,r+.1,r+.1),-.36,.28,ALU,E_,.04)
    for k in range(3): x,y=pl((r+.09)*(1 if not flatm else 1.32),120*k+45 if not flatm else 45+90*k); lathe("k",[(0,.05),(.075,.05),(.075,.12),(.05,.15),(0,.15)],GP,E_,32,.01).location=(x,y,0)
    for k in range(3): p=E_.matrix_world@V((*pl(r*.55,120*k),-.6)); e=V((c.x+(1.0 if c.x>0 else -1.0 if c.x<0 else 0)*.75,1.75,c.z)); tube(p,p.lerp(e,.55),.055,STL,24); tube(p.lerp(e,.5),e,.085,DRK,24)
    s=1 if c.x>=0 else -1; box(n+"br",(.9,.35,.75),(c.x+s*.75,1.9,c.z),DRK,(0,0,0),.05); tube((c.x+s*.75,2.1,c.z),(s*3.55,2.1,c.z),.13,STL); return E_,nrm
mirror("m1",M1,AP,MK,1.05); EM,_=mirror("mk",MK,M1,M3,.80,MIR,True); mirror("m3",M3,MK,M4,1.05); mirror("m4",M4,M3,WF,.95)
# pattern on the mask
PAT=plain("pat",(.02,.02,.03),.25); rnd=random.Random(3); cells=[]
for i in range(9):
    for j in range(9):
        x,y=-.66+.165*i,-.66+.165*j; k=rnd.random()
        cells.append(sbox(x-.065,y-.065,x+.065,y+.065) if k<.33 else sbox(x-.065,y-.02,x+.065,y+.02) if k<.66 else sbox(x-.02,y-.065,x+.02,y+.065))
flat("pattern",MultiPolygon(cells),.006,.010,PAT,EM,.002,1)
# ---- wafer stage
STG=empty("stage"); STG.location=(0,0,0); box("sg1",(6.6,5.4,.45),(0,.2,-5.25),DRK,b=.06); 
for y in(-1.7,2.0): box("rail",(6.6,.28,.16),(0,y,-4.95),STL,b=.03)
box("sg2",(3.9,4.6,.22),(0,0,-4.80),ALU,b=.05,par=STG)
for sx in(-1,1):
    for sy in(-1,1): lathe("ss",[(0,-4.69),(.10,-4.69),(.10,-4.63),(0,-4.62)],GP,STG,48,.01).location=(sx*1.75,sy*2.05,0)
RW=1.72; WM=metal("wm",(.16,.165,.20),.06,.0,None,scr=.01); lathe("chuck",[(0,-4.70),(RW+.12,-4.70),(RW+.12,-4.60),(0,-4.60)],STL,STG,192,.012); wfr=Point(0,0).buffer(RW,192).difference(Point(0,-RW-.02).buffer(.07)); flat("wafer",wfr,-4.578,.040,WM,STG,.006)
DS=.40; DIES=[]
def diemat(k): m=metal(f"dm{k}",(.20,.20,.25),.12,scr=.02); P(m).inputs["Thin Film Thickness"].default_value=430; P(m).inputs["Thin Film IOR"].default_value=1.7; P(m).inputs["Emission Color"].default_value=(.35,.30,1,1); return m
gt=[(.24,.25,.40),(.34,.25,.42),(.22,.32,.42)]
for i in range(-4,5):
    for j in range(-4,5):
        x,y=i*DS,j*DS
        if math.hypot(abs(x)+DS/2,abs(y)+DS/2)>RW-.05: continue
        e=empty(f"d{i}{j}",STG); e.location=(x,y,-4.556); m=diemat(f"{i}{j}"); P(m).inputs["Thin Film Thickness"].default_value=330+55*math.hypot(i,j)+14*i; a=DS/2-.018; r2=random.Random(5); bl=[sbox(-a,-a,a,a)]; flat("die",bl[0],0,.004,m,e,0); q=[]
        for u in range(4):
            for v in range(4):
                x0,y0=-a+.02+u*.088,-a+.02+v*.088; k=(u*3+v*5)%4; q.append(sbox(x0,y0,x0+(.075 if k!=1 else .034),y0+(.075 if k!=2 else .034)))
        flat("blk",MultiPolygon(q),.0045,.004,m,e,0); DIES.append((i,j,e,m))
DIES.sort(key=lambda d:(-d[1],d[0] if d[1]%2 else -d[0]))
def panel(x0,x1,z0,z1,y=2.75):
    g=sbox(x0+.03,z0+.03,x1-.03,z1-.03).buffer(-.05).buffer(.05); w=x1-x0; hs=[Point(x,z).buffer(.05) for x in(x0+.18,x1-.18) for z in(z0+.18,z1-.18)]
    if w>1.2: hs+=[sbox(x0+.45,z,x1-.45,z+.09).buffer(.03) for z in np.arange(z0+.45,z1-.45,.24)]
    o=flat("pn",g.difference(unary_union(hs)),0,.14,DRK,None,.025,2); o.matrix_world=Matrix.Translation((0,y,0))@Matrix.Rotation(math.pi/2,4,'X')
for z0,z1 in((-4.8,-2.6),(-2.6,-.2),(-.2,2.4),(2.4,4.9),(4.9,7.4),(9.6,11.9),(11.9,14.6)):
    for x0,x1 in((-3.3,-1.2),(-1.2,1.2),(1.2,3.3)): panel(x0,x1,z0,z1)
rb=random.Random(11)
for s in(-1,1): # electronics and pipes along the columns
    for z in(-3.6,-1.9,2.9,7.0,9.4):
        h=rb.uniform(.9,1.3); box("eb",(.62,.85,h),(s*4.15,1.9,z),ALU if rb.random()<.5 else DRK,b=.05)
        for k in range(4): box("ebf",(.05,.7,.035),(s*4.48,1.9,z-h/2+.2+.17*k),BLK,b=.008)
        lathe("con",[(0,0),(.09,0),(.09,.10),(.06,.12),(.06,.2),(0,.2)],GP,None,32,.01).location=(s*4.15,1.65,z+h/2)
        curve("hs",[(s*(4.15-.35*math.sin(u*3.14)*.6-.35*u),1.65-.25*math.sin(u*3.14),z+h/2+.2+.75*math.sin(u*2.2)) for u in np.linspace(0,1,24)],.035,BLK,None,4)
    for k in range(4): curve("pp",[(s*(2.95-.14*k)+.02*math.sin(z*1.3+k),2.45,z) for z in np.linspace(-4.7,14.4,70)],.045,(COPP,STL,BLK,STL)[k],None,4)
lathe("ped",[(0,-6.3),(4.6,-6.3),(4.6,-5.75),(4.4,-5.55),(0,-5.55)],DRK,None,192,.06); lathe("pedr",[(4.58,-6.05),(4.66,-6.05),(4.66,-5.95),(4.58,-5.95)],GP,None,192,.01)
curve("lfd",[(0,0,15.9),(0,0,16.4),(.06,.02,16.75),(.35,.12,17.05),(.8,.3,17.15),(2.2,.9,17.15),(2.9,1.5,17.0),(3.3,2.0,16.5),(3.5,2.15,15.6)],.34,STL,None,12); lathe("lfr",[(.33,16.0),(.52,16.0),(.52,16.2),(.33,16.2)],GP,None,96,.02)
# ---- light
def plasmat(n,c0,c1,pw,sc_,seed):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N=t.nodes.new; L_=t.links.new; e=N("ShaderNodeEmission"); tr=N("ShaderNodeBsdfTransparent"); ad=N("ShaderNodeAddShader"); lw=N("ShaderNodeLayerWeight"); lw.inputs[0].default_value=.5; inv=N("ShaderNodeMath"); inv.operation="SUBTRACT"; inv.inputs[0].default_value=1; p=N("ShaderNodeMath"); p.operation="POWER"; p.inputs[1].default_value=pw; tc=N("ShaderNodeTexCoord"); no=N("ShaderNodeTexNoise"); no.noise_dimensions="4D"; no.name="NO"; no.inputs["Scale"].default_value=sc_; no.inputs["Detail"].default_value=6; no.inputs["Distortion"].default_value=1.1; no.inputs["W"].default_value=seed; mr=N("ShaderNodeMapRange"); mr.inputs[1].default_value=.40; mr.inputs[2].default_value=.72; a=N("ShaderNodeMath"); a.operation="MULTIPLY"; mu=N("ShaderNodeMath"); mu.operation="MULTIPLY"; mu.name="S"; cr=N("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color=(*c0,1); cr.color_ramp.elements[1].color=(*c1,1); cr.color_ramp.elements[1].position=.75; o=N("ShaderNodeOutputMaterial")
    L_(tc.outputs["Object"],no.inputs[0]); L_(no.outputs[0],mr.inputs[0]); L_(lw.outputs["Facing"],inv.inputs[1]); L_(inv.outputs[0],p.inputs[0]); L_(p.outputs[0],a.inputs[0]); L_(mr.outputs[0],a.inputs[1]); L_(a.outputs[0],mu.inputs[0]); L_(a.outputs[0],cr.inputs[0]); L_(cr.outputs[0],e.inputs[0]); L_(mu.outputs[0],e.inputs[1]); L_(e.outputs[0],ad.inputs[0]); L_(tr.outputs[0],ad.inputs[1]); L_(ad.outputs[0],o.inputs[0]); return m
RED=beamat("red",(1,.03,.012),1.6); UV=beamat("uv",(.36,.30,1),1.5); PLA=plasmat("pla",(1,.045,.010),(1,.30,.07),1.6,2.3,1.); PLB=plasmat("plb",(1,.10,.02),(1,.55,.22),2.2,3.4,5.); COR=beamat("cor",(1,.62,.34),3.2); SPM=plain("spm",(1,.5,.2),.4); P(SPM).inputs["Emission Color"].default_value=(1,.34,.10,1); P(SPM).inputs["Emission Strength"].default_value=9
UV0=beamat("uv0",(.36,.30,1),2.2)
LAS=[cone("las",(0,0,15.9),(0,0,11.4),.24,.05,RED),cone("las2",(0,0,15.9),(0,0,11.4),.09,.025,RED)]
BEAMS=[cone("b0",(0,0,13.2),AP,2.4,.16,UV0),cone("b1",AP,M1,.12,.40,UV),cone("b2",M1+V((0,0,.05)),MK,.40,.36,UV),cone("b3",MK,M3,.36,.40,UV),cone("b4",M3,M4,.40,.30,UV),cone("b5",M4,WF,.30,.10,UV)]
def sph(n,r,mat,N=48): return lathe(n,[(r*math.sin(a),-r*math.cos(a)) for a in np.linspace(0,math.pi,28)],mat,None,N,0,80)
BALL=sph("ball",1.,PLA,64); BAL2=sph("ball2",1.,PLB,64); CORE=sph("core",1.,COR,48); SPK=[]
for k in range(150): o=sph("sp",1.,SPM,8); d=V((random.gauss(0,1),random.gauss(0,1),random.gauss(0,1))).normalized(); SPK.append((o,d,random.uniform(.5,1.6),random.uniform(.004,.013)))
for o in[BALL,BAL2,CORE]+[s[0] for s in SPK]: o.visible_shadow=False
DROPS=[sph(f"dr{k}",.115,TIN,64) for k in range(5)]
FL=bpy.data.lights.new("fl","POINT"); FL.shadow_soft_size=.25; FL.color=(1,.70,.48); FLO=bpy.data.objects.new("fl",FL); sc.collection.objects.link(FLO); FLO.location=S_
WL=bpy.data.lights.new("wl","POINT"); WL.shadow_soft_size=.2; WL.color=(.45,.40,1); WLO=bpy.data.objects.new("wl",WL); sc.collection.objects.link(WLO); WLO.location=WF+V((0,-.3,.6))
L=[area((-7,-6,9),(0,0,8),3.0,170,(.82,.91,1),9),area((7.5,-2,3),(0,0,3),2.0,95,(.86,.93,1),12),area((4,-7,-4),(0,0,0),2.0,80,(1,.50,.20),3),area((-2,-8,8),(0,2,3),4.0,120,(.80,.88,1),12),area((-3,-3,1.5),(0,0,-4.5),1.2,10,(.85,.92,1))]
def bg_plane():
    m=bpy.data.materials.new("bdm"); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N=t.nodes.new; e=N("ShaderNodeEmission"); o=N("ShaderNodeOutputMaterial"); tc=N("ShaderNodeTexCoord"); g=N("ShaderNodeTexGradient"); g.gradient_type="SPHERICAL"; mp=N("ShaderNodeMapping"); mp.vector_type="TEXTURE"; mp.inputs["Scale"].default_value=(32,46,1); c=N("ShaderNodeValToRGB"); c.color_ramp.interpolation="EASE"; q=c.color_ramp.elements; q[0].color=(.0008,.0009,.0014,1); q[1].color=(.016,.021,.034,1)
    for a,b in ((tc.outputs["Object"],mp.inputs[0]),(mp.outputs[0],g.inputs[0]),(g.outputs[0],c.inputs[0]),(c.outputs[0],e.inputs[0]),(e.outputs[0],o.inputs[0])): t.links.new(a,b)
    camera((0,-5,1),(0,0,1),50,2); q=obj("bdp",[(-130,-160,0),(130,-160,0),(130,160,0),(-130,160,0)],[(0,1,2,3)],m,par=sc.camera); q.location=(0,0,-95); q.visible_glossy=False; q.visible_diffuse=False
bg_plane(); setup(540,960,int(os.environ.get("SMP","8"))); sc.view_settings.exposure=-.35; sc.cycles.adaptive_threshold=.08; sc.cycles.adaptive_min_samples=4; sc.cycles.transparent_max_bounces=24
