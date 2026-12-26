exec(open("/home/claude/tepuk/base.py").read())
from scent import BX,CX,DX,CLA,pos as SPOS,N as SN
eout=lambda x:1-(1-clamp(x))**3
mPOR=mat("por","#A8704F",.55,0,.06,.02); mBLK=mat("mblk","#141116",.26,0,.7,.03); mBLK2=mat("mblk2","#2A2329",.45,0,.2,.03); mBND=mat("bnd","#F4F2F0",.35,0,.3,.12); mBNR=mat("bnr","#FF2434",.3,0,.5,.8); mEYE=mat("meye","#5A0710",.12,0,1.,.18)
mGLD=glass("glassD","#B8C2CE","#FFFFFF",.05,.85,2.3,.04,.55); mGLW=glass("glassW","#C9D2DC","#59606E",.06,.62,2.6,.03,.05)
mWNG=glass("wng","#D5DAE4","#FFFFFF",.55,.9,1.5,.1,.75); mWNG.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value=0
mSCN=mat("scent","#FF1F30",.35,0,.3,1.1); mSCN.shadow_method="NONE"; mHEAD=glass("hglass","#5A4A55","#FFFFFF",.10,.92,2.0,.06,.45)
# ---------- mosquito ----------
def quat_z(d): return Vector(d).to_track_quat("Z","Y").to_matrix()
class MB_:
    def __init__(s): s.v=[]; s.f=[]; s.m=[]
    def add(s,vs,fs,mi): n=len(s.v); s.v+=[tuple(x) for x in vs]; s.f+=[tuple(i+n for i in q) for q in fs]; s.m+=[mi]*len(fs)
    def tube(s,pts,rad,mi,n=12):
        pts=[Vector(p) for p in pts]; k=len(pts); vs=[]; T=[(pts[min(i+1,k-1)]-pts[max(i-1,0)]).normalized() for i in range(k)]; u=T[0].orthogonal().normalized()
        for i in range(k):
            u=(u-T[i]*u.dot(T[i])).normalized(); w=T[i].cross(u); r=rad[i] if hasattr(rad,"__len__") else rad
            vs+=[pts[i]+(u*math.cos(2*math.pi*j/n)+w*math.sin(2*math.pi*j/n))*r for j in range(n)]
        fs=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(k-1) for j in range(n)]; fs+=[tuple(range(n))[::-1],tuple(range((k-1)*n,k*n))]
        if callable(mi):
            b=len(s.v); s.v+=[tuple(x) for x in vs]; s.f+=[tuple(i+b for i in q) for q in fs]; s.m+=[mi(i/(k-1)) for i in range(k-1) for j in range(n)]+[mi(0),mi(1)]
        else: s.add(vs,fs,mi)
    def ell(s,c,r,mi,n=24,tilt=0):
        vs=[]; h=n//2
        for i in range(h+1):
            a=math.pi*i/h
            for j in range(n): b=2*math.pi*j/n; q=Vector((r[0]*math.sin(a)*math.cos(b),r[1]*math.sin(a)*math.sin(b),r[2]*math.cos(a))); q.rotate(Euler((0,tilt,0))); vs.append(q+Vector(c))
        s.add(vs,[(i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n) for i in range(h) for j in range(n)],mi)
def crv(K,n=14):
    K=[Vector(k) for k in K]; o=[]; m=len(K)-1
    for i in range(n+1):
        x=i/n*m; j=min(int(x),m-1); f=x-j; a,b,c,d=K[max(j-1,0)],K[j],K[j+1],K[min(j+2,m)]; o.append(.5*((2*b)+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f**3))
    return o
def build(hi=True):
    B=MB_(); r_=random.Random(2); n=20 if hi else 10
    B.ell((0,0,.02),(.40,.31,.36),0,28 if hi else 14,-.25); B.ell((.47,0,-.08),(.17,.17,.17),0,n)
    for y in (-1,1):
        B.ell((.52,y*.105,-.06),(.135,.105,.155),3,n)
        B.tube(crv([(.60,y*.05,.02),(.80,y*.12,.16),(1.05,y*.20,.16),(1.28,y*.27,.06)]),[.022]*3+[.010]*12,0,8)
        if hi:
            for i in range(9):
                p=crv([(.60,y*.05,.02),(.80,y*.12,.16),(1.05,y*.20,.16),(1.28,y*.27,.06)],9)[i+1]
                for a in range(5): d=Vector((.10,.13*math.cos(a*1.257),.13*math.sin(a*1.257))); B.tube([p,p+d],[.005,.002],1,4)
        B.tube([(.60,y*.04,-.12),(.78,y*.06,-.22)],[.022,.018],lambda u:2 if u>.6 else 0,8)
        B.tube(crv([(.18,y*.13,.30),(.02,y*.17,.345),(-.18,y*.13,.33)],8),[.004]+[.022]*7+[.004],2,6)
    B.tube(crv([(.58,0,-.14),(.80,0,-.38),(1.00,0,-.72)]),[.030]*10+[.026,.022,.016,.010,.004],lambda u:2 if .45<u<.55 else 0,8)
    ab=crv([(-.28,0,.0),(-.75,0,-.06),(-1.25,0,-.26),(-1.72,0,-.58)],48); B.tube(ab,[(.10+.15*math.sin(math.pi*min(1,(i/48)*1.05+.10))**.8)*(1-.45*(i/48)**3) if i<48 else .03 for i in range(49)],lambda u:2 if (u*7)%1<.24 and u>.05 else 0,n)
    for y in (-1,1):
        for x,K in ((.18,[(.0,.12,-.22),(.28,.42,-.05),(.55,.72,-.75),(.75,.80,-1.25),(1.0,.84,-1.35)]),(.0,[(.0,.13,-.24),(-.02,.55,.02),(-.05,.95,-.85),(.0,1.08,-1.4),(.14,1.14,-1.52)]),(-.18,[(.0,.12,-.22),(-.38,.42,.10),(-.85,.66,-.55),(-1.35,.78,-.25),(-1.75,.84,.25)])):
            p=crv([(x+a,y*b,c) for a,b,c in K],30); B.tube(p,[.045-.028*min(1,i/22) for i in range(31)],lambda u:2 if (.27<u<.32 or (u>.55 and (u*14)%1<.38)) else 0,8)
    if hi:
        for i in range(420):
            a,b=r_.uniform(0,6.28),r_.uniform(.1,1.9); d=Vector((math.sin(b)*math.cos(a),math.sin(b)*math.sin(a),math.cos(b))); p=Vector((.40*d.x,.31*d.y,.36*d.z)); p.rotate(Euler((0,-.25,0))); p.z+=.02; e=(d+Vector((-.5,0,.1))).normalized(); B.tube([p*.98,p+e*r_.uniform(.05,.10)],[.006,.001],1 if i%6 else 2,3)
    me=bpy.data.meshes.new("mosq"); me.from_pydata(B.v,[],B.f)
    for m in (mBLK,mBLK2,mBND,mEYE): me.materials.append(m)
    me.polygons.foreach_set("material_index",B.m); me.polygons.foreach_set("use_smooth",[True]*len(B.f)); me.update(); return me
def wingm():
    out=[]; L=1.55; n=26
    for i in range(n+1): u=i/n; out.append((-.10*u*u-.02+.10*math.sin(math.pi*u),L*u))
    lo=[(-.04-.42*math.sin(math.pi*u**.75)**.8*(.55+.45*u) if 0<u<1 else (-.03 if u==0 else -.12),L*u) for u in [i/n for i in range(n+1)]]
    B=MB_(); vs=[(x,y,0) for x,y in out]+[(x,y,0) for x,y in lo]; B.add(vs,[(i,i+1,n+2+i,n+1+i) for i in range(n)],0)
    B.tube([(x,y,.0) for x,y in out],.011,1,5); B.tube([(x,y,.0) for x,y in lo],.006,1,5)
    for k in (.25,.5,.72): B.tube([((1-k)*out[i][0]+k*lo[i][0],out[i][1],0) for i in range(1,n,2)],.006,1,5)
    me=bpy.data.meshes.new("wing"); me.from_pydata(B.v,[],B.f); me.materials.append(mWNG); me.materials.append(mBLK2); me.polygons.foreach_set("material_index",B.m); me.update(); return me
MHI,MLO,MW=build(True),build(False),wingm(); MLR=MLO.copy(); MLR.materials[2]=mBNR; MHR=MHI.copy(); MHR.materials[2]=mBNR
MW2=MW.copy(); MW2.transform(Matrix.Scale(-1,4,(0,1,0)))
MOS=[]
def mosquito(name,me,parent=None,sc_=1.):
    r=empty(name,(0,0,0),parent); r.rotation_mode="QUATERNION"; r.scale=(sc_,)*3; b=obj(name+"b",me,None,r); w=[]
    for y,m in ((1,MW),(-1,MW2)): o=obj(name+"w",m,None,r,(.04,y*.16,.26)); w.append((o,y))
    MOS.append((r,w,random.random()*9)); return r
def look(yaw,pitch=0.,roll=0.): return Euler((roll,pitch,yaw)).to_quaternion()
# ---------- timeline ----------
T_CL=.36; T_CL2=26.35
# ---------- hands ----------
H=np.load(P+"hand.npz"); HM=bpy.data.meshes.new("hand"); HM.from_pydata(H["v"].tolist(),[],H["f"].tolist()); HM.update(); HANDS=[]
for tag,sx in (("L",1),("R",-1)):
    r=empty("H"+tag); r.rotation_mode="QUATERNION"; m=empty("Hm"+tag,(0,0,0),r); m.scale=(sx,1,1); smooth(obj("hand"+tag,HM,mPOR,m)); HANDS.append((r,-sx))
    lathe("cuf"+tag,[(1.02,-3.0),(1.16,-2.95),(1.18,-2.8),(1.18,-2.45),(1.12,-2.38),(1.03,-2.4)],mSIL,m); lathe("slv"+tag,[(1.10,-2.92),(1.36,-3.1),(1.45,-4.5),(1.6,-12)],mRED,m)
HERO=mosquito("hero",MHI,None,1.8)
# impact lines when the palms meet
GUST=[]
for i in range(18):
    a=2*math.pi*i/18; e=empty(f"gu{i}"); e.rotation_euler=(0,-a+math.pi/2,0); lathe(f"gl{i}",[(0,0),(.05,.35),(.03,1.2),(0,1.6)],mWG,e,n=10); GUST.append((e,a))
W=[]
def fw(name,s,h,m,loc,a,b,**k): e=text(name,s,h,m,None,loc,**k); W.append((e,a,b)); return e
fw("me","MELESET!",.62,mSIL,(0,-3.6,1.9),.62,3.35,depth=.18)
def lab(name,s,loc,a,b,to,m,h=.2):
    e=text(name,s,h,m,None,loc,depth=.03); W.append((e,a,b)); d=Vector(to)-Vector(loc); s_=1 if d.x>0 else -1; p0=Vector((0,0,-h*.9 if d.z<0 else h*.9)); v=d-p0; o=lathe("ln"+name,[(0,0),(.018,0),(.018,v.length),(0,v.length)],m,e,p0,n=10); o.rotation_mode="QUATERNION"; o.rotation_quaternion=v.to_track_quat("Z","Y"); sphere("dt"+name,.06,mRED,e,v+p0,16)
# ---------- shaker + jar ----------
SH=empty("sh",(BX,0,0)); JR=empty("jr",(0,0,0),SH)
lathe("bs",[(0,-1.3),(2.6,-1.3),(2.75,-1.2),(2.8,-1.0),(2.55,.15),(2.4,.3),(0,.3)],mINK,SH,n=96); lathe("bsr",[(2.74,-.86),(2.80,-.84),(2.76,-.62),(2.70,-.60)],mRED,SH,n=96); sphere("kn",.30,mRED,SH,(0,-2.62,-.38)); torus("knr",.36,.05,mCHR,SH,(0,-2.60,-.38),(math.pi/2-.2,0,0))
lathe("pl",[(0,.42),(2.25,.42),(2.35,.5),(2.35,.72),(2.25,.8),(0,.8)],mCHR,JR,n=96); lathe("plr",[(2.05,.8),(2.2,.8),(2.22,1.15),(2.12,1.2),(2.04,1.15)],mRED,JR,n=96)
lathe("jg",[(0,.86),(1.9,.86),(2.0,.96),(2.0,6.0),(1.85,6.35),(1.2,6.6),(1.2,6.9)],mGLW,JR,n=96); front(col.objects["jg"],-2.6)
lathe("jl",[(1.26,6.62),(1.34,6.66),(1.34,7.1),(1.26,7.16),(.5,7.2),(.42,7.4),(.42,13)],mSIL,JR,n=64); lathe("jlr",[(.48,7.5),(.52,7.5),(.52,7.75),(.48,7.75)],mRED,JR)
JM=mosquito("jm",MHI,JR,1.02)
fw("gc","GUNCANG!",.60,mRED,(BX,-3.8,.15),8.30,10.95,depth=.16)
SHK=[]
for i in range(6): sd=-1 if i<3 else 1; r=2.6+.42*(i%3); o=lathe(f"sk{i}",[(r-.05,-.03),(r+.05,-.03),(r+.05,.03),(r-.05,.03),(r-.05,-.03)],mRED,SH,(0,-.3,3.6),(math.pi/2,0,0),n=96); me=o.data; bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not(v.co.x*sd>0 and abs(math.atan2(v.co.y,abs(v.co.x)))<.42)],context="VERTS"); bm.to_mesh(me); bm.free(); SHK.append((o,i%3))
SHT=[(8.32,9.30),(9.50,10.62)]
def shake(t): return sum(ss((t-a)/.10)*(1-ss((t-b+.25)/.25)) for a,b in SHT)
lab("lb","BAU MANUSIA",(BX-1.75,-1.0,8.15),5.2,8.1,(BX-.55,-.45,7.62),mINK,.22)
# ---------- Y tube ----------
YT=empty("yt",(CX,0,5.0)); Y=np.load(P+"ytube.npz"); yo=pyd("yg",Y["v"],Y["f"],mGLW,YT); front(yo,-2.5)
ye=[Vector((-2.9,0,4.4)),Vector((2.9,0,4.4))]
for i,p in enumerate(ye): q=p.normalized().to_track_quat("Z","Y"); e=empty(f"ye{i}",p,YT); e.rotation_mode="QUATERNION"; e.rotation_quaternion=q; lathe(f"yr{i}",[(1.04,-.16),(1.18,-.16),(1.20,.10),(1.16,.18),(1.04,.18)],mRED if i==0 else mSIL,e,n=72)
lathe("ybt",[(1.04,-4.5),(1.2,-4.5),(1.22,-4.2),(1.17,-4.08),(1.04,-4.1)],mSIL,YT,n=72)
YH=empty("yh",(-3.62,.1,5.55),YT); YH.scale=(.30,)*3; YH.rotation_euler=(0,math.radians(146),0); hh=smooth(obj("yhand",HM,mPOR,YH,(0,0,-3.8))); hh.rotation_euler=(0,0,math.radians(180)); lathe("yhc",[(1.02,-6.9),(1.2,-6.85),(1.2,-6.2),(1.03,-6.15)],mSIL,YH,(0,0,0)); lathe("yhs",[(1.1,-6.8),(1.4,-7),(1.6,-14)],mRED,YH)
YHB=YH
def tag3(n,s,loc,a,b,m,h): fw(n,s,h,m,loc,a,b,depth=.05)
tag3("yl","BAU",(CX-2.35,-1.6,4.55),12.25,20.35,mRED,.36); tag3("yr","KOSONG",(CX+2.45,-1.6,4.55),12.5,20.35,mINK,.36)
fw("g1","BIASA",.62,mINK,(CX,-3.0,.5),14.2,17.25,depth=.12); fw("g2","DIGUNCANG",.62,mRED,(CX,-3.0,.5),17.55,20.4,depth=.12)
GR=[]; rg=random.Random(8)
SA=[0,0,0,1,0,0,0,0]; SB_=[1,0,1,0,0,1,0,1]
for i in range(8): GR.append((mosquito(f"ga{i}",MLO,YT,.40),13.55+.24*i,SA[i],rg.random()*6.28,2.05,17.2,i))
for i in range(8): GR.append((mosquito(f"gb{i}",MLR,YT,.40),17.0+.20*i,SB_[i],rg.random()*6.28,1.95,20.6,i))
def ypath(u,side,ph,i):      # u 0..1 stem bottom -> arm end (settling)
    sd=-1 if side==0 else 1; L=u*(4.3+4.45-.40*(i%4)-.12); d=Vector((sd*.5505,0,.8349)); a=Vector((0,0,-4.3+L)); b=d*(L-4.3); k=ss((L-3.5)/1.6); p=a.lerp(b,k); n=Vector((d.z,0,-d.x)) if k>.5 else Vector((1,0,0)); return p+n*(.40*math.sin(ph+u*7+i*2.1))+Vector((0,.42*math.cos(ph*2+u*5),0))
# ---------- head X-ray ----------
HD=empty("hd",(DX,0,4.6)); hs=sphere("hs",1,mHEAD,HD,seg=96); hs.scale=(2.35,2.0,2.2); bpy.context.view_layer.update(); hs.data.transform(Matrix.Diagonal((2.35,2.0,2.2,1))); hs.scale=(1,1,1); front(hs,-3.)
def eyeball(n,x):     # compound eye: a sphere set with small lenses
    B=MB_(); B.ell((0,0,0),(1.28,1.05,1.55),0,48); g=(1+5**.5)/2
    for i in range(620):
        z=1-2*(i+.5)/620; a=2*math.pi*i/g; r=math.sqrt(1-z*z); d=(r*math.cos(a)*1.28,r*math.sin(a)*1.05,z*1.55)
        if d[1]<.35: B.ell(d,(.088,.088,.088),1,8)
    me=bpy.data.meshes.new(n); me.from_pydata(B.v,[],B.f); me.materials.append(mINK); me.materials.append(mEYE); me.polygons.foreach_set("material_index",B.m); me.polygons.foreach_set("use_smooth",[True]*len(B.f)); return obj(n,me,None,HD,(x,-.15,.35))
eyeball("eL",-2.55); eyeball("eR",2.55)
for x in (-1,1):
    sphere(f"ped{x}",.42,mINK,HD,(x*.85,-1.75,1.25)); B=MB_(); K=[(x*.85,-2.0,1.4),(x*2.0,-2.6,3.3),(x*3.4,-3.2,4.4),(x*5.2,-3.6,5.2)]; p=crv(K,40); B.tube(p,[.16-.10*i/40 for i in range(41)],lambda u:1 if (u*9)%1<.2 else 0,14)
    for i in range(4,40,4):
        for a in range(9): B.tube([p[i],p[i]+Vector((x*.35,.9*math.cos(a*.698),.9*math.sin(a*.698)))],[.022,.004],0,5)
    me=bpy.data.meshes.new("ant"); me.from_pydata(B.v,[],B.f); me.materials.append(mBLK2); me.materials.append(mBND); me.polygons.foreach_set("material_index",B.m); me.polygons.foreach_set("use_smooth",[True]*len(B.f)); obj(f"ant{x}",me,None,HD)
B=MB_(); B.tube(crv([(0,-1.6,-1.1),(0,-2.6,-2.6),(0,-2.9,-6)]),.42,0,20); me=bpy.data.meshes.new("prb"); me.from_pydata(B.v,[],B.f); me.materials.append(mINK); me.polygons.foreach_set("use_smooth",[True]*len(B.f)); obj("prb",me,None,HD)
CR_=Vector((.95,-.35,.45)); CL_=Vector(CLA)-Vector((0,0,4.6))   # two memories: the smell (red dots) and the shock (white)
SPK=empty("spk",CR_,HD); rr=random.Random(4)
B=MB_()
for i in range(46): d=Vector((rr.gauss(0,1),rr.gauss(0,1),rr.gauss(0,1))).normalized(); q=[d*.18]; [q.append(q[-1]+d*.14+Vector((rr.uniform(-.09,.09),rr.uniform(-.09,.09),rr.uniform(-.09,.09)))) for _ in range(rr.choice((2,3,3)))]; B.tube(q,[.032]*(len(q)-1)+[.006],0,5)
B.ell((0,0,0),(.22,.22,.22),0,16); me=bpy.data.meshes.new("spk"); me.from_pydata(B.v,[],B.f); me.materials.append(mWG); obj("spkm",me,None,SPK)
NET=[]; NR=[]
for s_ in (-1,1):
    for i in range(70): d=Vector((rr.gauss(0,1),rr.gauss(0,1),rr.gauss(0,1))).normalized()*rr.uniform(.75,1.05); NET.append(Vector((s_*.95+d.x*.78,-.1+d.y*.75,.40+d.z*.92)))
B=MB_()
for i,p in enumerate(NET):
    B.ell(p,(.045,)*3,0,8)
    for j in sorted(range(len(NET)),key=lambda j:(NET[j]-p).length)[1:4]:
        if j>i or 1: B.tube([p,NET[j]],.010,1,4)
me=bpy.data.meshes.new("net"); me.from_pydata(B.v,[],B.f); me.materials.append(mSIL); me.materials.append(mGRY); me.polygons.foreach_set("material_index",B.m); obj("net",me,None,HD)
BRG=[]
for k in range(5):
    pts=crv([CL_,CL_.lerp(CR_,.3)+Vector((0,-.25,.55-.28*k)),CL_.lerp(CR_,.7)+Vector((0,-.25,.55-.28*k)),CR_],30); c=bpy.data.curves.new(f"br{k}","CURVE"); c.dimensions="3D"; s=c.splines.new("POLY"); s.points.add(30)
    for i,p in enumerate(pts): s.points[i].co=(*p,1)
    c.bevel_depth=.028; o=obj(f"br{k}",c,mGLOW,HD); BRG.append((c,pts))
DOPA=[(sphere(f"dp{i}",.075,mWG,HD,seg=16),i%5,i/20) for i in range(20)]
FLSH=[torus(f"fl{i}",1,.02,mGLOW,HD,(0,-.9,.45),(math.pi/2,0,0)) for i in range(3)]
fw("dn","DOPAMIN",.36,mSIL,(DX,-4.4,2.2),21.75,24.9,depth=.08)
lab("lbau","BAU",(DX-1.25,-3.6,2.85),21.15,24.8,(DX-.95,-1.6,4.75),mWHT,.22); lab("lbah","BAHAYA",(DX+1.15,-3.6,2.85),23.55,24.8,(DX+.95,-1.6,4.75),mWHT,.22)
# ---------- scent mesh (moved per frame by rend.py) ----------
ico=bmesh.new(); bmesh.ops.create_icosphere(ico,subdivisions=1,radius=1); IV=np.array([v.co[:] for v in ico.verts],np.float32); IF=np.array([[v.index for v in f.verts] for f in ico.faces]); ico.free()
me=bpy.data.meshes.new("scent"); me.from_pydata(np.tile(IV,(SN,1)).tolist()+[(-40,-12,-20),(15,14,30)],[],(IF[None]+np.arange(SN)[:,None,None]*len(IV)).reshape(-1,3).tolist()); SCO=smooth(obj("scent",me,mSCN))
# ---------- dust ----------
rng=random.Random(3); bm=bmesh.new()
DUS=[]
for x0 in (0,DX):
    for i in range(230): bmesh.ops.create_icosphere(bm,subdivisions=1,radius=rng.uniform(.015,.055),matrix=Matrix.Translation((x0+rng.uniform(-9,9),rng.uniform(3.5,12),rng.uniform(-4,14))))
me=bpy.data.meshes.new("dust"); bm.to_mesh(me); bm.free(); DUST=obj("dust",me,mDST)
exec(open(P+"world.py").read())
BG=[(0,"#A01220","#0A0608"),(3.5,"#A01220","#0A0608"),(4.4,"#FFFFFF","#C4C7CF"),(10.9,"#FFFFFF","#C4C7CF"),(11.9,"#F4F4F6","#AEB2BC"),(20.0,"#F4F4F6","#AEB2BC"),(20.9,"#5E0B15","#080507"),(24.5,"#5E0B15","#080507"),(25.5,"#A01220","#0A0608"),(TOTAL,"#A01220","#0A0608")]
for t,a,b in BG:
    for n,c in ((CA,a),(CB,b)): n.outputs[0].default_value=(*lin(c),1); n.outputs[0].keyframe_insert("default_value",frame=t*FPS)
def light(n,typ,loc,e,size,c=(1,1,1)):
    d=bpy.data.lights.new(n,typ); d.energy=e; d.color=c; d.angle=size; o=bpy.data.objects.new(n,d); col.objects.link(o); o.location=loc; o.rotation_euler=(-Vector(loc)).to_track_quat("-Z","Y").to_euler(); return o
light("key","SUN",(-5,-7,8),1.75,math.radians(6)).data.use_shadow=True; light("rim","SUN",(6,8,5),1.9,.1,(1,.72,.72)).data.use_shadow=False; light("fill","SUN",(7,-6,1),.6,.1).data.use_shadow=False
# ---------- camera ----------
b_=lambda x,y,z:(BX+x,y,z); c_=lambda x,y,z:(CX+x,y,z); d_=lambda x,y,z:(DX+x,y,z)
CAM=[(0,(1.1,-14.6,5.2),(0,0,5.2),40),(1.3,(.3,-14.2,5.6),(0,0,5.5),40),(3.3,(-1.4,-14.6,6.2),(0,0,5.5),40),
(4.5,b_(2.6,-17.6,6.9),b_(0,0,4.2),40),(6.2,b_(1.2,-15.8,6.0),b_(0,0,4.2),40),(8.2,b_(-.6,-15.4,5.2),b_(0,0,4.0),40),(10.8,b_(-1.8,-15.0,4.9),b_(0,0,4.0),40),
(11.95,c_(1.6,-18.6,6.4),c_(0,0,4.95),40),(15.4,c_(.3,-17.8,5.7),c_(0,0,4.95),40),(20.0,c_(-1.6,-17.8,5.4),c_(0,0,4.95),40),
(21.0,d_(1.7,-15.6,6.2),d_(0,0,4.7),40),(22.8,d_(.4,-12.6,5.6),d_(0,0,4.6),40),(24.5,d_(-.8,-11.6,5.3),d_(0,0,4.6),40),
(25.7,(-2.4,-14.8,6.6),(0,0,5.5),40),(28.6,(.9,-14.2,5.4),(0,0,5.4),40),(30.4,(1.4,-14.4,5.2),(0,0,5.3),40),(TOTAL,(1.1,-14.6,5.2),(0,0,5.2),40)]
exec(open(P+"camk.py").read())
kf=lambda o,p,f:o.keyframe_insert(p,frame=f)
def show(o,s,f): s=max(s,1e-4); o.scale=(s,s,s); kf(o,"scale",f)
# ---------- motion ----------
def gap(t):        # half distance of the palms
    if t<2: return 1.62-1.08*(clamp((t+.25)/(T_CL+.25))**2.2) if t<T_CL else .54+2.15*ss((t-T_CL-.16)/1.1)
    if t<5: return 2.69
    g=2.69
    if t>T_CL2-1.0 and t<T_CL2: u=(t-T_CL2+1.0); return 2.69+.35*ss(u/.45)-2.5*clamp((u-.5)/.5)**2.4
    if T_CL2<=t<30.6: return .54+2.15*ss((t-T_CL2-.35)/1.3)
    if t>=30.6: g1=1.62-1.08*(clamp(.25/(T_CL+.25))**2.2); u=clamp((t-30.6)/1.4); return 2.69+(g1-2.69)*u**1.9
    return g
def hero(t):       # position, orientation, visible
    w=Vector((.10*math.sin(t*3.1),.08*math.sin(t*2.3+1),.12*math.sin(t*3.7)))
    if t<3.6:
        a=Vector((0,-.25,4.7)); b=Vector((-.25,-1.6,7.6)); u=eout((t-.20)/.55); p=a.lerp(b,u); p.x+=.8*math.sin(math.pi*u); q=look(-math.radians(38)).slerp(look(-math.radians(142),.12),ss((t-.6)/.8)); q=look(0,0,0) @ q; roll=-.9*math.sin(math.pi*clamp((t-.2)/.6)); return p+w*ss(t/.5),q@Quaternion((1,0,0),roll),1
    if t<24.4: return Vector((0,0,-30)),look(0),0
    # approaches, is nearly hit, escapes; the smell becomes a warning and it backs away; a new one arrives for the loop
    if t<T_CL2-.05: u=ss((t-24.4)/1.6); p=Vector((3.6,-2.2,9.5)).lerp(Vector((0,-.25,4.9)),u); return p+w*(1-.6*ss((t-26)/.3)),look(-math.radians(140)).slerp(look(-math.radians(75)),ss((t-25)/1)),1
    if t<28.9: u=eout((t-T_CL2+.05)/.55); p=Vector((0,-.25,4.9)).lerp(Vector((-.25,-1.7,8.0)),u); return p+w,look(-math.radians(75)).slerp(look(-math.radians(35),.12),ss((t-26.7)/.6))@Quaternion((1,0,0),1.1*math.sin(math.pi*clamp((t-T_CL2)/.6))),1
    if t<30.75: u=ss((t-29.35)/.9)**1.5; p=Vector((-.25,-1.7,8.0))+Vector((1.0*ss((t-28.9)/.5),0,.25*ss((t-28.9)/.5))); return p.lerp(Vector((6.5,1.5,14)),u)+w,look(-math.radians(35),.12).slerp(look(math.radians(35),-.3),ss((t-29.2)/.45)),1
    u=ss((t-30.8)/1.15); return Vector((-6.,-3.,9.)).lerp(Vector((0,-.25,4.7)),u)+w*(1-u),look(-math.radians(20)).slerp(look(-math.radians(38)),ss((t-31.2)/.8)),1
TA=lambda t:(T_CL,t-T_CL) if t<5 else (T_CL2,t-T_CL2)
for f in range(-1,NF+1):
    t=f/FPS; c,g_,ln=camk(t); cam.location=c; cam.rotation_quaternion=(g_-c).to_track_quat("-Z","Y"); cd.lens=ln.x; kf(cam,"location",f); kf(cam,"rotation_quaternion",f); cd.keyframe_insert("lens",frame=f)
    g=gap(t); op=clamp((g-.54)/2.1); shk=.10*math.exp(-9*max(0,TA(t)[1]))*math.sin(60*TA(t)[1]) if TA(t)[1]>0 else 0
    for r,sd in HANDS:   # sd=-1: left hand
        q=Euler((0,sd*(.02+.16*op),-sd*math.radians(-(90+34*op)))).to_quaternion(); dn=ss((t-28.6)/.9)*(1-ss((t-30.4)/1.2)); r.location=(sd*(g+.42*op+.5*dn)+shk,0,-.4-4.1*dn); r.rotation_quaternion=q; kf(r,"location",f); kf(r,"rotation_quaternion",f)
    p,q,v=hero(t); HERO.location=p; HERO.rotation_quaternion=q; kf(HERO,"location",f); kf(HERO,"rotation_quaternion",f)
    ti=TA(t)[1]; fl=ti/.32 if 0<=ti<.32 else -1
    for e,a in GUST: d=1.6+3.4*eout(fl) if fl>=0 else 0; e.location=(math.cos(a)*d*.8,-1.2,4.9+math.sin(a)*d*1.25); kf(e,"location",f); show(e,(1-fl)**.7*1.0 if fl>=0 else 0,f)
    for o,a,b in W: show(o,pop(t,a,b),f)
    s=shake(t); JR.location=(.24*s*math.sin(2*math.pi*7.3*t),0,.06*s*math.sin(2*math.pi*9.1*t)); JR.rotation_euler=(0,.05*s*math.sin(2*math.pi*7.3*t+1),0); kf(JR,"location",f); kf(JR,"rotation_euler",f)
    JM.location=Vector((.55*math.sin(t*1.7),.35*math.cos(t*1.3),3.7+.45*math.sin(t*2.1)))*1+Vector((-.50*s*math.sin(2*math.pi*7.3*t+.6),0,-.6*ss((t-8.4)/.5)*(1-ss((t-10.7)/.5))+.35*s*math.sin(2*math.pi*5.1*t))); JM.rotation_quaternion=look(-math.radians(70)+.5*math.sin(t*1.1),.1)@Quaternion((1,0,0),s*(.6*math.sin(t*23)+.5*math.sin(t*14)))@Quaternion((0,1,0),s*.6*math.sin(t*19)); kf(JM,"location",f); kf(JM,"rotation_quaternion",f)
    for o,k in SHK: x=(t*3.2+k*.33)%1; show(o,s*(1 if (int(t*12)+k)%3 else .001),f)
    for r,t0,side,ph,dur,t1,i in GR:
        u=(t-t0)/dur; v=ss(u) *.4+.6*clamp(u) if u>0 else 0; p=ypath(v,side,ph,i); p2=ypath(min(1,v+.03),side,ph,i); hov=ss((u-.85)/.3); p=p+Vector((.09*math.sin(t*5+ph),.06*math.sin(t*4+ph*2),.10*math.sin(t*6+ph*3)))*(.4+hov); dr=(p2-ypath(max(0,v-.001),side,ph,i)); sd=-1 if side==0 else 1
        yaw=0 if sd>0 else math.pi; yaw+=(-.55 if sd>0 else .55)+.35*math.sin(t*2+ph)*hov; r.location=p; r.rotation_quaternion=look(yaw,-.75*(1-.75*hov)); kf(r,"location",f); kf(r,"rotation_quaternion",f); show(r,.40*back((t-t0+.12)/.3)*(1-ss((t-t1+.25-.02*i)/.25)),f)
    show(SPK,(.0 if t<21.85 else back((t-21.85)/.3))*(1+.13*math.sin(t*31)*math.sin(t*17))*(1+.6*math.exp(-6*abs(t-23.75))),f); SPK.rotation_euler=(t*.9,t*.7,0); kf(SPK,"rotation_euler",f)
    for k,(c,pts) in enumerate(BRG): c.bevel_factor_end=clamp((t-22.15-.12*k)/.8); c.keyframe_insert("bevel_factor_end",frame=f); c.bevel_depth=.028+.028*ss((t-23.6)/.2); c.keyframe_insert("bevel_depth",frame=f)
    for o,k,ph in DOPA: x=((t-22.2)*.9+ph*1.0+.13*k)%1; o.location=BRG[k][1][int(x*30)].lerp(BRG[k][1][min(30,int(x*30)+1)],x*30%1); kf(o,"location",f); show(o,ss((t-22.5-.1*k)/.3)*math.sin(math.pi*x)**.5,f)
    for i,o in enumerate(FLSH): u=(t-23.62-.22*i)/.9; s=.6+2.3*eout(u); o.scale=(s,s,max(1e-4,1-u)*s) if 0<u<1 else (1e-4,)*3; kf(o,"scale",f)
    for r,w,ph in MOS:
        a=.22+.62*math.sin(2*math.pi*(11.7*t+ph))
        for o,y in w: o.rotation_euler=(y*a,.12*math.cos(2*math.pi*(11.7*t+ph)),y*.28); kf(o,"rotation_euler",f)
for a in bpy.data.actions:
    for fc in a.fcurves:
        for k in fc.keyframe_points: k.interpolation="LINEAR"
def hide(o,rngs):
    for t in [-1]+[x for r in rngs for x in r]:
        h=not any(a<=t<b for a,b in rngs)
        for q in [o]+list(o.children_recursive): q.hide_render=h; q.keyframe_insert("hide_render",frame=round(t*FPS) if t>=0 else -1)
AR=[(-2,4.3),(24.6,99)]
for r,_ in HANDS: hide(r,AR)
hide(HERO,AR); hide(DUST,[(-2,4.0),(20.3,99)]); hide(SH,[(3.5,11.8)]); hide(YT,[(10.9,20.9)]); hide(HD,[(20.0,25.5)])
for e,_ in GUST: hide(e,[(-2,1),(26,27)])
e=sc.eevee; sc.render.engine="BLENDER_EEVEE"; sc.render.resolution_x,sc.render.resolution_y=1080,1920; sc.render.fps=FPS; sc.frame_start,sc.frame_end=0,NF-1
e.taa_render_samples=12; e.use_gtao=False; e.use_soft_shadows=True; e.shadow_cascade_size="2048"; e.use_motion_blur=True; e.motion_blur_shutter=.5; e.motion_blur_steps=1; e.motion_blur_max=40; e.use_bloom=True; e.bloom_intensity=.045; e.bloom_threshold=.95; e.bloom_radius=5.5
sc.view_settings.view_transform="Standard"; sc.render.image_settings.file_format="JPEG"; sc.render.image_settings.quality=96; sc.render.use_persistent_data=True
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=P+"film.blend"); print("SAVED",len(bpy.data.objects))
