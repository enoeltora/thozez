exec(open("/home/claude/jari/base.py").read()); exec(open(P+"finger.py").read())
eout=lambda x:1-(1-clamp(x))**3
BX,CX,DX=17.,34.,17.; rg=random.Random(5)
mWA=glass("wbox","#5FA9E6","#8CC6F5",.10,.22,1.6,.05,.30); mWS=glass("wsurf","#BFE3FF","#FFFFFF",.24,.55,1.4,.04,.45); mGLW=glass("glassW","#C9D2DC","#59606E",.06,.62,2.6,.03,.05); mDRP=mat("drp","#9ED2FA",.05,.1,1,.35); mBB=glass("bub","#BFE3FF","#FFFFFF",.25,1.,1.3,.03,.7)
W=[]
def fw(name,s,h,m,loc,a,b,**k): e=text(name,s,h,m,None,loc,**k); W.append((e,a,b)); return e
def lab(name,s,loc,a,b,to,m,h=.2):
    e=text(name,s,h,m,None,loc,depth=.03); W.append((e,a,b)); d=Vector(to)-Vector(loc); p0=Vector((0,0,-h*.9 if d.z<0 else h*.9)); v=d-p0; o=lathe("ln"+name,[(0,0),(.018,0),(.018,v.length),(0,v.length)],m,e,p0,n=10); o.rotation_mode="QUATERNION"; o.rotation_quaternion=v.to_track_quat("Z","Y"); sphere("dt"+name,.07,mRED,e,v+p0,16)
# ---------- A: giant finger in water ----------
A=empty("A"); WL=4.7
FA=finger("A",3,A,nt=320)
wb=cube("wbx",(16,.01,7.4),mWA,A,(0,-2.6,WL-4.3+.6),0); wsf=pyd("wsf",[(-8,-2.6,0),(8,-2.6,0),(8,3.4,0),(-8,3.4,0)],[(0,1,2,3)],mWS,A,(0,0,WL)); cube("wln",(16,.05,.05),mWG,A,(0,-2.62,WL),0)
cube('flr',(16,6,.5),mRED,A,(0,.4,-2.2),.08)
mRG=mat("rgm","#FFFFFF",.4,e=2.0); mRG.shadow_method="NONE"
RNG=[(torus(f"rg{i}",1,.022,mRG,A,(0,0,WL+.03)),i) for i in range(4)]
DRO=[]
for i in range(56): a=rg.random()*6.28; DRO.append((sphere(f"dr{i}",rg.uniform(.04,.15),mDRP,A,seg=12),a,rg.uniform(1.0,3.2),rg.uniform(4,9.5),rg.uniform(1.5,1.9)))
BUB=[]
for i in range(44): a=rg.uniform(-1.2,1.2)+(-math.pi/2); BUB.append((sphere(f"bb{i}",rg.uniform(.04,.13),mBB,A,seg=14),a,rg.uniform(1.75,2.4),rg.uniform(-.6,3.),rg.random(),rg.uniform(1.5,2.6)))
# ---------- B: healthy nerve / damaged nerve ----------
B=empty("B",(BX,0,0)); FB=[]; PUL=[]
def beaker(x,p,m0):
    e=empty("bk",(x,0,0),p); lathe("bw",[(0,-1.0),(1.62,-1.0),(1.62,2.55),(0,2.55)],mWA,e,n=72); lathe("bs",[(0,2.56),(1.62,2.56)],mWS,e,n=72); o=lathe("bg",[(1.70,-1.05),(1.74,3.3),(1.80,3.36)],mGLW,e,n=72); front(o,-1.8); lathe("bb",[(0,-1.35),(1.72,-1.35),(1.82,-1.28),(1.82,-1.08),(1.72,-1.02),(0,-1.02)],m0,e,n=72); torus("bt",1.80,.05,mSIL,e,(0,0,3.36)); return e
for k,x in enumerate((-2.0,2.0)):
    beaker(x,B,mRED if k==0 else mINK); e=empty(f"fs{k}",(x,0,-.4),B); e.scale=(.78,)*3; FB.append(finger(f"B{k}",7+k,e,nt=200,L=7.,cz=-1.6))
    lathe(f"cp{k}",[(0,7.),(.9,6.95),(1.5,6.6),(1.86,6.)],mSIL,e); m=mRED if k==0 else mGRY
    if k==0: lathe("cb",[(.26,6.9),(.26,20)],m,e,n=24)
    else:
        lathe("cb1",[(.26,6.9),(.26,8.0),(.2,8.02),(0,8.02)],m,e,n=24); lathe("cb2",[(0,9.5),(.2,9.5),(.26,9.52),(.26,20)],m,e,n=24)
        for j in range(7):
            for z0,s in ((8.0,1),(9.5,-1)): a=j*.9; lathe("fry",[(0,0),(.035,0),(.03,.35+.1*(j%3)),(0,.4+.1*(j%3))],mCHR,e,(.13*math.cos(a),.13*math.sin(a),z0),(s*.35*math.sin(a)+(0 if s>0 else math.pi),.35*math.cos(a),0),n=8)
    for j in range(4): PUL.append((torus(f"pu{k}{j}",.30,.12,mWG if k==0 else mRED,e,n=32),k,j))
fw('t1','SARAF SEHAT',.235,mRED,(BX-1.9,-1.9,-1.95),4.6,7.3,depth=.05); fw('t2','SARAF RUSAK',.235,mINK,(BX+1.9,-1.9,-1.95),5.2,7.3,depth=.05)
# ---------- C: cutaway ----------
C=empty("C",(CX,0,0)); sm=lambda x,a,b:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1))
def outline(L=8.5,M=520):
    hc=1.55; z=np.concatenate([hc*(1-np.cos(np.linspace(0,np.pi/2,200))),np.linspace(hc,L,500)[1:]]); r=np.concatenate([np.sin(np.linspace(0,np.pi/2,200)),np.ones(499)]); a,bf,bb=fprof(z)
    p=np.concatenate([np.stack([-r*bf*1.12,z],1)[::-1],np.stack([r*bb*1.05,z],1)[1:]]); s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]); u=np.linspace(0,s[-1],M); q=np.stack([np.interp(u,s,p[:,i]) for i in (0,1)],1); q=gaussian_filter(q,(3,0),mode="nearest"); return q,u
O,U=outline(); T_=np.gradient(O,axis=0); T_/=np.linalg.norm(T_,axis=1,keepdims=True); N_=np.stack([T_[:,1],-T_[:,0]],1)   # outward
if (N_[60]*(O[60]-np.array([0,O[60,1]]))).sum()<0: N_=-N_
it=O[:,1].argmin(); side=np.where(np.arange(len(O))<=it,1.,0.); m=np.where(side>0,1-sm(O[:,1],3.4,4.6),1-sm(O[:,1],.0,.55)); m=gaussian_filter(m,6)
wv=.5-.5*np.cos(2*np.pi*(U+.10*np.sin(U*2.3))/.70); off=lambda d:O-N_*d[:,None] if hasattr(d,"__len__") else O-N_*d
fo=.44*m*.62+.27*m*wv; so,s1=off(0),off(fo); si0,si1=off(.27),off(.27+fo); pu0,pu1=off(.25),off(.25+.40*m)
core=np.stack([np.full(len(O),.22),np.clip(O[:,1],1.35,None)],1)
v3=lambda p,y:np.stack([p[:,0],np.full(len(p),y),p[:,1]],1)
def strip(name,rows0,rows1s,mt,keys):
    k=len(rows0); n=len(rows0[0]); f=[(i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j) for i in range(k-1) for j in range(n-1)]; o=pyd(name,np.concatenate(rows0).tolist(),f,mt,C); o.shape_key_add(name="Basis")
    for kn,r in zip(keys,rows1s): q=o.shape_key_add(name=kn); q.data.foreach_set("co",np.concatenate(r).astype(np.float32).ravel())
    return o
mSKN=mat("skn","#D9967A",.4,0,.4,.05); mCUT=mat("cut","#EBB095",.45,0,.3,.06); mPLP=mat("plp","#D8705E",.5,0,.3,.10); mFAT=mat("fat","#F2B79B",.35,0,.5,.08)
def dome(p,n=14,d=1.35): ax=np.stack([np.full(len(p),.05),np.clip(p[:,1],1.3,None)],1); return [v3(ax+(p-ax)*math.cos(a),0)+np.array([0,d*math.sin(a),0]) for a in np.linspace(0,math.pi/2*.98,n)]
SKO=[strip("dome",dome(so),[dome(s1)],mSKN,["skin"]),strip("scap",[v3(so,.02),v3(so,-.14),v3(off(.03),-.18),v3(off(.24),-.18),v3(si0,-.14),v3(si0,.02)],[[v3(s1,.02),v3(s1,-.14),v3(off(fo+.03),-.18),v3(off(fo+.24),-.18),v3(si1,-.14),v3(si1,.02)]],mCUT,["skin"])]
PLO=[strip("pcap",[v3(pu0,.0),v3(pu0+(core-pu0)*.04,-.05),v3(core,-.05)],[[v3(pu1,.0),v3(pu1+(core-pu1)*.04,-.05),v3(core,-.05)]],mPLP,["shr"])]
back_=pyd("bkc",np.concatenate([v3(so,.06),v3(core,.06)]).tolist(),[(j,j+1,len(so)+j+1,len(so)+j) for j in range(len(so)-1)],mat("dk","#3A0E10",.6),C)
# fat lobules
r_=np.random.default_rng(2); ico=bmesh.new(); bmesh.ops.create_icosphere(ico,subdivisions=2,radius=1); IV=np.array([v.co[:] for v in ico.verts]); IF=np.array([[v.index for v in f.verts] for f in ico.faces]); ico.free()
pl=lambda P_,u,v:np.array([np.interp(u,U,P_[:,0]),np.interp(u,U,P_[:,1])])*(1-v)+np.array([np.interp(u,U,core[:,0]),np.interp(u,U,core[:,1])])*v
pts=[]; tries=0
while len(pts)<330 and tries<20000:
    tries+=1; u=r_.uniform(0,U[-1]); v=r_.uniform(.05,.8); q=pl(pu0,u,v); rr=r_.uniform(.12,.21)
    if q[1]>6.5 or (abs(q[0]-.22)<.62 and q[1]>1.2): continue
    if all(np.hypot(*(q-p[0]))>(rr+p[1])*.80 for p in pts): pts.append((q,rr,pl(pu1,u,v)))
V0=np.concatenate([IV*np.array([a,.10,a])+np.array([q[0],-.06,q[1]]) for q,a,_ in pts]); V1=np.concatenate([IV*np.array([a,.10,a])*np.array([.80,1,.80])+np.array([q[0],-.06,q[1]]) for _,a,q in pts])
fa=pyd("fat",V0.tolist(),(IF[None]+np.arange(len(pts))[:,None,None]*len(IV)).reshape(-1,3).tolist(),mFAT,C); fa.shape_key_add(name="Basis"); q=fa.shape_key_add(name="shr"); q.data.foreach_set("co",V1.astype(np.float32).ravel()); PLO.append(fa)
# bone + joint + nail
def bone(name,pr): lathe(name,pr,mBONE,C,(.22,-.10,0),n=48)
bone("b1",[(0,1.15),(.30,1.18),(.52,1.4),(.55,1.65),(.40,2.1),(.33,2.7),(.38,3.3),(.60,3.85),(.64,4.1),(.5,4.25),(0,4.2)]); bone("b2",[(0,4.45),(.5,4.45),(.68,4.7),(.62,5.1),(.46,5.8),(.44,9)])
nz=np.linspace(.35,2.7,40); nx=np.interp(nz,O[it:,1],O[it:,0])+.03; np_=[]
for d in (0,.10): np_+=[(nx[i]+d*math.sin(math.pi*min(1,.12+i/30))**.5,y,nz[i]) for i in range(40) for y in (-.30,.9)]
nl=pyd("nlc",np_,[(b+2*i,b+2*i+1,b+2*i+3,b+2*i+2) for b in (0,80) for i in range(39)]+[(2*i,2*i+2,82+2*i,80+2*i) for i in range(39)],mNAIL,C)
# vessels and nerve (radius shrinks with key "vaso", position with "shr")
class TB:
    def __init__(s): s.v0=[]; s.va=[]; s.sh=[]; s.f=[]
    def add(s,c0,c1,r0,r1,n=12):
        c0=np.array(c0); c1=np.array(c1); T=np.gradient(c0,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9; w=np.array([0,1.,0]); a=np.cross(T,w); a/=np.linalg.norm(a,axis=1,keepdims=True)+1e-9; b=len(s.v0)*0+sum(len(x) for x in s.v0); R=lambda r:np.concatenate([[c+(a[i]*math.cos(2*math.pi*j/n)+w*math.sin(2*math.pi*j/n))*r[i] for j in range(n)] for i,c in enumerate(c0)])
        A0=R(r0); s.v0.append(A0); s.va.append(R(r1)); s.sh.append(A0+np.repeat(c1-c0,n,0)); s.f+=[(b+i*n+j,b+i*n+(j+1)%n,b+(i+1)*n+(j+1)%n,b+(i+1)*n+j) for i in range(len(c0)-1) for j in range(n)]
    def make(s,name,mt):
        o=pyd(name,np.concatenate(s.v0).tolist(),s.f,mt,C); o.shape_key_add(name="Basis")
        for k,x in (("vaso",s.va),("shr",s.sh)): q=o.shape_key_add(name=k); q.data.foreach_set("co",np.concatenate(x).astype(np.float32).ravel())
        return o
def pth(P_,us,vs,y): return [(*(lambda q:(q[0],y,q[1]))(pl(P_,u,v)),) for u,v in zip(us,vs)]
ue=U[it]+.75; VT=TB(); NV=TB(); us=np.linspace(0,ue,150); vv=.36+.07*np.sin(us*2.1); wob=1+.12*np.sin(us*5)
VT.add(pth(pu0,us,vv,-.24),pth(pu1,us,vv,-.24),.20*wob*np.linspace(1,.72,150),.062*np.ones(150)*np.linspace(1,.8,150),16)
for i in range(13):
    u0=U[it]-5.0+i*.45; d=.30 if i%2 else .38; w=np.linspace(0,1,26); uu=u0+d*w**1.5; v0=.36+.07*math.sin(u0*2.1); vb=v0*(1-w)+.09*w
    uu=np.concatenate([uu,uu[-1]+.13*np.sin(np.linspace(0,np.pi,12))[1:]]); vb=np.concatenate([vb,.09+.16*(1-np.cos(np.linspace(0,np.pi,12)))[1:]/2]); n=len(uu); VT.add(pth(pu0,uu,vb,-.23),pth(pu1,uu,vb,-.23),np.linspace(.105,.065,n),np.linspace(.038,.022,n))
vn=.70+.04*np.sin(us*1.7); NV.add(pth(pu0,us,vn,-.30),pth(pu1,us,vn,-.30),.075*np.ones(150),.075*np.ones(150)); BRN=[]
for i in range(6): u0=U[it]-4.6+i*.95; w=np.linspace(0,1,16); uu=u0+.35*w; vb=.70+(.42-.70)*w; NV.add(pth(pu0,uu,vb,-.32),pth(pu1,uu,vb,-.32),np.linspace(.05,.04,16),np.linspace(.05,.04,16)); BRN.append((u0,uu,vb))
mVES=mat("ves","#FF1C2C",.2,0,.8,.75); mNRV=mat("nrv","#F6F3EA",.3,0,.5,.45); VES=VT.make("ves",mVES); NRV=NV.make("nrv",mNRV); PLO+=[VES,NRV]
PSS=[(sphere(f"ps{i}",.17,mWG,C,seg=20),i) for i in range(8)]; PSB=[(sphere(f"pb{i}",.12,mWG,C,seg=16),i) for i in range(6)]
GH=[]; k0=int(np.searchsorted(O[:it,1][::-1],4.8)); g0=it-k0; gp=off(-.05)[g0:it+40]
for i in range(0,len(gp)-3,7): a,b=gp[i],gp[min(len(gp)-1,i+4)]; d=Vector((b[0]-a[0],0,b[1]-a[1])); o=lathe(f"gh{i}",[(0,0),(.03,0),(.03,d.length),(0,d.length)],mWG,C,(a[0],-.2,a[1]),n=8); o.rotation_mode="QUATERNION"; o.rotation_quaternion=d.to_track_quat("Z","Y"); GH.append((o,i/len(gp)))
lab("l1","SARAF",(CX+1.15,-1.2,-1.75),8.75,11.3,(CX+pl(pu0,U[it]-.1,.70)[0],-.45,pl(pu0,U[it]-.1,.70)[1]),mWHT,.27); lab("l2","PEMBULUH DARAH",(CX-.75,-1.2,-1.05),9.9,13.4,(CX+pl(pu0,U[it]-.9,.38)[0],-.55,pl(pu0,U[it]-.9,.38)[1]),mWHT,.215)
lab("l3","KULIT",(CX-.6,-1.2,-1.05),13.75,17.7,(CX+.0,-.3,.16),mWHT,.30)
# ---------- D: wet marble ----------
D=empty("D",(DX,0,0)); G=empty("G",(0,0,0),D); SC=.60
lathe("dw",[(0,-1.9),(3.1,-1.9),(3.1,-.35),(0,-.35)],mWA,D,n=96); lathe("ds",[(0,-.34),(3.1,-.34)],mWS,D,n=96); o=lathe("dg",[(3.2,-1.95),(3.25,.1),(3.33,.16)],mGLW,D,n=96); front(o,-3.2); torus("dt",3.33,.06,mSIL,D,(0,0,.16)); lathe("db",[(0,-2.3),(3.2,-2.3),(3.35,-2.2),(3.35,-2.0),(3.2,-1.92),(0,-1.92)],mRED,D,n=96)
for i,(x,y,mt) in enumerate(((-2.1,.4,mINK),(2.0,.7,mCHR),(1.9,-1.1,mRED),(-1.75,-1.3,mCHR),(-.7,1.8,mRED),(.9,1.7,mINK))): sphere(f"mb{i}",.62,mt,D,(x,y,-1.28))
MB=sphere("MB",.95,mRED,D); torus("mbb",.93,.05,mCHR,MB,rot=(math.pi/2-.3,.3,0)); FD=[]
for k,s in enumerate((1,-1)):
    e=empty(f"pg{k}",(0,0,0),G); e2=empty(f"pr{k}",(0,0,0),e,(0,0,s*math.pi/2)); e2.scale=(SC,)*3; F=finger(f"D{k}",21+k,e2,(0,1.50,-1.75),nt=200); lathe(f"sl{k}",[(1.7,7.5),(1.95,7.7),(2.2,16)],mRED,F[0]); FD.append((F,e,s))
DD=[(sphere(f"dd{i}",rg.uniform(.05,.12),mDRP,D,seg=12),rg.uniform(-1.3,1.3),rg.random(),rg.uniform(-.9,.2)) for i in range(26)]; DR2=[(torus(f"r2{i}",1,.02,mRG,D,(0,0,-.31)),i) for i in range(3)]
fw("licin","LICIN!",.58,mRED,(DX,-1.6,3.0),20.05,21.2,depth=.16)
# ---------- world, light ----------
exec(open(P+"world.py").read())
L1,L2="#FFFFFF","#BFC4CE"; R1,R2="#8E0F1D","#0C0608"
for t,a,b in [(0,L1,L2),(7.2,L1,L2),(8.0,R1,R2),(17.9,R1,R2),(18.6,L1,L2),(TOTAL,L1,L2)]:
    for n,c in ((CA,a),(CB,b)): n.outputs[0].default_value=(*lin(c),1); n.outputs[0].keyframe_insert("default_value",frame=t*FPS)
def light(n,typ,loc,e,size,c=(1,1,1)):
    d=bpy.data.lights.new(n,typ); d.energy=e; d.color=c; d.angle=size; o=bpy.data.objects.new(n,d); col.objects.link(o); o.location=loc; o.rotation_euler=(-Vector(loc)).to_track_quat("-Z","Y").to_euler(); return o
light("key","SUN",(-7,-5,7),2.1,math.radians(4)).data.use_shadow=True; light("rim","SUN",(6,8,5),1.9,.1,(1,.72,.72)).data.use_shadow=False; light("fill","SUN",(7,-6,1),.45,.1).data.use_shadow=False
b_=lambda x,y,z:(BX+x,y,z); c_=lambda x,y,z:(CX+x,y,z); d_=lambda x,y,z:(DX+x,y,z)
CAM=[(0,(1.5,-12.4,2.6),(0,0,2.75),40),(1.7,(.4,-10.8,2.0),(0,0,2.55),40),(3.7,(-1.2,-11.4,2.6),(0,0,2.7),40),
(4.55,b_(1.6,-16.8,4.6),b_(0,0,3.1),40),(7.15,b_(-1.0,-15.9,3.7),b_(0,0,3.1),40),
(8.05,c_(1.6,-13.6,2.6),c_(-.1,0,2.5),40),(9.6,c_(.3,-12.4,2.2),c_(-.1,0,2.3),40),(11.4,c_(-1.6,-11.0,1.9),c_(-.25,0,2.05),40),(14.2,c_(-1.9,-11.2,2.1),c_(-.2,0,2.05),40),(17.85,c_(1.0,-10.4,2.0),c_(-.2,0,2.0),40),
(18.75,d_(1.9,-15.6,3.6),d_(0,0,2.1),40),(21.2,d_(.3,-14.6,2.9),d_(0,0,2.1),40),(24.7,d_(-1.6,-12.6,2.8),d_(0,0,2.6),40),
(25.6,(-1.8,-12.4,2.4),(0,0,2.75),40),(27.0,(.6,-11.4,2.3),(0,0,2.75),40),(TOTAL,(1.5,-12.4,2.6),(0,0,2.75),40)]
exec(open(P+"camk.py").read())
kf=lambda o,p,f:o.keyframe_insert(p,frame=f)
def show(o,s,f): s=max(s,1e-4); o.scale=(s,s,s); kf(o,"scale",f)
def key(o,n,v,f): k=o.data.shape_keys.key_blocks[n]; k.value=v; k.keyframe_insert("value",frame=f)
# ---------- motion ----------
def lift(t):
    q=lambda x:.9*(1-eout(x/.40)) if x>=0 else .9+4.7*clamp(-x/.42)**1.1
    if t<10: return q(t)
    return max(5.6*ss((t-26.95)/.75),0) if t<27.9 else q(t-TOTAL)
def wA(t): return .30+.70*ss((t-.15)/1.5) if t<10 else (1 if t<27.8 else .30)
def grip(t):  # pinch: opening, group height, marble height, wrinkle
    z=lambda t0,h,d:h*ss((t-t0)/d)
    if t<21.35:
        op=1-ss((t-18.75)/.55)+ss((t-20.1)/.5)*1.0; gh=1.9*(1-ss((t-18.3)/.75))+z(19.5,1.5,.6)+z(20.3,.7,.6); mh=z(19.5,1.5,.6); s=t-19.98
        if s>0: mh=max(0,1.25-7.*s*s)+(.16*math.exp(-3*(s-.42))*abs(math.sin(9*(s-.42))) if s>.42 else 0)
        return op,gh,mh,0
    op=1-ss((t-21.75)/.45); gh=2.2*(1-ss((t-21.3)/.7))+3.2*ss((t-22.3)/1.1); return op,gh,3.2*ss((t-22.3)/1.1),1
for f in range(-1,NF+1):
    t=f/FPS; c,g_,ln=camk(t); cam.location=c; cam.rotation_quaternion=(g_-c).to_track_quat("-Z","Y"); cd.lens=ln.x; kf(cam,"location",f); kf(cam,"rotation_quaternion",f)
    for o,a,b in W: show(o,pop(t,a,b),f)
    # A
    if t<4.8 or t>24.4:
        z=lift(t); FA[0].location=(0,0,z); FA[0].rotation_euler=(0,.03*math.sin(t*1.3),.22*math.sin(2*math.pi*t/TOTAL*2+.4)); kf(FA[0],"location",f); kf(FA[0],"rotation_euler",f); setw(FA,wA(t),f)
        for o,i in RNG:
            u=max([-1]+[(t-t0-.22*i)/1.6 for t0 in (-.1,TOTAL-.1,27.15) if 0<(t-t0-.22*i)/1.6<1]); s=1.6+1.7*eout(u) if u>0 else 0; o.scale=(max(s,1e-4),max(s*.8,1e-4),max(1e-4,(1-u) if u>0 else 0)); kf(o,"scale",f)
        for o,a,vr,vz,r0 in DRO:
            for t0,k in ((-.16,1.),(TOTAL-.16,1.),(27.2,.45)):
                x=t-t0; zz=WL+vz*k*x-9.5*x*x
                if 0<x<1.6 and zz>WL-.1: o.location=((r0+vr*k*x)*math.cos(a),(r0+vr*k*x)*math.sin(a)*.8,zz); show(o,1,f); kf(o,"location",f); break
            else: show(o,0,f)
        for o,a,r,z0,ph,sp in BUB:
            x=((t*.55*sp/2+ph)%1); zz=z0+x*(WL-z0); amp=1 if t<3 or t>27.9 else .35; o.location=(r*math.cos(a)+.08*math.sin(t*5+ph*9),r*math.sin(a),zz); kf(o,"location",f); show(o,amp*min(1,x*6)*(1-ss((x-.93)/.07)),f)
    # B
    if 3.5<t<8.4:
        setw(FB[0],ss((t-4.7)/1.7),f); setw(FB[1],0,f)
        for o,k,j in PUL:
            x=((t*1.1+j/4)%1)
            o.location=(0,0,17-x*10. if k==0 else 17-x*7.4); kf(o,"location",f); show(o,(1 if x>.03 else 0)*(1 if k==0 or x<.96 else 0),f)
    # C
    if 7<t<18.6:
        va=ss((t-9.35)/1.7); sh=ss((t-11.45)/1.7); sk=ss((t-15.75)/1.55)
        key(VES,"vaso",va,f)
        for o in PLO: key(o,"shr",sh,f)
        for o in SKO: key(o,"skin",sk,f)
        for o,i in PSS:
            x=(t-7.9-.30*i)/1.35; v=0<x<1; q=pl(pu0,clamp(x)*ue,.70+.04*math.sin(clamp(x)*ue*1.7)); o.location=(q[0],-.36,q[1]); kf(o,"location",f); show(o,1 if v else 0,f)
        for o,i in PSB:
            u0,uu,vb=BRN[i]; x=((t-8.6-u0/ue*.4)/.45); n=int(x); w=clamp(x-n)*15; q=pl(pu0,np.interp(w,range(16),uu),np.interp(w,range(16),vb)); o.location=(q[0],-.40,q[1]); kf(o,"location",f); show(o,1 if 0<x and t<11.2 else 0,f)
        for o,p in GH: show(o,ss((t-13.7-p*.7)/.2)*(1-ss((t-17.5)/.3)) if t>13.6 else 0,f)
    # D
    if t>17.6 and t<25.9:
        op,gh,mh,w=grip(t); w=ss((t-20.75)/.85); G.location=(0,0,gh-1.0); kf(G,"location",f); MB.location=(0,0,mh-1.0); MB.rotation_euler=(0,0,t*.35); kf(MB,"location",f); kf(MB,"rotation_euler",f)
        for F,e,s in FD: e.location=(-s*(.60+1.0*op+.05*w),0,.15); e.rotation_euler=(0,-s*(.42+.10*op),0); kf(e,"location",f); kf(e,"rotation_euler",f); setw(F,w,f)
        for o,x0,ph,z0 in DD:
            x=((t*1.3+ph)%1); zz=gh-1.0+z0-3.2*x*x; on=zz>-.35 and (19.7<t<20.9 or 22.6<t<24.9); o.location=(x0,-.6,zz); kf(o,"location",f); show(o,1 if on else 0,f)
        for o,i in DR2: u=(t-20.4-.2*i)/1.; s=(1+2.1*eout(u)) if 0<u<1 else 0; o.scale=(max(s,1e-4),max(s,1e-4),max(1e-4,1-u) if s else 1e-4); kf(o,"scale",f)
for a in bpy.data.actions:
    for fc in a.fcurves:
        for k in fc.keyframe_points: k.interpolation="LINEAR"
def hide(o,rngs):
    for t in [-1]+[x for r in rngs for x in r]:
        h=not any(a<=t<b for a,b in rngs)
        for q in [o]+list(o.children_recursive): q.hide_render=h; q.keyframe_insert("hide_render",frame=round(t*FPS) if t>=0 else -1)
hide(A,[(-2,4.6),(24.7,99)]); hide(B,[(3.7,8.0)]); hide(C,[(7.2,18.7)]); hide(D,[(17.85,25.6)])
e=sc.eevee; sc.render.engine="BLENDER_EEVEE"; sc.render.resolution_x,sc.render.resolution_y=1080,1920; sc.render.fps=FPS; sc.frame_start,sc.frame_end=0,NF-1
e.taa_render_samples=12; e.use_gtao=False; e.gtao_distance=.5; e.gtao_factor=1.2; e.use_soft_shadows=False; e.shadow_cascade_size="1024"; e.use_motion_blur=True; e.motion_blur_shutter=.5; e.motion_blur_steps=1; e.motion_blur_max=40; e.use_bloom=True; e.bloom_intensity=.045; e.bloom_threshold=.95; e.bloom_radius=5.5
sc.view_settings.view_transform="Standard"; sc.render.image_settings.file_format="JPEG"; sc.render.image_settings.quality=96; sc.render.use_persistent_data=True
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=P+"film.blend"); print("SAVED",len(bpy.data.objects))
