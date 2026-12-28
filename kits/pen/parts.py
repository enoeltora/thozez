import sys; sys.path.insert(0,"/home/claude/pen")
from kit3 import *
import time
bg=studio_env(base=(.030,.028,.038),boxes=[(-70,30,32,22,5.5,(1,.90,.80),8),(178,12,7,60,2.2,(1,.95,.9),5),(75,20,10,45,7,(.90,.94,1),5),(160,60,45,16,3,(1,.9,.86),12),(10,-35,60,14,.9,(.86,.88,1),20),(-40,-28,38,16,3.4,(1,.90,.86),14),(120,-22,16,30,1.8,(1,.93,.9),10)])
RED=M("red",(.60,.006,.010),.26,.30,coat=1,flake=.05,edge=.30); CHR=M("chr",(.90,.86,.82),.13,1,smudge=.05); STEEL=M("steel",(.70,.65,.60),.27,1,smudge=.07); BRASS=M("brass",(.86,.80,.74),.18,1); BLK=M("blk",(.012,.011,.012),.42,coat=.15,bump=(60,.08)); IVO=M("ivo",(.83,.79,.75),.32,sss=.25,coat=.3); ROT=M("rot",(.82,.014,.008),.25,coat=.8,edge=.5,emit=.10); INK=M("ink",(.30,.004,.008),.12,coat=1); COF=M("cof",(.035,.012,.006),.25); GLOWW=M("gw",(1,.03,.02),emit=1.0); CLR=M("clr",(.95,.9,.9),.04,coat=1,alpha=.015); CUT=M("cut",(.75,.70,.68),.5)
DESK=M("desk",(.74,.68,.64),.42,coat=.2,bump=(18,.05),smudge=.08); WALL=M("wall",(.60,.355,.235),.85,bump=(7,.25)); RIB=M("rib",(.80,.77,.74),.35,coat=.4); PAPER=M("paper",(.90,.87,.83),.8,bump=(80,.06)); DARK=M("dark",(.050,.003,.004),.75)
PEN=empty("pen"); PART={}
def part(n): PART[n]=empty(n,PEN); return PART[n]
# --- refill (thin tube with visible ink), ball tip
p=part("refill"); lathe("rt",[(0,.075),(.010,.077),(.0165,.092),(.019,.12),(.020,.34),(.030,.37),(.031,.46),(.045,.48),(.045,.56),(0,.56)],BRASS,p,64,.003); lathe("rb",[(0,.55),(.050,.55),(.050,2.02),(0,2.02)],IVO,p,64); lathe("ri",[(.0505,.90),(.0512,.91),(.0512,1.55),(.0505,1.56)],INK,p,64); lathe("fl",[(.049,.835),(.073,.835),(.073,.862),(.049,.862)],CHR,p,64,.004)
# --- spring: real wire with closed ends
def spring(z0,z1,turns=8,r=.066,w=.0085):
    K=turns*36; P=[]
    for i in range(K+1): u=i/K; c=min(1,max(0,(u-.09)/.82)); q=.03*u; P.append((r*math.cos(2*math.pi*turns*u),r*math.sin(2*math.pi*turns*u),z0+q+(z1-z0-.03)*c))
    return P
p=part("spring"); SPR=curve("spr",spring(.45,.833),.0085,CHR,p)
# --- nose cone, grip, barrel, ring, clip
p=part("nose"); lathe("nc",[(.026,.06),(.034,.055),(.050,.10),(.105,.36),(.128,.46),(.128,.52),(.112,.52),(.112,.60),(.085,.60),(.085,.46),(.026,.12),(.026,.06)],CHR,p,128,.008)
gp=[(.100,.52),(.132,.52)]+[(.132+(.0065 if k%2 else 0),.56+k*.021+j) for k in range(32) for j in (0,.017)]+[(.134,1.26),(.134,1.30),(.100,1.30)]
p=part("lower"); lathe("grip",gp,BLK,p,128,.004); lathe("lr",[(.100,1.30),(.139,1.30),(.139,1.345),(.100,1.345)],CHR,p,128,.007)
p=part("upper"); lathe("ub",[(.108,1.345),(.137,1.345),(.142,1.6),(.142,2.55),(.136,2.74),(.108,2.74)],RED,p,160,.010); lathe("ur",[(.092,2.74),(.137,2.74),(.137,2.80),(.128,2.83),(.092,2.83)],CHR,p,128,.008)
cl=[(.0,.137,2.785),(.0,.215,2.785),(.0,.222,2.70),(.0,.205,2.3),(.0,.185,1.98),(.0,.158,1.92),(.0,.175,1.86)]
W=.036; vs=[]; 
for x,y,z in cl:
    k=W*(1-.25*(2.785-z)/.9); vs+=[(-k,y,z),(k,y,z)]
o=obj("clip",vs,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(cl)-1)],CHR,60,p); s=o.modifiers.new("ss","SUBSURF"); s.levels=s.render_levels=3; s=o.modifiers.new("so","SOLIDIFY"); s.thickness=.016; s.offset=0; bev(o,.004); o.rotation_euler.z=math.radians(200)
# --- the clicking mechanism: guide sleeve (cut open), plunger with teeth, turning cam
SAWH=.055; saw=lambda a,h=SAWH: h*(1-abs(((a/45)%1)*2-1)); SLP=.05/42; ZL=2.13
def ribz(a): a=a%90; return ZL+SLP*(a-12) if a<54 else ZL+SLP*2.083*(a-54)*.84      # two ledges: catch at 54, open groove after 78
p=part("sleeve"); ring("sl",.0895,.106,1.86,2.72,CLR,p,b=0)
for k in range(4): ring(f"rib{k}",.070,.088,ribz,2.46,RIB,p,k*90+12,k*90+78,66,0)
p=part("plunger"); ring("pt",.036,.068,lambda a:2.258+saw(a),2.62,STEEL,p,N=240,b=.002)
for k in range(4): ring(f"pf{k}",.066,.084,2.277,2.42,STEEL,p,k*90-4,k*90+4,8,.003)
lathe("pb",[(0,2.60),(.070,2.60),(.070,2.66),(.082,2.68),(.082,3.06),(.076,3.10),(.055,3.118),(0,3.122)],CHR,p,128,.010)
p=part("cam"); ring("cr",.030,.066,2.12,lambda a:2.255+saw(a+16),ROT,p,N=240,b=.002); lathe("cs",[(0,2.022),(.046,2.022),(.046,2.06),(.066,2.08),(.066,2.13),(0,2.13)],ROT,p,96); lathe("cp",[(0,2.1),(.030,2.1),(.030,2.40),(0,2.41)],ROT,p,64)
for k in range(4): ring(f"cf{k}",.064,.086,2.10,lambda a:2.30-SLP*(9-((a+45)%90-45)),ROT,p,k*90-9,k*90+9,18,.0015)
box("mark",(.006,.016,.07),(0,0,0),IVO,b=.002,par=p).matrix_local=Matrix.Rotation(math.radians(22),4,'Z')@Matrix.Translation((.0665,0,2.17))
# --- set: desk, notebook, wall
SET=empty("set"); box("desk",(9,4,.2),(0,.6,-.1),DESK,b=.03,par=SET); box("wall",(12,.2,8),(0,2.7,3),WALL,par=SET)
box("nbc",(2.3,3.0,.05),(-.1,.15,.025),BLK,(0,0,.12),.012,SET); 
for k in range(7): box(f"pg{k}",(2.2-.004*k,2.9,.010),(-.08+.002*k,.15,.056+k*.0105),PAPER,(0,0,.12+.003*math.sin(k*2)),.002,SET)
TOPZ=.125
def cup(x,y): lathe("cup",[(0,0),(.25,0),(.30,.03),(.33,.30),(.34,.62),(.325,.62),(.31,.30),(.28,.06),(0,.05)],IVO,SET,160,.012).location=(x,y,0); curve("h",[(.32+.17*math.sin(a),0,.33+.17*math.cos(a)) for a in np.linspace(.25,math.pi-.25,30)],.028,IVO,SET).location=(x,y,0); lathe("cof",[(0,.52),(.332,.52)],COF,SET,96).location=(x,y,0)
cup(1.35,1.35)
random.seed(3)
for k in range(3): curve(f"clip{k}",[(x*.5,y*.5,0) for x,y in [(.0,.1),(0,.42),(.05,.5),(.12,.5),(.17,.42),(.17,.05),(.12,-.05),(.04,-.05),(-.04,.02),(-.04,.5)]],.007,CHR,SET).matrix_local=Matrix.Translation((-.95+.25*k,-1.15+.12*k,.147 if k>0 else .147))@Matrix.Rotation(k*1.3+.4,4,'Z')
L=[area((-2.6,-1.6,3.6),(0,0,.8),1.4,130,(1,.90,.82)),area((2.6,.6,2.6),(0,0,1.2),.8,60,(.72,.80,1)),area((0,-3.5,1.0),(0,0,1),2.5,14,(1,.85,.8))]
def gobo():
    global SO; S=bpy.data.lights.new("s","SUN"); S.energy=7.5; S.angle=math.radians(.12); S.color=(1,.74,.48); so=bpy.data.objects.new("s",S); sc.collection.objects.link(so); SO=so; d=Vector((.80,.95,-.62)).normalized(); q=d.to_track_quat("-Z","Y"); so.rotation_euler=q.to_euler(); g=empty("g"); g.location=Vector((.2,1.0,1.35))-d*13; g.rotation_euler=q.to_euler()
    for x,y,w,h in [(0,0,.07,6),(0,.05,6,.07),(-3.9,0,6,9),(3.9,0,6,9),(0,4.3,9,6),(0,-4.6,9,6)]: b=box("gb",(w,h,.02),(x,y,0),BLK,par=g); b.visible_camera=False
gobo(); L[0].data.energy=26
