import sys; sys.path.insert(0,"/home/claude/real")
from wkit import *
import time
random.seed(4)
bg=studio_env(base=(.006,.007,.011),boxes=[(-62,10,7,60,5.5,(.80,.90,1),5),(66,5,5,62,9,(.78,.88,1),4),(175,60,34,7,3.6,(1,.97,.93),10),(140,0,10,30,5,(1,.42,.14),8),(-140,10,12,40,2.4,(1,.62,.34),12),(0,82,40,5,2.4,(.85,.92,1),8),(20,-60,50,12,.8,(.7,.8,1),18)])
GOLD=metal("gold",(.92,.60,.27),.20,.6,"lathe",scr=.05); GP=metal("gp",(.94,.63,.30),.12,scr=.05); COP=metal("cop",(.80,.38,.21),.24,.4,"lathe",scr=.07); STL=metal("stl",(.52,.54,.58),.22,scr=.07); SIL=metal("sil",(.74,.74,.76),.17,scr=.05); DRK=metal("drk",(.10,.105,.12),.30,scr=.08); BLUC=plain("bluc",(.012,.045,.17),.35,.4)
def glow(n,c,e): m=plain(n,c,.3); P(m).inputs["Emission Color"].default_value=(*c,1); P(m).inputs["Emission Strength"].default_value=e; return m
HOT=glow("hot",(1,.020,.008),5.5); COLD=glow("cold",(.10,.42,1),4)
Q=empty("q"); PZ=[0,-3.0,-5.5,-7.4,-9.3]; PR_=[3.0,2.72,2.34,1.98,1.66]; TH=.16
LX=[] # cable positions: two banks of lines
for s in(-1,1):
    for r in range(2):
        for k in range(6): LX.append((-.80+.32*k,s*(1.02+.26*r)))
CEN=[(-1.28,.0,.17),(1.28,.0,.13),(0.,.0,.30)]
def plate(i):
    R=PR_[i]; g=Point(0,0).buffer(R,160); hs=[]
    for x,y in LX: hs.append(Point(x,y).buffer(.085,16))
    n=max(18,int(2*math.pi*(R-.13)/.30)); hs+=[Point(*pl(R-.13,360*k/n)).buffer(.032,12) for k in range(n)]
    for a in range(0,360,30):
        for rr in(.62,.80): 
            x,y=pl(R*rr,a+15*(rr>.7)); 
            if abs(y)<.72 and abs(x)>.55 and abs(x)<R-.35 or abs(y)>1.55: hs.append(Point(x,y).buffer(.05,12))
    if i<4: hs+=[Point(x,y).buffer(r+.04,32) for x,y,r in CEN[:2]]
    g=g.difference(unary_union(hs)); flat(f"plate{i}",g,PZ[i],TH,GOLD,Q,.022,4)
    for k in range(6): a=60*k+30; screw(*pl(R-.30,a),PZ[i]+TH/2,.085,STL,Q,k*37)
    lathe("rimr",[(R-.02,PZ[i]-TH/2+.05),(R+.012,PZ[i]-TH/2+.05),(R+.012,PZ[i]+TH/2-.05),(R-.02,PZ[i]+TH/2-.05)],GP,Q,160,.004)
for i in range(5): plate(i)
def tube(p0,p1,r,mat,N=32): p0,p1=V3(p0),V3(p1); d=p1-p0; o=lathe("tb",[(0,0),(r,0),(r,d.length),(0,d.length)],mat,Q,N,r*.12); o.matrix_local=Matrix.Translation(p0)@d.to_track_quat("Z","Y").to_matrix().to_4x4(); return o
V3=Vector
for i in range(4): # supports with end collars
    for k in range(6):
        a=60*k+(0 if i%2 else 0); r1=PR_[i+1]-.30; x,y=pl(r1,a); z0,z1=PZ[i]-TH/2,PZ[i+1]+TH/2; tube((x,y,z1),(x,y,z0),.045,STL,24)
        for z,s in((z0,-1),(z1,1)): lathe("col",[(0,0),(.115,0),(.115,.07),(.075,.13),(0,.13)],GP,Q,48,.012).matrix_local=Matrix.Translation((x,y,z))@(Matrix.Rotation(math.pi,4,'X') if s<0 else Matrix.Identity(4))
# cable banks: straight runs, connector pairs at each plate, one loop per stage
def hexn(x,y,z,h,r,mat): g=Polygon([pl(r,60*k) for k in range(6)]); o=flat("hx",g,z,h,mat,Q,r*.12,2); o.location.x=x; o.location.y=y; return o
for q,(x,y) in enumerate(LX):
    s=1 if y>0 else -1
    for i in range(5):
        z=PZ[i]
        for d in(1,-1):
            if i==4 and d==-1 and abs(y)>1.2: pass
            hexn(x,y,z+d*(TH/2+.05),.10,.078,GP); hexn(x,y,z+d*(TH/2+.19),.13,.062,SIL)
    for i in range(4):
        zt,zb=PZ[i]-TH/2-.24,PZ[i+1]+TH/2+.24; L_=zt-zb; mz=(zt+zb)/2; am=(.30+.05*(q%6)) if i<3 else .22; pts=[]
        for u in np.linspace(0,1,60): # a soft S loop to the outside
            z=zt-L_*u; w=math.exp(-((u-.5)/.17)**2); pts.append((x+(-.10+.04*(q%6))*w*.6,y+s*am*w,z-0*w))
        curve("cx",pts,.026,SIL if i%2==0 else STL,Q,4)
        if i>=1: lathe("att",[(0,-.17),(.062,-.17),(.062,-.13),(.05,-.12),(.05,.12),(.062,.13),(.062,.17),(0,.17)],GP if (q+i)%2 else COP,Q,24,.006).location=(x,y,zb+.24)
# central tubes: helium line (left), return line (right), cold heads
for x,y,r in CEN[:2]:
    tube((x,y,PZ[4]+.9 if x>0 else PZ[3]+.9),(x,y,PZ[0]+1.0),r,STL,64)
    for i in range(4 if x<0 else 5):
        if i<4: lathe("fl",[(r-.02,PZ[i]+TH/2),(r+.17,PZ[i]+TH/2),(r+.17,PZ[i]+TH/2+.07),(r+.05,PZ[i]+TH/2+.10),(r+.05,PZ[i]+TH/2+.22),(r-.02,PZ[i]+TH/2+.22)],SIL,Q,64,.012).location=(x,y,0)
lathe("head1",[(0,-.08),(.62,-.08),(.62,-.30),(.42,-.36),(.42,-1.15),(.55,-1.2),(.55,-1.45),(.36,-1.5),(.36,-2.2),(.60,-2.26),(.60,-2.75),(0,-2.75)],COP,Q,128,.04)
for z in np.arange(-1.62,-2.15,-.085): lathe("fin",[(.34,z-.018),(.47,z-.018),(.47,z+.018),(.34,z+.018)],COP,Q,96,.008)
lathe("still",[(0,-3.12),(.40,-3.12),(.40,-3.5),(.52,-3.55),(.58,-3.65),(.58,-4.75),(.50,-4.88),(.30,-4.92),(.30,-5.40),(0,-5.40)],GOLD,Q,128,.05)
for z in(-3.75,-4.65): lathe("bd",[(.57,z-.05),(.64,z-.05),(.64,z+.05),(.57,z+.05)],GP,Q,128,.012)
for k in range(10): x,y=pl(.605,36*k); lathe("rb",[(0,0),(.03,0),(.03,.03),(0,.035)],STL,Q,16,.004).matrix_local=Matrix.Translation((x*1.05,y*1.05,-3.75))@Matrix.Rotation(math.radians(36*k),4,'Z')@Matrix.Rotation(math.pi/2,4,'Y')
curve("coil",[(.46*math.cos(a),.46*math.sin(a),-5.75-a/(2*math.pi)*.125) for a in np.linspace(0,2*math.pi*10,900)],.043,COP,Q,6); tube((0,0,-7.25),(0,0,-5.6),.10,STL)
for k in range(4): x,y=pl(.42,45+90*k); box("hx",(.42,.42,.36),(x*1.1,y*1.1,-7.86-.0),GP,(0,0,math.radians(45+90*k)),.03,Q)
curve("coil2",[(.30*math.cos(a),.30*math.sin(a),-8.1-a/(2*math.pi)*.11) for a in np.linspace(0,2*math.pi*5,500)],.036,COP,Q,6); lathe("mix",[(0,-8.72),(.62,-8.72),(.66,-8.78),(.66,-9.14),(.62,-9.20),(0,-9.20)],GP,Q,128,.03)
for k in range(3): # copper braids
    a=math.radians(100+120*k); r=1.25; curve("braid",[(r*math.cos(a+.05*math.sin(u*9+j)),r*math.sin(a+.05*math.sin(u*9+j))+.03*j,-7.5-1.7*u+0*j) for u in np.linspace(0,1,40)] if False else [(r*math.cos(a),r*math.sin(a),-7.5),(r*math.cos(a),r*math.sin(a),-7.51)],.02,COP,Q)
# top: feed tubes and a big flange so the machine hangs from something
lathe("top",[(0,1.0),(3.3,1.0),(3.3,1.22),(3.2,1.32),(0,1.32)],SIL,Q,192,.05)
for k in range(6): x,y=pl(2.55,60*k); tube((x,y,TH/2),(x,y,1.0),.06,STL,32); lathe("col",[(0,0),(.14,0),(.14,.08),(.09,.15),(0,.15)],GP,Q,48,.012).location=(x,y,TH/2)
for x,y in LX: tube((x,y,TH/2+.25),(x,y,1.0),.026,SIL,16)
# ---- the chip on its cold finger, under a shield that slides away
FIN=empty("fin",Q); box("arm",(.16,.62,1.55),(0,0,-10.12),GP,(0,0,0),.03,FIN); box("armt",(.9,.9,.12),(0,0,-9.44),GP,(0,0,0),.03,FIN)
for z in(-9.62,-9.8): 
    for y in(-.2,.2): lathe("s",[(0,0),(.05,0),(.05,.03),(0,.035)],STL,FIN,24,.005).matrix_local=Matrix.Translation((-.08,y,z))@Matrix.Rotation(-math.pi/2,4,'Y')
CH=empty("chip",FIN); CH.matrix_local=Matrix.Translation((0,-.31,-10.45))@Matrix.Rotation(math.pi/2,4,'X')  # local z looks to -y
def sq(a,r=.0): return sbox(-a,-a,a,a).buffer(-r).buffer(r) if r else sbox(-a,-a,a,a)
flat("pk",sq(.60,.07).difference(sq(.345,.02)),.05,.16,metal("gpk",(.50,.29,.115),.24,scr=.06),CH,.022,4); flat("pkb",sq(.55),-.03,.04,GOLD,CH,.006); DIE=metal("die",(.018,.022,.040),.10,scr=.02); flat("die",sq(.29,.012),.035,.045,DIE,CH,.006)
for sx in(-1,1):
    for sy in(-1,1): lathe("ps",[(0,0),(.045,0),(.045,.03),(0,.036)],STL,CH,32,.005).location=(sx*.51,sy*.51,.13)
RED=glow("redq",(1,.012,.006),2.2); TR_=metal("tr",(.95,.70,.36),.12,scr=.02); QB=[]
for i in range(5):
    for j in range(5):
        if (i+j)%2: continue
        x,y=-.20+.10*i,-.20+.10*j; g=Point(0,0).buffer(.026,24).difference(Point(0,0).buffer(.012,24)); o=flat("qb",g,.063,.010,RED.copy(),CH,.002,2); o.location.x=x; o.location.y=y; QB.append(o)
        for dx,dy in((1,0),(0,1)):
            if abs(x+dx*.2)<.25 and abs(y+dy*.2)<.25: curve("wv",[(x+dx*(.028+.144*u)+dy*.010*math.sin(u*30),y+dy*(.028+.144*u)+dx*.010*math.sin(u*30),.062) for u in np.linspace(0,1,60)],.0028,TR_,CH,2)
for k in range(9):
    u=-.24+.06*k
    for a in range(4): c,s=math.cos(a*math.pi/2),math.sin(a*math.pi/2); p=[(u,.272,.062),(u*1.08,.305,.105),(u*1.18,.36,.135)]; curve("bw",[(x*c-y*s,x*s+y*c,z) for x,y,z in p],.0045,TR_,CH,3)
for k in range(4):
    for sx in(-1,1): o=lathe("sma",[(0,0),(.05,0),(.05,.05),(.036,.06),(.036,.20),(0,.20)],SIL,CH,32,.006); o.matrix_local=Matrix.Translation((sx*.60,-.36+.24*k,.05))@Matrix.Rotation(sx*math.pi/2,4,'Y'); curve("cc",[(sx*(.78+.11*math.sin(u*1.57)),-.36+.24*k+.0*u+.9*u**2,.05-.55*u) for u in np.linspace(0,1,24)],.020,SIL,CH,4)
SH=empty("shield",Q); lathe("can",[(.98,-9.42),(1.02,-9.42),(1.02,-11.55),(.94,-11.66),(0,-11.70),(0,-11.64),(.92,-11.60),(.98,-11.52)],COP,SH,160,.02); lathe("canr",[(1.0,-9.42),(1.10,-9.42),(1.10,-9.56),(1.0,-9.60)],GP,SH,160,.02)
# heat and cold, shown as light rings on the two pipes
RINGS=[]
def ringo(n,x,y,r,mat): o=lathe(n,[(r+.012,-.035),(r+.045,-.022),(r+.045,.022),(r+.012,.035)],mat,Q,64,.008); o.location=(x,y,0); RINGS.append(o); return o
UPR=[ringo(f"up{k}",*CEN[1],HOT) for k in range(6)]; DNR=[ringo(f"dn{k}",*CEN[0],COLD) for k in range(5)]
L=[area((-5,-5,2),(0,0,-3),3.0,70,(.82,.91,1),7),area((5.5,-1.5,-2),(0,0,-5),2.0,58,(.86,.93,1),8),area((2.5,-6,-11),(0,0,-8),1.6,62,(1,.50,.20),2.2),area((-2,-4.0,-8.8),(0,0,-10.3),.8,5,(.9,.95,1))]
def bg_plane():
    m=bpy.data.materials.new("bdm"); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N=t.nodes.new; e=N("ShaderNodeEmission"); o=N("ShaderNodeOutputMaterial"); tc=N("ShaderNodeTexCoord"); g=N("ShaderNodeTexGradient"); g.gradient_type="SPHERICAL"; mp=N("ShaderNodeMapping"); mp.vector_type="TEXTURE"; mp.inputs["Scale"].default_value=(24,34,1); c=N("ShaderNodeValToRGB"); c.color_ramp.interpolation="EASE"; q=c.color_ramp.elements; q[0].color=(.0008,.0009,.0014,1); q[1].color=(.016,.021,.034,1)
    for a,b in ((tc.outputs["Object"],mp.inputs[0]),(mp.outputs[0],g.inputs[0]),(g.outputs[0],c.inputs[0]),(c.outputs[0],e.inputs[0]),(e.outputs[0],o.inputs[0])): t.links.new(a,b)
    camera((0,-5,1),(0,0,1),50,2); q=obj("bdp",[(-90,-110,0),(90,-110,0),(90,110,0),(-90,110,0)],[(0,1,2,3)],m,par=sc.camera); q.location=(0,0,-70); q.visible_glossy=False; q.visible_diffuse=False
bg_plane(); setup(540,960,int(os.environ.get("SMP","8"))); sc.view_settings.exposure=-.35; sc.cycles.adaptive_threshold=.08; sc.cycles.adaptive_min_samples=4
