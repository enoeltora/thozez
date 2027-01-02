import sys,os; sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from wkit import *
import time
random.seed(4); V=Vector
bg=studio_env(base=(.006,.007,.011),boxes=[(-62,14,7,56,6,(.80,.90,1),5),(66,8,5,56,8,(.78,.88,1),4),(175,55,34,7,3.2,(1,.97,.93),10),(140,0,10,30,4.0,(1,.58,.30),8),(-140,10,12,40,2.4,(1,.68,.42),12),(0,84,40,5,2.6,(.85,.92,1),8),(20,-60,50,12,.7,(.7,.8,1),18)])
SIL=metal("sil",(.44,.455,.49),.20,scr=.06); STL=metal("stl",(.62,.64,.68),.16,aniso=.6,mode="lathe",scr=.04); DRK=metal("drk",(.09,.095,.11),.30,scr=.05); GOLD=metal("gold",(.86,.60,.24),.16,scr=.04); COP=metal("cop",(.86,.36,.15),.18,scr=.03)
GLO=M("glo",(.012,.012,.015),.10,coat=1.,smudge=.04); MAT_=M("mat",(.016,.016,.019),.42,coat=.2,bump=(160,.10)); RED_=M("red",(.62,.008,.014),.16,coat=1.,edge=.35); SILC=M("silc",(.115,.118,.128),.44,coat=.12,sss=0.,bump=(90,.04)); WHT=plain("wht",(.78,.77,.75),.34,.4); PCB=M("pcb",(.010,.016,.030),.35,coat=.5,bump=(220,.06)); MEM=M("mem",(.55,.36,.16),.24,metal=.85,bump=(3,.0)); MESH=metal("mesh",(.20,.205,.22),.34)
def sm(p,k=4):                       # smooth turned profile: corner cutting, so long curves have no facets
    for _ in range(k): p=[p[0]]+[q for a,b in zip(p,p[1:]) for q in ((a[0]*.75+b[0]*.25,a[1]*.75+b[1]*.25),(a[0]*.25+b[0]*.75,a[1]*.25+b[1]*.75))]+[p[-1]]
    return p
EB=empty("eb"); PARTS=[]
def part(n,z0,zx): e=empty(n,EB); e["z0"]=z0; e["zx"]=zx*.93; PARTS.append(e); return e
# --- outer cap: glossy black, red ring, microphone slot, touch dimple
p=part("cap",0.,-2.35); lathe("cap",sm([(0,-.62),(.30,-.60),(.34,-.585),(.62,-.52),(.86,-.38),(.985,-.16),(1.0,0),(.965,.02),(.955,-.10),(.80,-.36),(.50,-.49),(0,-.54)]),GLO,p,220,0); ring("capr",.985,1.012,-.075,-.030,RED_,p,b=.006); lathe("dim",[(0,-.632),(.16,-.630),(.20,-.622),(.215,-.606),(.19,-.598),(0,-.60)],STL,p,120,.006)
for a in range(-26,27,4): x,y=pl(.80,a+90); o=flat("slot",LineString([(0,-.035),(0,.035)]).buffer(.0135),0,.03,DRK,p,.003); o.location=(x,y,-.415); o.rotation_euler=(math.radians(38)*-math.sin(math.radians(a+90))*-1,0,math.radians(a))
# --- microphone on its flex
p=part("mic",-.28,-1.62); box("mc",(.34,.26,.11),(0,.42,0),GOLD,b=.018,par=p); lathe("mh",[(0,-.062),(.035,-.062),(.045,-.056),(0,-.056)],MAT_,p,40,.002).location=(0,.42,0); flat("fx",LineString([(0,.42),(0,-.10),(.42,-.40)]).buffer(.085,cap_style=1),.075,.014,M("flex",(.30,.10,.012),.3,coat=.6),p,.003); box("mc2",(.20,.16,.07),(.40,-.38,.03),MAT_,b=.01,par=p)
# --- battery
p=part("bat",-.16,-1.02); lathe("bt",[(0,-.17),(.52,-.17),(.575,-.155),(.595,-.12),(.595,.10),(.57,.13),(.50,.135),(.49,.15),(.42,.165),(0,.165)],STL,p,160,.014); ring("btr",.585,.606,-.05,.03,RED_,p,b=.002)
# --- board with chips
p=part("pcb",.05,-.42); g=Point(0,0).buffer(.80,96).difference(Point(.80,0).buffer(.11)).difference(Point(-.80,0).buffer(.11)); flat("bd",g,0,.05,PCB,p,.008); flat("bde",Point(0,0).buffer(.775,96).difference(Point(0,0).buffer(.745,96)).difference(sbox(.6,-.2,1,.2)).difference(sbox(-1,-.2,-.6,.2)),-.027,.006,GOLD,p,.001)
for x,y,s,t,m in ((0,.05,.46,.07,GLO),(-.42,.30,.20,.06,MAT_),(.40,.34,.22,.05,MAT_),(.36,-.34,.17,.06,DRK),(-.34,-.36,.24,.05,GLO)): box("ic",(s,s*.86,t),(x,y,-.025-t/2),m,b=.010,par=p)
for k in range(46):
    a=random.uniform(0,360); r=random.uniform(.34,.70); x,y=pl(r,a)
    if all(max(abs(x-q[0]),abs(y-q[1]))>q[2]*.5+.05 for q in ((0,.05,.46),(-.42,.30,.20),(.40,.34,.22),(.36,-.34,.17),(-.34,-.36,.24))) and abs(x)<.66: box("sm",(.052,.03,.03),(x,y,-.042),random.choice((GOLD,MAT_,SIL)),rot=(0,0,random.choice((0,math.pi/2))),b=.005,par=p)
# --- driver: steel pot with magnet, copper coil, membrane
p=part("mag",.22,.18); lathe("pot",[(0,-.16),(.66,-.16),(.70,-.145),(.72,-.11),(.72,.10),(.66,.10),(.66,-.06),(0,-.06)],STL,p,180,.012); lathe("mgt",[(0,-.06),(.44,-.06),(.455,-.045),(.455,.05),(.44,.065),(0,.065)],RED_,p,140,.008); lathe("plt",[(0,.065),(.46,.065),(.465,.075),(.465,.105),(.455,.115),(0,.115)],SIL,p,140,.006); [lathe("ph",[(0,-.163),(.05,-.163),(.055,-.159),(0,-.159)],MAT_,p,32,.001).__setattr__("location",(*pl(.50,a),0)) for a in range(0,360,45)]
COILP=part("coil",.34,.72); [lathe("co",[(.545+.013*math.cos(a),z+.013*math.sin(a)) for a in np.linspace(0,2*math.pi,9)],COP,COILP,120,0,80) for z in np.arange(-.115,.12,.0265)]; lathe("cob",[(.525,-.13),(.535,-.13),(.535,.15),(.525,.15),(.525,-.13)],WHT,COILP,120,0)
MEMP=part("mem",.42,1.16); pr=[(0,.10),(.20,.085),(.36,.035),(.50,-.03),(.53,-.045),(.56,-.03),(.62,.045),(.70,.075),(.77,.045),(.80,0),(.84,0)]; N=240; vs=[]; PR=fillet(pr,.05,6)
for r,z in PR:
    for j in range(N): a=2*math.pi*j/N; k=max(0,min(1,(r-.56)/.03))*max(0,min(1,(.78-r)/.03)); vs.append((r*math.cos(a+.25*k*0),r*math.sin(a),z+.012*k*math.sin(a*48+r*26)))
obj("mm",vs,[(i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j) for i in range(len(PR)-1) for j in range(N)],MEM,60,MEMP); ring("mr",.80,.87,-.03,.025,SIL,MEMP,b=.006)
# --- front shell with nozzle
p=part("front",.30,1.95); lathe("fr",sm([(.94,-.26),(.985,-.26),(1.0,-.24),(1.0,-.06),(.97,.16),(.86,.40),(.66,.58),(.50,.68),(.44,.78),(.42,.98),(.45,1.0),(.45,1.06),(.40,1.08),(.34,1.08),(.34,.80),(.42,.62),(.62,.50),(.82,.32),(.93,.12),(.94,-.26)]),GLO,p,220,0); ring("frr",.99,1.008,-.20,-.17,SIL,p,b=.003); lathe("grl",[(0,1.055),(.33,1.055),(.34,1.045),(0,1.04)],MESH,p,90,.003)
for i in range(-6,7):
    for j in range(-6,7):
        x=i*.052+(j%2)*.026; y=j*.045
        if x*x+y*y<.30**2: lathe("gh",[(0,1.0575),(.016,1.0575),(.016,1.05),(0,1.05)],MAT_,p,14,0).location=(x,y,0)
# --- silicone tip
p=part("tip",.56,2.75); lathe("tp",sm([(.40,.52),(.46,.52),(.47,.60),(.47,.98),(.52,1.16),(.62,1.14),(.80,.94),(.94,.66),(1.0,.40),(1.02,.38),(1.035,.40),(1.0,.68),(.86,1.02),(.66,1.25),(.48,1.33),(.38,1.31),(.35,1.22),(.36,.60),(.40,.52)]),SILC,p,220,0).scale=(.92,.92,.92)
def explode(k,t=0.):
    for i,e in enumerate(PARTS): q=E(min(1,max(0,k*1.35-.35*abs(i-4)/5))); e.location=(0,0,e["z0"]+(e["zx"]-e["z0"])*q); e.rotation_euler=(0,0,.10*math.sin(t*.9+i)*q)
area((-3.6,-4.6,4.4),(0,0,0),1.1,420,(1,.95,.90),3.2); area((4.6,1.8,2.4),(0,0,0),.5,300,(.70,.84,1),4.2); area((-4.2,3.0,-1.0),(0,0,0),.7,160,(1,.50,.26),2.6)
