import sys; sys.path.insert(0,"/home/claude/real")
from wkit import *
import time
random.seed(5); V=Vector
bg=studio_env(base=(.006,.007,.011),boxes=[(-62,10,7,60,6,(.80,.90,1),5),(66,5,5,62,8,(.78,.88,1),4),(175,55,34,7,3.2,(1,.97,.93),10),(140,0,10,30,4.5,(1,.42,.14),8),(-140,10,12,40,2.4,(1,.62,.34),12),(0,82,40,5,2.4,(.85,.92,1),8),(20,-60,50,12,.7,(.7,.8,1),18)])
TI=metal("ti",(.30,.315,.35),.24,scr=.07); TIB=metal("tib",(.40,.42,.46),.20,scr=.07); LIP=metal("lip",(.70,.71,.74),.10,.4,None,scr=.04); NAC=plain("nac",(.012,.018,.035),.16,1.); INN=metal("inn",(.10,.105,.12),.34,scr=.06); NI=metal("ni",(.44,.40,.36),.27,scr=.07); HOTM=metal("hotm",(.42,.27,.18),.30,scr=.08); CUT=plain("cut",(.62,.008,.012),.30,.6); GP=metal("gp",(.88,.56,.26),.14,scr=.05); BLK=plain("blk",(.012,.012,.014),.38,.2); REDP=plain("redp",(.70,.010,.014),.25,.8)
def emat(n,c,s): m=plain(n,c,.4); P(m).inputs["Emission Color"].default_value=(*c,1); P(m).inputs["Emission Strength"].default_value=s; return m
def glowmat(n,col,pw=2.2,rim=False,noise=None):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N=t.nodes.new; L_=t.links.new; e=N("ShaderNodeEmission"); e.inputs[0].default_value=(*col,1); tr=N("ShaderNodeBsdfTransparent"); ad=N("ShaderNodeAddShader"); lw=N("ShaderNodeLayerWeight"); lw.inputs[0].default_value=.5; inv=N("ShaderNodeMath"); inv.operation="SUBTRACT"; inv.inputs[0].default_value=1; pwn=N("ShaderNodeMath"); pwn.operation="POWER"; pwn.inputs[1].default_value=pw; mu=N("ShaderNodeMath"); mu.operation="MULTIPLY"; mu.name="S"; o=N("ShaderNodeOutputMaterial"); L_(lw.outputs["Facing"],inv.inputs[1]); L_(lw.outputs["Facing"] if rim else inv.outputs[0],pwn.inputs[0]); s=pwn.outputs[0]
    if noise:
        tc=N("ShaderNodeTexCoord"); no=N("ShaderNodeTexNoise"); no.noise_dimensions="4D"; no.name="NO"; no.inputs["Scale"].default_value=noise; no.inputs["Detail"].default_value=5; no.inputs["Distortion"].default_value=.8; mr=N("ShaderNodeMapRange"); mr.inputs[1].default_value=.38; mr.inputs[2].default_value=.70; a=N("ShaderNodeMath"); a.operation="MULTIPLY"; L_(tc.outputs["Object"],no.inputs[0]); L_(no.outputs[0],mr.inputs[0]); L_(s,a.inputs[0]); L_(mr.outputs[0],a.inputs[1]); s=a.outputs[0]
    L_(s,mu.inputs[0]); mu.inputs[1].default_value=1; L_(mu.outputs[0],e.inputs[1]); L_(e.outputs[0],ad.inputs[0]); L_(tr.outputs[0],ad.inputs[1]); L_(ad.outputs[0],o.inputs[0]); return m
def bset(m,v): m.node_tree.nodes["S"].inputs[1].default_value=v
# ================= ENGINE, axis = local z, front = +z =================
ENG=empty("eng"); ENG.matrix_world=Matrix.Translation((0,200,0))@Matrix.Rotation(math.pi/2,4,'X')      # local z -> -y (towards the camera)
A0,A1=58.,318.        # shells are open on one side (upper right)
def arc(n,pr,mat,par,a0=A0,a1=A1,N=200,e=.01,cap=CUT):
    pr=fillet(pr,e); K=N+1; vs=[(r*math.cos(math.radians(a0+(a1-a0)*j/N)),r*math.sin(math.radians(a0+(a1-a0)*j/N)),z) for r,z in pr for j in range(K)]; obj(n,vs,[(i*K+j,i*K+j+1,(i+1)*K+j+1,(i+1)*K+j) for i in range(len(pr)-1) for j in range(N)],mat,40,par)
    for a in(a0,a1): c,s=math.cos(math.radians(a)),math.sin(math.radians(a)); obj(n+"c",[(r*c,r*s,z) for r,z in pr],[tuple(range(len(pr)))],cap,30,par)
closed=lambda p:p+[p[0]]
arc("nac",closed([(3.12,.2),(3.20,.75),(3.36,1.02),(3.52,1.05),(3.68,.90),(3.80,.45),(3.92,-.8),(3.90,-2.6),(3.62,-4.4),(3.46,-4.5),(3.42,-4.3),(3.45,-2.6),(3.30,-.8)]),NAC,ENG); arc("lipr",[(3.14,.28),(3.205,.76),(3.365,1.035),(3.52,1.068),(3.695,.91),(3.80,.52)],LIP,ENG,cap=LIP)
arc("ccase",closed([(1.62,-1.5),(1.72,-1.5),(1.80,-2.6),(1.62,-4.2),(1.60,-5.0),(1.86,-5.3),(1.90,-6.6),(1.72,-6.9),(1.80,-7.3),(2.05,-8.9),(1.92,-9.2),(1.84,-9.2),(1.95,-8.9),(1.70,-7.35),(1.62,-6.9),(1.78,-6.5),(1.75,-5.35),(1.50,-5.05),(1.52,-4.2),(1.68,-2.6)]),INN,ENG)
def blades(n,nb,r0,r1,zc,ch,ang0,ang1,mat,par,th=.035,cur=.10,ns=10,nc=10,sweep=0.):
    vs=[];fs=[]
    for b in range(nb):
        a=2*math.pi*b/nb; base=len(vs)
        for i in range(ns+1):
            u=i/ns; r=r0+(r1-r0)*u; g=math.radians(ang0+(ang1-ang0)*u); c_=ch*(.85+.35*math.sin(u*2.2)) if ch>.6 else ch
            for sd in(1,-1):
                for j in range(nc+1):
                    x=j/nc-.5; t_=th*(1-u*.5)*math.sqrt(max(0,1-(2*x)**2))*(1 if ch<.6 else 1)+.004; y=cur*c_*(1-4*x*x)+sd*t_/1.; X=x*c_; tz=X*math.cos(g)-y*math.sin(g); tt_=X*math.sin(g)+y*math.cos(g); aa=a+tt_/r; vs.append((r*math.cos(aa),r*math.sin(aa),zc-tz+sweep*math.sin(u*math.pi)))
        M=2*(nc+1)
        for i in range(ns):
            for sd in range(2):
                for j in range(nc): q=base+i*M+sd*(nc+1)+j; fs.append((q,q+1,q+M+1,q+M) if sd==0 else (q,q+M,q+M+1,q+1))
        top=base+ns*M; fs+=[(top+j,top+j+1,top+nc+1+j+1,top+nc+1+j) for j in range(nc)]
    return obj(n,vs,fs,mat,50,par)
ROT=empty("rot",ENG); blades("fan",22,.72,3.08,0,1.05,18,62,TI,ROT,.045,.10,18,14,.12)
lathe("hub",[(0,1.25),(.10,1.22),(.36,.90),(.60,.45),(.74,.05),(.76,-.55),(0,-.55)],BLK,ROT,160,.03)
sp=[]; 
for k in range(90): u=k/89; a=u*2*math.pi*1.35; z=1.12-.95*u; r=np.interp(z,[.05,.45,.90,1.22],[.74,.60,.36,.10])+.012; sp.append((r*math.cos(a),r*math.sin(a),z))
o=curve("spir",sp,.05,REDP,ROT,4)
blades("ogv",30,1.80,3.40,-2.2,.55,20,20,TIB,ENG,.04,.08,6,8); lathe("drum",[(0,-.6),(1.05,-.9),(1.15,-1.6),(1.22,-3.0),(1.14,-4.6),(.9,-4.9),(.9,-6.6),(1.02,-6.7),(.9,-6.9),(.95,-7.2),(1.05,-9.0),(.98,-9.4),(.55,-10.6),(.12,-11.3),(0,-11.35)],INN,ROT,160,.03)
for k in range(9): z=-1.75-.33*k; blades(f"cp{k}",44+2*k,1.12+.01*k,1.60+.02*k-.03*max(0,k-4)*.8,z,.17,35,48,TIB,ROT,.022,.08,4,6)
arc("comb",closed([(1.02,-4.95),(1.10,-4.92),(1.10,-6.0),(1.18,-6.35),(1.12,-6.38),(1.04,-6.05)]),HOTM,ENG); arc("comb2",closed([(1.62,-5.2),(1.70,-5.2),(1.72,-6.0),(1.66,-6.38),(1.60,-6.36),(1.63,-6.0)]),HOTM,ENG)
for k in range(18): a=math.radians(20*k); lathe("inj",[(0,0),(.10,0),(.10,-.08),(.07,-.12),(.07,-.25),(0,-.25)],GP,ENG,32,.01).location=(1.36*math.cos(a),1.36*math.sin(a),-4.95)
blades("ngv",36,1.10,1.66,-6.52,.26,-40,-40,NI,ENG,.035,.12,4,8); HPT=blades("hpt",48,1.04,1.60,-6.95,.24,38,52,NI,ROT,.030,.16,6,8)
for k in range(4): blades(f"lp{k}",56,1.0+.01*k,1.70+.07*k,-7.45-.42*k,.24,36,50,NI,ROT,.026,.14,5,8)
FIRE=glowmat("fire",(1,.20,.035),1.2,noise=2.6); FIR2=glowmat("fir2",(1,.42,.12),1.6,noise=3.8)
def torus(n,R,r,z,mat,sq=1.5): K,J=120,20; vs=[((R+r*math.cos(2*math.pi*j/J))*math.cos(2*math.pi*i/K),(R+r*math.cos(2*math.pi*j/J))*math.sin(2*math.pi*i/K),z+sq*r*math.sin(2*math.pi*j/J)) for i in range(K) for j in range(J)]; o=obj(n,vs,[(i*J+j,((i+1)%K)*J+j,((i+1)%K)*J+(j+1)%J,i*J+(j+1)%J) for i in range(K) for j in range(J)],mat,80,ENG); o.visible_shadow=False; return o
FR=[torus("f1",1.37,.24,-5.62,FIRE,2.4),torus("f2",1.37,.15,-5.55,FIR2,2.6)]; FLS=[]
for k in range(6): a=math.radians(60*k+20); l=bpy.data.lights.new("fl","POINT"); l.energy=14; l.color=(1,.36,.10); l.shadow_soft_size=.15; q=bpy.data.objects.new("fl",l); sc.collection.objects.link(q); q.parent=ENG; q.location=(1.37*math.cos(a),1.37*math.sin(a),-5.8); FLS.append(l)
EL=[area((-7,193,6),(0,201,0),3.0,210,(.82,.91,1),6),area((8,196,3),(0,204,0),2.2,170,(.86,.93,1),7),area((9,203,1),(1,203,.2),1.6,120,(.84,.92,1),6),area((3,190,-6),(0,200,0),1.8,110,(1,.50,.20),3)]
# ================= ONE BLADE, height = z, chord = x =================
BLD=empty("bld"); H=3.1
def foil(u,n=64,off=0.): # closed section at height u (0..1): camber, thickness, twist
    c=1.36-.22*u; tw=math.radians(20-26*u); out=[]
    for k in range(n):
        a=2*math.pi*k/n; x=.5*(1+math.cos(a)); t_=.20*(1-.35*u)*5*.5*(.2969*math.sqrt(x)-.126*x-.3516*x*x+.2843*x**3-.1015*x**4); cam=.30*4*x*(1-x)*(1-.35*x)*(1-.15*u); s=1 if a<math.pi else -1; X,Y=(x-.42)*c,(cam-.13)*c+s*(t_+.010)*c; out.append((X,Y))
    P_=np.array(out); 
    if off: d=np.roll(P_,-1,0)-np.roll(P_,1,0); nr=np.c_[d[:,1],-d[:,0]]; nr/=np.linalg.norm(nr,axis=1)[:,None]+1e-9; P_=P_+nr*off
    c_,s_=math.cos(tw),math.sin(tw); return np.c_[P_[:,0]*c_-P_[:,1]*s_,P_[:,0]*s_+P_[:,1]*c_]
def airfoil(n,mat,off=0.,ns=48,nk=96,z0=0.,z1=1.,cap=True): 
    vs=[(x,y,H*(z0+(z1-z0)*i/ns)) for i in range(ns+1) for x,y in foil(z0+(z1-z0)*i/ns,nk,off)]; fs=[(i*nk+j,i*nk+(j+1)%nk,(i+1)*nk+(j+1)%nk,(i+1)*nk+j) for i in range(ns) for j in range(nk)]
    if cap: fs+=[tuple(range(nk))[::-1],tuple(ns*nk+j for j in range(nk))]
    return obj(n,vs,fs,mat,40,BLD)
# shell that can turn to glass
SHM=metal("shm",(.46,.42,.38),.25,scr=.06); t=SHM.node_tree; out=[n for n in t.nodes if n.type=="OUTPUT_MATERIAL"][0]; mix=t.nodes.new("ShaderNodeMixShader"); mix.name="GL"; gl=t.nodes.new("ShaderNodeBsdfTransparent"); gl.inputs[0].default_value=(.93,.95,1,1); g2=t.nodes.new("ShaderNodeBsdfGlossy"); g2.inputs["Roughness"].default_value=.04; g2.inputs[0].default_value=(.8,.86,1,1); lw=t.nodes.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value=.30; m2=t.nodes.new("ShaderNodeMixShader"); t.links.new(lw.outputs["Facing"],m2.inputs[0]); t.links.new(gl.outputs[0],m2.inputs[1]); t.links.new(g2.outputs[0],m2.inputs[2]); t.links.new(P(SHM).outputs[0],mix.inputs[1]); t.links.new(m2.outputs[0],mix.inputs[2]); t.links.new(mix.outputs[0],out.inputs[0]); mix.inputs[0].default_value=0
SHELL=airfoil("shell",SHM)
flat("plat",sbox(-.95,-.62,.95,.70).buffer(-.08).buffer(.08),-.08,.17,NI,BLD,.03); lathe("x",[(0,0),(.001,0)],NI,BLD,8)
rt=[(.40,-.16),(.40,-.42),(.52,-.50),(.52,-.60),(.34,-.72),(.42,-.80),(.42,-.90),(.25,-1.02),(.31,-1.09),(.31,-1.18),(.16,-1.30)]; o=flat("root",Polygon(rt+[(-x,z) for x,z in rt[::-1]]),0,1.7,NI,BLD,.02); o.matrix_local=Matrix(((0,0,1,0),(1,0,0,.04),(0,1,0,0),(0,0,0,1)))
# cooling holes: rows on the visible (outer) side, the nose and the tail
HOLEM=plain("hole",(.004,.004,.006),.6); HR=metal("hr",(.62,.58,.54),.18,scr=.04); HOLES=[]
def surf(u,k,nk=96): p=foil(u,nk); a,b=p[(k+1)%nk],p[(k-1)%nk]; d=a-b; n_=np.array((d[1],-d[0])); n_/=np.linalg.norm(n_)+1e-9; return V((*p[k],H*u)),V((*n_,0))
rows=[(48,.030),(44,.030),(52,.030),(60,.028),(68,.028),(37,.028),(28,.028),(78,.026)]
for k,r in rows:
    m=17 if k in(44,48,52) else 14
    for j in range(m):
        u=.06+.88*(j+.5*(k%8==4))/m
        if u>.96: continue
        p,n_=surf(u,k); q=n_.to_track_quat("Z","Y").to_matrix().to_4x4(); lathe("ho",[(0,.006),(r*.8,.006),(r*.8,.004)],HOLEM,BLD,20,0).matrix_local=Matrix.Translation(p)@q; lathe("hr",[(r*.78,.0),(r*.86,.009),(r*1.12,.007),(r*1.2,.0)],HR,BLD,20,.0).matrix_local=Matrix.Translation(p)@q; HOLES.append((p,n_,u,k))
# inside: ribs and the serpentine air path
RIB=metal("ribm",(.50,.46,.42),.30,scr=.05); mid=lambda u,x:(lambda p:V((*((p[int(round(48*(1-x)))%96*0+int(round(math.acos(max(-1,min(1,2*x-1)))/(2*math.pi)*96))%96]+p[(-int(round(math.acos(max(-1,min(1,2*x-1)))/(2*math.pi)*96)))%96])/2),H*u)))(foil(u,96))
INSIDE=[]
for x,z0,z1 in((.30,.0,.86),(.50,.14,1.),(.70,.0,.86)):
    vs=[]
    for i in range(21): u=z0+(z1-z0)*i/20; p=foil(u,96); k=int(round(math.acos(2*x-1)/(2*math.pi)*96)); a,b=p[k],p[-k]; c=(a+b)/2; vs+=[(*(c+(a-c)*.93),H*u),(*(c+(b-c)*.93),H*u)]
    o=obj("rib",vs,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(20)],RIB,40,BLD); s=o.modifiers.new("s","SOLIDIFY"); s.thickness=.035; s.offset=0; INSIDE.append(o)
def path():
    pts=[V((.10,.04,-1.75)),V((.06,.04,-1.2)),V((.0,.03,-.5))]; pts+=[mid(u,.60) for u in np.linspace(.03,.90,14)]+[mid(.95,.52)*1.,]; pts+=[mid(u,.40) for u in np.linspace(.90,.10,14)]+[mid(.06,.30)]+[mid(u,.17) for u in np.linspace(.10,.93,14)]; return pts
def path2(): return [V((.25,.0,-1.75)),V((.25,.0,-1.2)),V((.28,.0,-.5))]+[mid(u,.82) for u in np.linspace(.03,.93,18)]
def resamp(p,n): p=np.array([tuple(q) for q in p]); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; s=np.linspace(0,d[-1],n); return np.c_[[np.interp(s,d,p[:,i]) for i in range(3)]].T
def smoothp(p,it=18): 
    p=p.copy()
    for _ in range(it): p[1:-1]=.5*p[1:-1]+.25*(p[:-2]+p[2:])
    return p
PA=[smoothp(resamp(path(),260)),smoothp(resamp(path2(),160))]; AIRG=glowmat("airg",(.10,.42,1),1.3)
AT=[curve("at",[tuple(q) for q in p],.060,AIRG,BLD,6) for p in PA]; [setattr(o,"visible_shadow",False) for o in AT]
COLD=emat("cold",(.22,.62,1),7); HOT=emat("hot",(1,.20,.03),7); HOT2=emat("hot2",(1,.42,.10),9)
def bit(n,r,l,mat): return lathe(n,[(r*math.sin(a),l*-math.cos(a)) for a in np.linspace(0,math.pi,12)],mat,BLD,10,0,80)
AIR=[bit("air",.026,.070,COLD) for _ in range(64)]; JET=[(bit("jet",.013,.060,COLD),*random.choice(HOLES),random.random()) for _ in range(170)]
FILM=glowmat("film",(.10,.45,1),1.7,rim=True); FS=airfoil("film",FILM,.055); FS.visible_shadow=False
# hot stream: lines around the blade that never touch it
STR=[]
for k in range(230):
    u=random.uniform(.02,.98); sd=random.choice((1,-1)); d=random.uniform(.16,.75); p=foil(u,96,d); idx=range(48,96) if sd>0 else range(48,0,-1); q=[V((*p[i%96],H*u)) for i in idx]; q=[q[0]+V((-2.6+.26*j,(q[0].y*.0)+.02*j*(1 if sd<0 else -1),0)) for j in range(10)]+q; q+=[q[-1]+V((.3*j,-.05*j,0)) for j in range(1,9)]; STR.append((bit("hs",random.uniform(.008,.016),random.uniform(.06,.15),HOT if random.random()<.6 else HOT2),smoothp(resamp(q,120),10),random.random(),random.uniform(.8,1.25)))
HAZ=glowmat("haz",(1,.12,.02),1.1,noise=1.3); HZ=[]
# one crystal: a perfectly even grid of points inside the metal
from shapely.prepared import prep
LATM=emat("latm",(.45,.72,1),6); vs=[];fs=[]; g_=.135
for iz in range(int(H/g_)):
    z=.07+iz*g_; pg=prep(Polygon(foil(z/H,96,-.035)))
    for ix in range(-12,13):
        for iy in range(-8,9):
            x,y=ix*g_,iy*g_
            if pg.contains(Point(x,y)): r=.021; b=len(vs); vs+=[(x+r,y,z),(x-r,y,z),(x,y+r,z),(x,y-r,z),(x,y,z+r),(x,y,z-r)]; fs+=[(b+a,b+c,b+e_) for a,c,e_ in((0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5))]
LAT=obj("lat",vs,fs,LATM,10,BLD); vs2=[];ed=set()
LATL=emat("latl",(.35,.55,.9),.7)
t=LATM.node_tree; tc=t.nodes.new("ShaderNodeTexCoord"); sx=t.nodes.new("ShaderNodeSeparateXYZ"); lt=t.nodes.new("ShaderNodeMath"); lt.operation="LESS_THAN"; lt.name="CLIP"; lt.inputs[1].default_value=0; mx=t.nodes.new("ShaderNodeMixShader"); trn=t.nodes.new("ShaderNodeBsdfTransparent"); ou=[n for n in t.nodes if n.type=="OUTPUT_MATERIAL"][0]; t.links.new(tc.outputs["Object"],sx.inputs[0]); t.links.new(sx.outputs[2],lt.inputs[0]); t.links.new(lt.outputs[0],mx.inputs[0]); t.links.new(trn.outputs[0],mx.inputs[1]); t.links.new(P(LATM).outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],ou.inputs[0])
SWP=glowmat("swp",(1,.05,.03),1.); 
BLL=[area((-4.5,-4.5,5),(0,0,1.4),2.0,95,(.82,.91,1),4),area((4.5,-1.5,3),(0,0,1.4),1.4,80,(.86,.93,1),4.5),area((2.0,-4.5,-2.0),(0,0,1.2),1.2,46,(1,.50,.20),2)]
HL=area((-3.6,-1.0,1.6),(0,0,1.6),1.6,0,(1,.32,.08),3)
def bg_plane():
    m=bpy.data.materials.new("bdm"); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N=t.nodes.new; e=N("ShaderNodeEmission"); o=N("ShaderNodeOutputMaterial"); tc=N("ShaderNodeTexCoord"); g=N("ShaderNodeTexGradient"); g.gradient_type="SPHERICAL"; mp=N("ShaderNodeMapping"); mp.vector_type="TEXTURE"; mp.inputs["Scale"].default_value=(24,34,1); c=N("ShaderNodeValToRGB"); c.name="BGC"; c.color_ramp.interpolation="EASE"; q=c.color_ramp.elements; q[0].color=(.0008,.0009,.0014,1); q[1].color=(.016,.021,.034,1)
    for a,b in ((tc.outputs["Object"],mp.inputs[0]),(mp.outputs[0],g.inputs[0]),(g.outputs[0],c.inputs[0]),(c.outputs[0],e.inputs[0]),(e.outputs[0],o.inputs[0])): t.links.new(a,b)
    camera((0,-5,1),(0,0,1),50,2); q=obj("bdp",[(-90,-110,0),(90,-110,0),(90,110,0),(-90,110,0)],[(0,1,2,3)],m,par=sc.camera); q.location=(0,0,-70); q.visible_glossy=False; q.visible_diffuse=False; return m
BGM=bg_plane(); setup(540,960,int(os.environ.get("SMP","8"))); sc.view_settings.exposure=-.35; sc.cycles.adaptive_threshold=.08; sc.cycles.adaptive_min_samples=4; sc.cycles.transparent_max_bounces=24
def kids(o): return [c for k in o.children for c in [k]+kids(k)]
EO=kids(ENG)+EL; BO=kids(BLD)+BLL+[HL]
