exec(open("/home/claude/lift/base.py").read())
eout=lambda x:1-(1-clamp(x))**3
src=open("/home/claude/thozez/kit/indo-diorama-shorts/scripts/world_film/ex31_nyamuk/film.py").read(); exec(src[src.index("class MB_"):src.index("def build(hi")])   # MB_ + crv
mSTL=mat("stl","#B9BDC6",.24,1.,0,.10); mDRK=mat("drk","#3A3840",.3,.9,.2,.02); mWAL=mat("wal","#C9CCD3",.33,.75,.1,.12); mBLU=mat("ruk","#1C1015",.4,.3,.2,.05); mSKN=mat("skn","#F6E9E2",.3,0,.5,.10); mLIT=mat("lit","#FFFFFF",.4,e=1.7); mSPK=mat("spk","#FFB45A",.4,e=5.); mDOOR=mat("door","#231C24",.30,0,.6,.02); mFLO=mat("flo","#C9CBD2",.45,0,.2,.0); mROP=mat("rop","#CFD3DB",.22,1.,0,.22)
RX,GX,GY,GZ=3.0,-4.6,-.55,17.0; DW=26.
def prism(name,pts,y0,y1,m,parent=None,loc=(0,0,0),bev=.04):
    n=len(pts); a=sum(pts[i][0]*pts[(i+1)%n][1]-pts[(i+1)%n][0]*pts[i][1] for i in range(n)); pts=pts if a>0 else pts[::-1]
    vs=[(x,y0,z) for x,z in pts]+[(x,y1,z) for x,z in pts]; fs=[tuple(range(n)),tuple(range(n,2*n))[::-1]]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]; o=pyd(name,vs,fs,m,parent,loc); o.data.use_auto_smooth=True; o.data.auto_smooth_angle=.6
    if bev: d=o.modifiers.new("b","BEVEL"); d.width=bev; d.segments=3; d.limit_method="ANGLE"
    return o
def tubeo(name,pts,r,m,parent=None,loc=(0,0,0),n=12): B=MB_(); B.tube(pts,r,0,n); me=bpy.data.meshes.new(name); me.from_pydata(B.v,[],B.f); me.materials.append(m); return smooth(obj(name,me,None,parent,loc))
def ellps(name,r,m,parent,loc,rot=(0,0,0)): B=MB_(); B.ell((0,0,0),r,0,32); me=bpy.data.meshes.new(name); me.from_pydata(B.v,[],B.f); me.materials.append(m); return smooth(obj(name,me,None,parent,loc,rot))
def strands(L,seg,R=.085,r=.042,k=6,tw=1.5,fray=0.,wave=None):   # twisted steel rope along +z
    B=MB_()
    for j in range(k):
        p=[]
        for i in range(seg+1):
            z=L*i/seg; f=clamp((z-(L-fray))/fray) if fray else 0; a=6.2832*(j/k+z/tw)+f*.8; q=R+f*f*(.32+.12*(j%3)); w=wave(z) if wave else 0; p.append((q*math.cos(a)+w,q*math.sin(a),z-(f*f*.12*(j%2))))
        B.tube(p,[r*(1-.55*(clamp((z_-(L-fray))/fray) if fray else 0)) for z_ in [L*i/seg for i in range(seg+1)]],0,6)
    return B
def rope(name,m,parent,loc,L,seg,**k): B=strands(L,seg,**k); me=bpy.data.meshes.new(name); me.from_pydata(B.v,[],B.f); me.materials.append(m); return smooth(obj(name,me,None,parent,loc))
# ---------- shaft (scrolls) ----------
SCR=empty("scr"); r_=random.Random(3)
def merge(name,objs,parent):
    bm=bmesh.new(); mats=[]
    for o in objs:
        m=o.data.materials[0]; 
        if m not in mats: mats.append(m)
        n0=len(bm.faces); me=o.data; me.transform(o.matrix_basis); bm.from_mesh(me); bm.faces.ensure_lookup_table()
        for f in bm.faces[n0:]: f.material_index=mats.index(m)
        bpy.data.objects.remove(o)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); [me.materials.append(m) for m in mats]; return obj(name,me,None,parent)
L_=[]
for i in range(-24,34):
    z=3*i; L_.append(cube("b",(16,.5,.34),mDRK,None,(0,4.2,z),0))
    for sd in (-1,1):
        L_+= [cube("k",(.9,.8,.26),mDRK,None,(sd*RX,.72,z),0),cube("q",(.13,.12,1.15),mRED if sd<0 else mRED,None,(sd*5.4,3.7,z+1.5),0),cube("w",(.05,.05,.7),mLIT,None,(sd*1.6,3.9,z+1.5),0)]
        for a in (-.3,.3): L_.append(sphere("s",.075,mCHR,None,(sd*RX+a,.30,z),10))
merge("shaft",L_,SCR)
B=MB_()
for i in range(170):
    x=r_.uniform(-7,7); y=r_.choice((r_.uniform(1.8,3.6),r_.uniform(-3.5,-1.9))); 
    if y<0 and abs(x)<3.4: x=math.copysign(r_.uniform(3.6,6.5),x)
    z=r_.uniform(-70,100); B.tube([(x,y,z),(x,y,z+r_.uniform(.5,1.6))],.014,0,5)
me=bpy.data.meshes.new("stk"); me.from_pydata(B.v,[],B.f); me.materials.append(mWG); STK=obj("stk",me,None,SCR)
for sd in (-1,1): cube(f"rail{sd}",(.32,.5,120),mCHR,None,(sd*RX,0,10),.05); prism(f"railf{sd}",[(sd*RX-.55,-50),(sd*RX+.55,-50),(sd*RX+.55,70),(sd*RX-.55,70)],.25,.36,mSTL,None,bev=0)
RED_=[cube(f"rr{sd}",(.40,.58,1),mRED,None,(sd*RX,0,2.4),0) for sd in (-1,1)]
# ---------- car ----------
CAR=empty("car"); 
cube("floor",(4.3,3.2,.3),mINK,CAR,(0,.1,-.15),.05); cube("flr",(4.34,.06,.10),mRED,CAR,(0,-1.52,-.15),.02); cube("carp",(3.9,2.8,.04),mWHT,CAR,(0,.1,.01),.01)
cube("ceil",(4.3,3.2,.34),mINK,CAR,(0,.1,5.35),.05); cube("clt",(3.0,2.0,.06),mLIT,CAR,(0,-.05,5.16),.02); cube("clr",(4.34,.06,.10),mRED,CAR,(0,-1.52,5.35),.02)
for i in range(4): cube(f"bw{i}",(1.0,.12,5.1),mWAL,CAR,(-1.55+1.033*i,1.6,2.6),.04)
cube("hr",(3.7,.10,.10),mRED,CAR,(0,1.36,1.75),.05)
for x in (-1.5,1.5): cube(f"hb{x}",(.1,.25,.1),mCHR,CAR,(x,1.48,1.75),.02)
for sd in (-1,1):
    cube(f"sw{sd}",(.12,2.9,5.1),mWAL,CAR,(sd*2.08,.15,2.6),.04); cube(f"st{sd}",(.34,.34,6.3),mSTL,CAR,(sd*2.34,.55,2.55),.05); cube(f"jm{sd}",(.22,.14,5.1),mSIL,CAR,(sd*2.05,-1.42,2.6),.05)
    cube(f"rg{sd}",(1.1,.3,.5),mDRK,CAR,(sd*2.75,.50,5.75),.05); lathe(f"rl{sd}",[(0,-.14),(.24,-.14),(.27,-.1),(.27,.1),(.24,.14),(0,.14)],mINK,CAR,(sd*(RX-.45),-.02,5.75),(math.pi/2,0,0),32)
pn=cube("pan",(.06,.7,1.5),mINK,CAR,(1.99,-.55,2.3),.02)
for i in range(6): lathe(f"bt{i}",[(0,-.03),(.085,-.03),(.085,.03),(0,.03)],mLIT if i!=2 else mGLOW,CAR,(1.94,-.70+.30*(i%2),2.75-.33*(i//2)),(0,math.pi/2,0),20)
cube("bmT",(8.0,.42,.42),mSTL,CAR,(0,.62,6.0),.05); cube("bmB",(8.4,.42,.42),mSTL,CAR,(0,.70,-.52),.05); cube("ht",(2.7,.8,.26),mSTL,CAR,(0,0,5.68),.05)
# broken ropes
HX=[-1.05+.30*i for i in range(8)]; BRK=[]
for i,x in enumerate(HX):
    L=2.6+.55*((i*5)%7)/1.2; A=.42; kz=1.9; ph=i*1.3; o=rope(f"br{i}",mROP,CAR,(x,0,5.75),L,46,fray=.9); v0=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get("co",v0); v0=v0.reshape(-1,3); o.shape_key_add(name="Basis"); K=[]
    am=A*(np.maximum(v0[:,2],0)/L)**1.3*(.8+.5*((i*3)%5)/4)
    for q,(fx,fy) in enumerate(((np.sin,0),(np.cos,0),(np.sin,1),(np.cos,1))):
        v=v0.copy(); w=am*fx(kz*v0[:,2]+ph) - (am*fx(ph) if 0 else 0); v[:,1 if fy else 0]+=w*(.8 if fy else 1); k=o.shape_key_add(name=f"k{q}"); k.slider_min=-1; k.data.foreach_set("co",v.ravel()); K.append(k)
    v=v0.copy(); v[:,0]+=(x*.33)*(np.maximum(v0[:,2],0)/2.5)**1.5; k=o.shape_key_add(name="sp"); k.data.foreach_set("co",v.ravel()); k.value=1; BRK.append((o,K,i))
OKR=[rope(f"ok{i}",mRED if i==3 else mROP,CAR,(x,0,5.7),15,110) for i,x in enumerate(HX)]
for i,x in enumerate(HX): lathe(f"sk{i}",[(0,-.05),(.13,-.05),(.13,.3),(.10,.38),(0,.38)],mCHR,CAR,(x,0,5.8),n=20)
# passenger
DL=empty("dl",(0,-.25,0),CAR)
lathe("bod",[(0,1.42),(.40,1.42),(.47,1.52),(.47,1.75),(.44,2.2),(.46,2.45),(.36,2.68),(.17,2.76),(.15,2.9),(0,2.9)],mRED,DL,n=40).scale=(1,.72,1)
HDD=empty("hdd",(0,0,3.18),DL); ellps("face",(.43,.42,.47),mSKN,HDD,(0,0,.05)); ellps("hair",(.475,.45,.44),mINK,HDD,(0,.10,.19)); 
for sd in (-1,1): ellps(f"eye{sd}",(.060,.04,.085),mINK,HDD,(sd*.155,-.385,.04)); ellps(f"brw{sd}",(.09,.03,.022),mINK,HDD,(sd*.16,-.385,.20),(0,sd*.25,0))
MOU=ellps("mou",(.085,.04,.10),mINK,HDD,(0,-.385,-.18)); SMI=tubeo("smi",crv([(-.12,-.375,-.13),(0,-.415,-.20),(.12,-.375,-.13)]),.022,mINK,HDD)
ARM=[];LEG=[]
for sd in (-1,1):
    a=empty(f"arm{sd}",(sd*.42,0,2.50),DL); tubeo(f"am{sd}",crv([(0,0,0),(sd*.10,-.02,-.5),(sd*.10,-.10,-.92)]),[.165]*10+[.15]*5,mRED,a); ellps(f"hn{sd}",(.14,.12,.17),mSKN,a,(sd*.10,-.11,-1.04)); ARM.append((a,sd))
    l=empty(f"leg{sd}",(sd*.21,0,1.50),DL); tubeo(f"lg{sd}",[(0,0,.05),(sd*.02,0,-.6),(sd*.03,.02,-1.28)],[.215,.195,.165],mINK,l,n=16); ellps(f"sh{sd}",(.17,.30,.13),mWHT,l,(sd*.03,-.10,-1.36)); LEG.append((l,sd))
PH=empty("ph",(0,0,0),CAR); cube("phb",(.36,.05,.68),mINK,PH,(0,0,0),.03); cube("phs",(.31,.01,.60),mLIT,PH,(0,-.03,0),0)
CUP=empty("cup",(0,0,0),CAR); lathe("cp",[(0,-.3),(.17,-.3),(.24,.27),(.27,.29),(.27,.34),(.1,.38),(0,.38)],mWHT,CUP,n=32); lathe("cpb",[(.198,-.14),(.232,.12)],mRED,CUP,n=32).scale=(1.03,1.03,1)
# ---------- wedge brake ----------
T12=.21; HOU=[]; WDG=[]
for s in (-1,1):
    cube(f"hp{s}",(2.7,.14,2.7),mSTL,CAR,(s*RX,.50,-1.75),.04)
    for d in (-1,1):
        ix=lambda z:.52+(-.8-z)*T12
        prism(f"hs{s}{d}",[(s*RX+d*x,z) for x,z in ((ix(-3.05),-3.05),(1.28,-3.05),(1.28,-.42),(ix(-.42),-.42))],-.40,.44,mSTL,CAR)
        for z in (-2.7,-.8): lathe(f"bl{s}{d}{z}",[(0,-.07),(.10,-.07),(.12,-.05),(.12,.0),(0,.0)],mCHR,CAR,(s*RX+d*1.08,-.40,z),(-math.pi/2,0,0),6)
        w=empty(f"wd{s}{d}",(0,0,0),CAR); prism(f"wg{s}{d}",[(s*RX+d*x,z) for x,z in ((.17,-2.3),(.835,-2.3),(.52,-.8),(.17,-.8))],-.36,.36,mRED,w,bev=.03); WDG.append((w,d))
        for q in range(6): cube(f"tt{s}{d}{q}",(.035,.74,.09),mINK,w,(s*RX+d*.185,0,-2.12+.22*q),0)
BAR=empty("bar",(0,0,0),CAR); tubeo("br_",[(GX,GY,-2.55),(3.7,GY,-2.55)],.10,mSIL,BAR)
for s in (-1,1):
    for d in (-1,1): tubeo(f"pn{s}{d}",[(s*RX+d*.42,GY,-2.55),(s*RX+d*.42,-.1,-2.55),(s*RX+d*.42,0,-2.35)],.07,mSIL,BAR)
lathe("col",[(.13,-.34),(.26,-.34),(.29,-.3),(.29,.3),(.26,.34),(.13,.34)],mRED,BAR,(GX,GY,-2.55),n=32)
# governor rope: moves in its own frame
GR=empty("gr",(GX,GY,0)); go=rope("gro",mROP,GR,(0,0,-34),51,330,R=.075,r=.038); MK=merge("gmk",[lathe("m",[(.12,-.12),(.135,-.12),(.135,.12),(.12,.12)],mRED,None,(0,0,-33+1.5*i),n=16) for i in range(33)],GR)
# ---------- governor ----------
GV=empty("gv",(GX+1.9,GY,GZ)); GW=empty("gw",(0,0,0),GV); FR=(math.pi/2,0,0)
lathe("rim",[(1.50,-.24),(1.98,-.24),(2.02,-.20),(1.98,-.14),(1.84,-.05),(1.84,.05),(1.98,.14),(2.02,.20),(1.98,.24),(1.50,.24),(1.46,.2),(1.46,-.2),(1.50,-.24)],mCHR,GW,rot=FR,n=96); lathe("rimr",[(1.52,.245),(1.64,.245),(1.64,.27),(1.52,.27),(1.52,.245)],mRED,GW,rot=FR,n=96)
for i in range(5): a=2*math.pi*i/5+.3; tubeo(f"sp{i}",[(.3*math.cos(a),.05,.3*math.sin(a)),(1.52*math.cos(a),.05,1.52*math.sin(a))],[.13,.09],mSTL,GW)
lathe("hub",[(0,-.4),(.38,-.4),(.42,-.36),(.42,.30),(.36,.36),(0,.36)],mSTL,GW,rot=FR,n=48); lathe("hubr",[(0,.36),(.2,.36),(.2,.62),(.16,.66),(0,.66)],mCHR,GW,rot=FR,n=32)
FW=[]
for k in (0,1):
    pv=Vector((.98*math.cos(math.pi*k+.15),-.52,.98*math.sin(math.pi*k+.15))); e=empty(f"fw{k}",pv,GW); pts=[]
    for i in range(25): a=math.pi*k+.02+2.25*i/24; pts.append((1.30*math.cos(a)-pv.x,1.30*math.sin(a)-pv.z))
    for i in range(24,-1,-1): a=math.pi*k+.02+2.25*i/24; q=.74-.12*math.sin(math.pi*i/24); pts.append((q*math.cos(a)-pv.x,q*math.sin(a)-pv.z))
    o=prism(f"fwo{k}",pts,-.17,.17,mRED,e,bev=.04); lathe(f"fwp{k}",[(0,-.25),(.13,-.25),(.13,.26),(.09,.30),(0,.30)],mCHR,GW,pv,FR,24)
    for a in (.8,1.4,2.0): a+=math.pi*k; lathe(f"fb{k}{a:.1f}",[(0,.15),(.09,.15),(.09,.22),(.06,.24),(0,.24)],mINK,e,(1.03*math.cos(a)-pv.x,0,1.03*math.sin(a)-pv.z),FR,20)
    FW.append(e)
for s in (-1,1): tubeo(f"lg_{s}",[(0,.42,0),(s*.9,.55,-1.9),(s*1.25,.55,-2.75)],[.2,.17,.17],mINK,GV); 
cube("base",(5.2,1.6,.3),mINK,GV,(.35,.3,-2.85),.06); cube("baser",(5.24,.06,.08),mRED,GV,(.35,-.51,-2.85),.02)
rrp=rope("rrp",mROP,GV,(1.9,0,-9),9,60,R=.075,r=.038); B=strands(5.97,60,R=.075,r=.038)
v=[]; [v.append(((1.9+x)*math.cos(math.pi*z/5.97),y,(1.9+x)*math.sin(math.pi*z/5.97))) for x,y,z in B.v]; me=bpy.data.meshes.new("arc"); me.from_pydata(v,[],B.f); me.materials.append(mROP); smooth(obj("arc",me,None,GV))
JZ=-1.75; JAW=[]
cube("jbr",(1.9,.22,.34),mDRK,GV,(-1.9,.42,JZ),.05); tubeo("jpt",[(-1.0,.45,JZ),(-.9,.5,-2.7)],.12,mINK,GV)
for d in (-1,1): e=empty(f"jw{d}",(-1.9,0,JZ),GV); cube(f"jb{d}",(.46,.62,.78),mRED,e,(d*.23,0,0),.06); [cube(f"jt{d}{q}",(.05,.5,.07),mINK,e,(d*.0,0,-.27+.18*q),0) for q in range(4)]; tubeo(f"ja{d}",[(d*.46,0,0),(d*.80,0,0)],.09,mCHR,e); JAW.append((e,d))
LV=empty("lv",(-2.75,-.52,-.55),GV); tubeo("lvo",[(0,0,.85),(0,0,-1.2)],[.10,.08],mSIL,LV); sphere("lvs",.17,mRED,LV,(0,0,.85),24); sphere("lvc",.14,mCHR,LV,(0,0,0),24); tubeo("lvp",[(0,.05,0),(0,.95,0)],.07,mDRK,LV); cube("lvb",(1.0,.16,.2),mDRK,GV,(-2.35,.42,-.55),.03)
# ---------- door + wedge ----------
DR=empty("dr",(DW,0,0)); cube("fl_",(30,14,.4),mFLO,DR,(0,3,-.2),0); DO=empty("do",(0,0,0),DR)
prism("dw",[(0,.02),(3.4,.02),(3.4,1.10),(3.25,1.16),(0,.10)],-.62,.62,mRED,DR,bev=.05); WD=col.objects["dw"]
for i in range(5): cube(f"gv{i}",(.09,1.1,.05),mINK,DR,(1.75+.32*i,0,.60+.32*.327*i+.03),0,(0,-.317,0))
cube("dor",(.46,4.6,9),mDOOR,DO,(-.23,1.35,4.93),.05); cube("dop",(.06,3.4,2.6),mWAL,DO,(.02,1.35,2.6),.03); cube("dop2",(.06,3.4,3.4),mWAL,DO,(.02,1.35,6.3),.03); lathe("knb",[(0,0),(.12,0),(.12,.35),(.30,.42),(.34,.55),(.28,.70),(0,.74)],mCHR,DO,(0,-.55,4.45),(0,math.pi/2,0),40); cube("dre",(.48,.05,9),mSIL,DO,(-.23,-.97,4.93),.01)
ARW=[]
for i in range(3): e=empty(f"aw{i}",(0,-1.2,2.6+1.1*(i-1)),DR); prism(f"ar{i}",[(-1.5,-.16),(-.6,-.16),(-.6,-.42),(0,0),(-.6,.42),(-.6,.16),(-1.5,.16)],-.12,.12,mRED,e,bev=.04); ARW.append(e)
RNG=[torus(f"rn{i}",1,.035,mRED,DR,(1.0,-.75,.38),(math.pi/2,0,0),64) for i in range(3)]
# sparks
SPK=[]; rs=random.Random(6)
for i in range(64):
    s=-1 if i%2 else 1; d=-1 if (i//2)%2 else 1; e=lathe(f"spk{i}",[(0,0),(.022,.12),(.010,.5),(0,.62)],mSPK,None,n=6); e.rotation_mode="QUATERNION"; SPK.append((e,s,d,rs.uniform(19.35,20.75),Vector((d*rs.uniform(.3,2.0),rs.uniform(-2.4,-.5),rs.uniform(3.,7.))),rs.uniform(-2.2,-.9)))
# words + labels
W=[]
def fw(name,s,h,m,loc,a,b,**k): e=text(name,s,h,m,None,loc,**k); W.append((e,a,b)); return e
def lab(name,s,loc,a,b,to,m,h=.2):
    e=text(name,s,h,m,None,loc,depth=.03); W.append((e,a,b)); d=Vector(to)-Vector(loc); p0=Vector((0,0,-h*.9 if d.z<0 else h*.9)); v=d-p0; o=lathe("ln"+name,[(0,0),(.018,0),(.018,v.length),(0,v.length)],m,e,p0,n=10); o.rotation_mode="QUATERNION"; o.rotation_quaternion=v.to_track_quat("Z","Y"); sphere("dt"+name,.06,mRED,e,v+p0,16)
lab("lp","PEMBERAT",(-2.5,-1.7,19.7),9.0,11.3,(-2.6,-1.3,18.1),mWHT,.27); lab("lt","TALI PENGAMAN",(-3.05,-1.9,13.15),11.75,13.5,(-4.55,-.75,14.0),mWHT,.27)
lab("lr","TUAS REM",(-2.35,-1.9,-4.0),16.35,18.2,(-2.0,-.70,-2.5),mWHT,.27); lab("lb","BAJI",(-2.35,-1.9,-3.9),18.4,20.9,(-2.55,-.45,-2.1),mWHT,.27); lab("ll","REL",(-3.85,-1.9,.75),19.45,20.9,(-3.05,-.35,.1),mWHT,.27)
fw("t48","4-8 TALI",.80,mWHT,(0,-3.4,-1.45),30.55,32.85,depth=.16)
exec(open(P+"world.py").read())
BG=[(0,"#A8141F","#0A0608"),(4.2,"#A8141F","#0A0608"),(5.0,"#7A0F19","#080507"),(13.6,"#7A0F19","#080507"),(14.4,"#6A0E18","#080507"),(20.7,"#6A0E18","#080507"),(21.35,"#FFFFFF","#C4C7CF"),(24.85,"#FFFFFF","#C4C7CF"),(25.6,"#A8141F","#0A0608"),(TOTAL,"#A8141F","#0A0608")]
for t,a,b in BG:
    for n,c in ((CA,a),(CB,b)): n.outputs[0].default_value=(*lin(c),1); n.outputs[0].keyframe_insert("default_value",frame=t*FPS)
def light(n,typ,loc,e,size,c=(1,1,1)):
    d=bpy.data.lights.new(n,typ); d.energy=e; d.color=c; d.angle=size; o=bpy.data.objects.new(n,d); col.objects.link(o); o.location=loc; o.rotation_euler=(-Vector(loc)).to_track_quat("-Z","Y").to_euler(); return o
light("key","SUN",(-4,-9,7),1.8,math.radians(6)).data.use_shadow=True; light("rim","SUN",(6,8,5),1.9,.1,(1,.72,.72)).data.use_shadow=False; light("fill","SUN",(7,-6,1),.6,.1).data.use_shadow=False
g_=lambda x,y,z:(-3.05+x,y,16.1+z); d_=lambda x,y,z:(DW+x,y,z)
CAM=[(0,(1.4,-14.6,6.0),(0,0,3.75),40),(1.6,(.2,-14.0,4.8),(0,0,3.6),40),(3.0,(-1.0,-13.2,3.6),(0,0,3.3),40),(4.1,(-1.2,-12.6,3.6),(0,0,3.5),40),
(5.1,g_(2.6,-13.4,.6),g_(.1,0,.1),40),(7.4,g_(1.2,-13.4,.2),g_(.35,0,.1),40),(9.4,g_(.2,-12.8,.5),g_(.45,0,.3),40),(11.6,g_(-.2,-12.8,.2),g_(.4,0,0),40),(13.4,g_(-.8,-11.6,-1.0),g_(0,0,-.8),40),
(14.5,(-1.6,-12.2,-.8),(-3.0,0,-1.5),40),(16.4,(-2.3,-11.0,-1.2),(-3.05,0,-1.7),40),(19.0,(-3.4,-9.8,-1.6),(-3.0,0,-1.75),40),(20.6,(-4.0,-10.4,-1.2),(-3.0,0,-1.55),40),
(21.6,d_(6.4,-10.8,2.6),d_(1.0,0,1.9),40),(23.2,d_(5.4,-10.2,2.1),d_(1.0,0,1.7),40),(24.7,d_(4.4,-9.6,1.7),d_(1.0,0,1.5),40),
(25.9,(1.8,-17.2,3.2),(0,0,2.5),40),(28.0,(.4,-17.2,3.6),(0,0,2.5),40),(29.6,(-1.0,-17.6,4.6),(0,0,3.2),40),(32.6,(-.4,-18.4,5.6),(0,0,3.7),40),(TOTAL,(1.4,-14.6,6.0),(0,0,3.75),40)]
exec(open(P+"camk.py").read())
kf=lambda o,p,f:o.keyframe_insert(p,frame=f)
def show(o,s,f): s=max(s,1e-4); o.scale=(s,s,s); kf(o,"scale",f)
# ---------- motion ----------
V0=11.; TC=19.35       # wedge contact
def vel(t):
    if t<4.0: return V0
    if t<5.0: return V0*(1-ss((t-4.0)/.9))
    if t<14.5: return 0
    if t<TC: return .8/(TC-14.5)*1.0
    if t<20.7: return .165+7.5*ss((t-TC)/.12)*(1-ss((t-TC-.15)/1.1))
    if t<TOTAL-.55: return 0
    return V0*ss((t-TOTAL+.55)/.55)
S=[0.]
for i in range(1,NF*4+8): S.append(S[-1]+vel(i/120)/120)
def sc_(t): return S[int(clamp(t*120,0,len(S)-1))]
endoff=(0-sc_(TOTAL))%3
def scr(t):
    s=sc_(t)
    if t<23: return s-30
    return s-sc_(23)+((-30-(sc_(TOTAL)-sc_(23)))%3)-30
def spin(t):   # wheel speed rad/s
    if t<4.0 or t>13.6: return 0
    return (1.7+7.5*ss((t-7.9)/2.6))*(1-ss((t-12.0)/.35))
ANG=[0.]
for i in range(1,NF+3): ANG.append(ANG[-1]+spin((i-.5)/FPS)/FPS)
TJ=12.0
def lift(t): return 0 if t<14.5 else min(.8,sc_(t)-sc_(14.5)) if t<23 else .8*(1-ss((t-TOTAL+.6)/.3))
rf=random.Random(9)
for f in range(-1,NF+1):
    t=f/FPS; c,g,ln=camk(t); 
    if TC<t<20.6: k=.05*math.exp(-3*(t-TC)); c=c+Vector((k*math.sin(t*70),0,k*math.cos(t*83)))
    cam.location=c; cam.rotation_quaternion=(g-c).to_track_quat("-Z","Y"); cd.lens=ln.x; kf(cam,"location",f); kf(cam,"rotation_quaternion",f); cd.keyframe_insert("lens",frame=f)
    SCR.location=(0,0,scr(t)); kf(SCR,"location",f)
    a=ANG[max(0,min(f,NF))]; GW.rotation_euler=(0,-a,0); kf(GW,"rotation_euler",f)
    z=-(1.9*a)%1.5 if 4.<t<13.7 else (scr(t)%1.5); GR.location=(GX,GY,z); kf(GR,"location",f)
    o_=ss((t-9.25)/2.0)*(1-.0*ss((t-12)/1)); w=math.radians(4+34*o_)+(.02*math.sin(t*37)*o_ if t<12.3 else 0)
    for e in FW: e.rotation_euler=(0,w,0); kf(e,"rotation_euler",f)
    j=ss((t-TJ+.14)/.16)*(1-ss((t-24)/.5)); 
    for e,d in JAW: e.location=(-1.9+d*(.50-.39*j),0,JZ); kf(e,"location",f)
    LV.rotation_euler=(0,.38*ss((t-TJ+.35)/.25)*(1-ss((t-24)/.5)),0); kf(LV,"rotation_euler",f)
    q=lift(t); BAR.location=(0,0,q-.8); kf(BAR,"location",f)
    for e,d in WDG: e.location=(d*(.8-q)*T12,0,q-.8); kf(e,"location",f)
    # car shake when braking
    k=(.05*math.exp(-2.5*max(0,t-TC)) if TC<t<21 else 0)+(.035 if t<4.5 else .035*ss((t-TOTAL+.5)/.5)); CAR.location=(k*math.sin(t*41),0,k*math.sin(t*53+1)*.7); kf(CAR,"location",f)
    # ropes
    b=1-ss((t-6)/.3) if t<20 else ss((t-TOTAL+.42)/.36)
    for o,K,i in BRK:
        w=9.+.6*(i%4); w=2*math.pi*round(w*TOTAL/6.2832)/TOTAL; al=w*t+i
        for k_,val in zip(K,(math.cos(al),-math.sin(al),.7*math.sin(al*1.0+1),.7*math.cos(al+1))): k_.value=val; k_.keyframe_insert("value",frame=f)
        o.scale=(1,1,max(1e-3,b)); kf(o,"scale",f)
    for i,o in enumerate(OKR):
        dn=ss((t-30.15-.10*i)/.45); up=ss((t-32.85-.04*abs(i-3))/.5) if i!=3 else ss((t-TOTAL+.6)/.35); o.location=(HX[i],0,5.7+26*(1-dn)+26*up); kf(o,"location",f)
    for i,o in enumerate(RED_): u=ss((t-28.0)/.9)*(1-ss((t-30.0)/.35)); o.scale=(1 if u>0 else 1e-4,1 if u>0 else 1e-4,max(1e-4,24*u)); kf(o,"scale",f)
    # passenger: floats in free fall, stands after the stop
    fl=1-ss((t-19.45)/.3) if t<21 else (0 if t<TOTAL-.5 else ss((t-TOTAL+.5)/.5)); ph=2*math.pi*t/TOTAL
    DL.location=(.10*math.sin(ph*9)*fl,-.25,fl*(.62+.16*math.sin(ph*11))); DL.rotation_euler=(-.10*fl,fl*(.13*math.sin(ph*10+.6)),fl*.25*math.sin(ph*6)+(1-fl)*0); kf(DL,"location",f); kf(DL,"rotation_euler",f)
    cheer=ss((t-26.0)/.5)*(1-ss((t-29.2)/.6))
    for e,sd in ARM: e.rotation_euler=(-.15*fl,-sd*(fl*(2.25+.45*math.sin(ph*24+sd))+(1-fl)*(.12+.02*math.sin(t*2)+(cheer*2.2 if sd>0 else 0)+(.25*math.sin(t*9)*cheer if sd>0 else 0))),0); kf(e,"rotation_euler",f)
    for e,sd in LEG: e.rotation_euler=(fl*(.35*math.sin(ph*20+sd*1.4)),-sd*(.05+.28*fl),0); kf(e,"rotation_euler",f)
    HDD.rotation_euler=(.12*fl*math.sin(ph*14)+(1-fl)*-.05,.08*math.sin(ph*13)*fl,(1-fl)*.25*math.sin(t*1.1)); kf(HDD,"rotation_euler",f)
    show(MOU,fl,f); show(SMI,1-fl,f)
    PH.location=Vector((1.25+.08*math.sin(ph*8),-.7,2.9+.35*math.sin(ph*7+1))).lerp(Vector((1.35,-.7,.06)),1-fl); PH.rotation_euler=(.4*fl*math.sin(ph*9)-(1-fl)*1.55,.5*fl+.4*fl*math.sin(ph*7),.3*fl); CUP.location=Vector((-1.35+.07*math.sin(ph*9),-.6,2.2+.3*math.sin(ph*8))).lerp(Vector((-1.5,-.5,.34)),1-fl); CUP.rotation_euler=(.5*fl*math.sin(ph*6),.5*fl,0)
    for e in (PH,CUP): kf(e,"location",f); kf(e,"rotation_euler",f)
    # door
    p1,p2=22.95,23.95; x=-2.6+3.55*ss((t-21.75)/.75)**1.4 if t<22.5 else .95+.10*ss((t-p1)/.14)+.09*ss((t-p2)/.14); x+=.04*math.sin(t*60)*(math.exp(-9*(t-22.5)) if t>22.5 else 0); DO.location=(x,0,0); kf(DO,"location",f)
    pu=.35*(math.sin(math.pi*clamp((t-p1+.25)/.5))+math.sin(math.pi*clamp((t-p2+.25)/.5)))
    for i,e in enumerate(ARW): e.location=(x-.65+pu*.7-.12*math.sin(t*5+i),-1.35,2.6+1.15*(i-1)); kf(e,"location",f); show(e,pop(t,22.55+.08*i,24.9)*(1+.35*pu),f)
    for i,o in enumerate(RNG):
        s=0
        for p0 in (22.5,p1+.06,p2+.06): u=(t-p0-.07*i)/.55; s=(.25+1.5*eout(u)) if 0<u<1 else s; al=1-u if 0<u<1 else 0
        o.scale=(s or 1e-4,s or 1e-4,(s or 1e-4)); kf(o,"scale",f)
    kz=1+.0; WD.scale=(1,1+.05*ss((t-p1)/.14)+.05*ss((t-p2)/.14),1-.02*ss((t-p1)/.14)-.02*ss((t-p2)/.14)); kf(WD,"scale",f)
    for e,s,d,t0,v,z in SPK:
        u=t-t0; 
        if 0<=u<.42: vv=v+Vector((0,0,-14*u)); e.location=Vector((s*RX+d*.2,-.3,z))+v*u+Vector((0,0,-7*u*u)); e.rotation_quaternion=vv.to_track_quat("Z","Y"); kk=(1-u/.42)
        else: e.location=(s*RX,2,z); kk=0
        kf(e,"location",f); kf(e,"rotation_quaternion",f); show(e,kk*1.3,f)
    for o,a_,b_ in W: show(o,pop(t,a_,b_),f)
for a in list(bpy.data.actions):
    for fc in a.fcurves:
        for k in fc.keyframe_points: k.interpolation="LINEAR"
def hide(o,rngs):
    for t in [-1]+[x for r in rngs for x in r]:
        h=not any(a<=t<b for a,b in rngs)
        for q in [o]+list(o.children_recursive): q.hide_render=h; q.keyframe_insert("hide_render",frame=round(t*FPS) if t>=0 else -1)
hide(GV,[(4.0,14.6)]); hide(DR,[(20.7,25.7)]); hide(CAR,[(-2,5.2),(13.5,21.7),(24.7,99)]); 
for o in RED_: hide(o,[(27.9,30.5)])
for e,*_ in SPK: hide(e,[(19.3,21.3)])
sun=col.objects["key"]
e=sc.eevee; sc.render.engine="BLENDER_EEVEE"; sc.render.resolution_x,sc.render.resolution_y=1080,1920; sc.render.fps=FPS; sc.frame_start,sc.frame_end=0,NF-1
e.taa_render_samples=11; e.use_gtao=False; e.use_soft_shadows=True; e.shadow_cascade_size="2048"; e.use_motion_blur=True; e.motion_blur_shutter=.5; e.motion_blur_steps=1; e.motion_blur_max=40; e.use_bloom=True; e.bloom_intensity=.045; e.bloom_threshold=.95; e.bloom_radius=5.5
sc.view_settings.view_transform="Standard"; sc.render.image_settings.file_format="JPEG"; sc.render.image_settings.quality=96; sc.render.use_persistent_data=True
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=P+"film.blend"); print("SAVED",len(bpy.data.objects))
