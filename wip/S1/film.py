P="/home/claude/ngiung/"; exec(open(P+"base.py").read().replace("TOTAL=32.0","TOTAL=28.7"))
import dyn as Y; rng=np.random.default_rng(3); mj=lambda x:float(Y.mj(x)); K_="/home/claude/idn/kit/indo-diorama-shorts/scripts/world_film/"
s35=open(K_+"ex35_angin/film.py").read(); exec(s35[s35.index("def rimmat"):s35.index("mBLK=rimmat")]); SRC=open(K_+"ex31_nyamuk/film.py").read(); exec(s35[s35.index("mBLK=rimmat"):s35.index("# ---- hand: skin")])
s38=open(K_+"ex38_gatal/film.py").read(); exec(s38[s38.index("def anim(o"):s38.index("# ---- timeline functions")]); exec(s38[s38.index("def bmpn"):s38.index("mTOP=rimmat")]); exec(s38[s38.index("def cloud"):s38.index("mSAL=")].replace("subdivisions=2","subdivisions=1"))
from mathutils.bvhtree import BVHTree
def neigh(v,f):
    E=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]); c=np.bincount(E[:,0],minlength=len(v))[:,None]
    def lap(x): return np.stack([np.bincount(E[:,0],weights=x[E[:,1],i],minlength=len(v)) for i in range(x.shape[1])],1)/np.maximum(c,1)
    return lap
def load(n,loc,flt=None):
    z=np.load(P+n+".npz"); v=z["v"].astype(float)+np.array(loc); f=z["f"][:,::-1]
    if flt: f=f[flt(v)[f].all(1)]; ix=np.unique(f); m=-np.ones(len(v),int); m[ix]=np.arange(len(ix)); v=v[ix]; f=m[f]
    return v,f
def skinobj(n,v,f,m,it=12,k=.10,extra={}):
    me=bpy.data.meshes.new(n); me.from_pydata(v.tolist(),[],f.tolist()); me.update(); o=smooth(obj(n,me,m)); nr=np.empty(len(v)*3,np.float32); me.vertices.foreach_get("normal",nr); nr=nr.reshape(-1,3); lap=neigh(v,f); q=v.copy()
    for _ in range(it): q=lap(q)
    cav=np.clip(((q-v)*nr).sum(1)/k,0,1)
    for a,w in dict(cav=cav,**extra).items(): me.attributes.new(a,"FLOAT","POINT").data.foreach_set("value",np.asarray(w,np.float32))
    return o
# ---- skin
def skin(name,sc_=1.):
    M=rimmat(name,"#94583F","#E08A66",.47,.12,3.0,.08); t=NT(M.node_tree); b=M.node_tree.nodes["Principled BSDF"]; tc=t.n("ShaderNodeTexCoord").outputs["Object"]; at=lambda n:t.n("ShaderNodeAttribute",attribute_name=n).outputs["Fac"]
    c=t.mix(t.srange(noise(t,tc,.35),.35,.7),lin("#8A5440"),lin("#B07A60")); c=t.mix(t.math("MULTIPLY",t.srange(noise(t,tc,1.1),.45,.75),.35),c,lin("#A04A3E")); po=t.srange(voro(t,tc,7.*sc_),.02,.16,1.,0.); c=t.mix(t.math("MULTIPLY",po,.35),c,lin("#5A2416")); c=t.mix(t.math("MULTIPLY",at("cav"),.7),c,lin("#3A0E0A")); c=t.mix(t.math("MULTIPLY",at("lip"),.6),c,lin("#8E2E2C")); c=t.mix(t.math("MULTIPLY",at("hair"),.93),c,lin("#0B0708")); c=t.mix(t.math("MULTIPLY",at("nail"),.6),c,lin("#E8B8A4")); t.l.new(c,b.inputs["Base Color"])
    ln=t.srange(voro(t,tc,2.6*sc_,"DISTANCE_TO_EDGE"),0.,.08,1.,0.); h=t.math("SUBTRACT",t.math("MULTIPLY",noise(t,tc,9.),.35),t.math("ADD",t.math("MULTIPLY",ln,.07),t.math("MULTIPLY",po,.7))); t.l.new(bmpn(t,h,.35,.03),b.inputs["Normal"])
    old=b.inputs["Emission Color"].links[0].from_socket; hot=t.n("ShaderNodeValue",name="HOT"); hot.outputs[0].default_value=0
    e=t.mix(t.math("MULTIPLY",at("thin"),.35),old,lin("#FF2A12")); e=t.mix(t.math("MULTIPLY",at("canal"),hot.outputs[0]),e,lin("#7CC8FF")); t.l.new(e,b.inputs["Emission Color"]); t.l.new(t.math("ADD",.10,t.math("ADD",t.math("MULTIPLY",at("thin"),.03),t.math("MULTIPLY",t.math("MULTIPLY",at("canal"),hot.outputs[0]),1.1))),b.inputs["Emission Strength"]); return M
mSKN=skin("skn")
def hairw(v):   # hair region, 0..1
    x,y,z=v[:,0],np.abs(v[:,1]),v[:,2]; ln=np.interp(x,[-9,-7.6,-5.6,-4.2,-3.2,-2.4,-1.4,-.9,2.2,3.2,5,9],[14,9.2,7.6,6.2,4.9,4.3,4.2,4.4,4.0,-2.,-5.8,-6.5]); ln=ln+.35*np.sin(x*3.1)+.0*y; return Y.ss((z-ln)/.9)
E0=np.array([0,-6.55,0])
hv,hf=load("head",(0,0,0),lambda v:~((np.abs(v[:,0]-.2)<2.85)&(np.abs(v[:,2])<3.75)&(v[:,1]<-3)))
lip=np.exp(-(((hv[:,0]+10.2)/1.1)**2+((hv[:,2]+5.35)/.95)**2+(hv[:,1]/2.3)**4))
HD=skinobj("head",hv,hf,mSKN,12,.10,dict(lip=lip,hair=hairw(hv)))
ev,ef=load("ear",E0,lambda v:(np.abs(v[:,0]-.2)<3.3)&(np.abs(v[:,2])<4.2)&(v[:,1]<-3.5)); el=ev-E0; ev[:,1]+=.03*Y.ss(np.maximum((np.abs(ev[:,0]-.2)-2.1)/.75,(np.abs(ev[:,2])-3.0)/.75)); w_=-(el[:,1]+.0)
EA=skinobj("ear",ev,ef,mSKN,40,.09,dict(thin=np.clip((w_-.75-.25*(el[:,0]))/.55,0,1)*(np.hypot(el[:,0]-.3,(el[:,2]-.3)*.75)>1.15),canal=np.exp(-(((el[:,0]+.05)/1.15)**2+((el[:,2]+.35)/1.25)**2)**1.4)*(w_<1.05),hair=hairw(ev)*(w_<.15)))
anim(mSKN.node_tree,'nodes["HOT"].outputs[0].default_value',[max(ss((t-.45)/.3)*(1-ss((t-1.5)/.5)),ss((t-15.5)/.4)*(1-ss((t-17.1)/.6)),ss((t-28.4)/.3))*(.62+.38*math.sin(2*math.pi*t/.32)) if t<28 else 0. for t in TT],0)
fv,ff=load("foot",(0,0,Y.FZ)); fl=fv-np.array([0,0,Y.FZ]); nl=sum(np.exp(-((((fl[:,0]-x1-.55)/(r_*.75))**2+((fl[:,1]-y)/(r_*.72))**2)**2))*(fl[:,2]>r_*1.25) for y,x1,r_ in ((-2.25,-14.2,1.12),(-.35,-14.5,.78),(1.05,-13.7,.72),(2.25,-12.6,.68),(3.3,-11.3,.64)))
mSKF=skin("sknf",.9); FO=skinobj("foot",fv,ff,mSKF,12,.10,dict(nail=np.clip(nl,0,1)))
f2=obj("foot2",FO.data,None,None,(3.5,15,2*0)); f2.scale=(1,-1,1)
bv,bf=load("body",(0,0,0)); mTEE=rimmat("tee","#0C0E16","#5A78A8",.8,0,2.6,.20); t=NT(mTEE.node_tree); b=mTEE.node_tree.nodes["Principled BSDF"]; tc=t.n("ShaderNodeTexCoord").outputs["Object"]; t.l.new(bmpn(t,noise(t,tc,6.),.35,.06),b.inputs["Normal"]); skinobj("body",bv,bf,mTEE)
torus("collar",5.75,.42,mTEE,None,(2.75,0,-18.0),(0,-.10,0)); torus("collar2",6.0,.75,mTEE,None,(2.8,0,-18.75),(0,-.10,0))
for y in (-7.5,8): lathe(f"leg{y}",[(5.3,Y.FZ+13),(5.6,Y.FZ+12.8),(5.75,Y.FZ+13.2),(5.7,Y.FZ+15),(6.2,Y.FZ+30),(8.6,-55),(9.,-48)],mTEE,None,(3.2 if y<0 else 6.7,0 if y<0 else 15,0),n=64)
flr=lathe("floor",[(0,0),(260,0)],mat("flr","#0A0C12",.30,0,.6),None,(0,0,Y.FZ-.02),n=64)
# ---- hair, brows, lashes
tree=BVHTree.FromPolygons(hv.tolist(),hf.tolist()); mHAR=rimmat("har","#08060A","#86A8D8",.45,.15,2.2,.14)
def strands(name,roots,dirs,L,rad,lift,m=mHAR,seg=4):
    n=len(roots); s=np.linspace(0,1,seg); nr=dirs[1]; fl=dirs[0]; pts=roots[:,None]+(L[:,None,None]*s[None,:,None])*fl[:,None]+(lift*L)[:,None,None]*(np.sin(s*2.1)[None,:,None])*nr[:,None]
    a=np.cross(fl,nr); a/=np.linalg.norm(a,axis=1)[:,None]+1e-9; ca=[(math.cos(q),math.sin(q)) for q in (0,2.094,4.189)]; R=(rad*(1-.8*s))[None,:,None]
    v=np.stack([pts+R*(c*a[:,None]+q*nr[:,None]) for c,q in ca],2).reshape(-1,3); f=[]; i=np.arange(n)[:,None,None]*seg*3+np.arange(seg-1)[None,:,None]*3+np.arange(3)[None,None]; j=np.arange(n)[:,None,None]*seg*3+np.arange(seg-1)[None,:,None]*3+((np.arange(3)+1)%3)[None,None]
    return pyd(name,v.tolist(),np.stack([i,j,j+3,i+3],-1).reshape(-1,4).tolist(),m)
okf=((-(ev[:,1]+6.55)<.15)&((np.abs(ev[:,0]-.2)<2.85)&(np.abs(ev[:,2])<3.75)))[ef].all(1); tri=np.concatenate([hv[hf],ev[ef[okf]]]); nrm=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]); ar=np.linalg.norm(nrm,axis=1); nrm/=ar[:,None]+1e-9
pr=ar*(hairw(tri.mean(1))>.35)*(tri.mean(1)[:,1]<2.5); pr*=1; pr/=pr.sum(); NH=14000; q=rng.choice(len(tri),NH,p=pr); u=rng.random((NH,2)); u=np.where(u.sum(1)[:,None]>1,1-u,u); ro=tri[q,0]+(tri[q,1]-tri[q,0])*u[:,:1]+(tri[q,2]-tri[q,0])*u[:,1:]; nn=nrm[q]
if (nn*(ro-np.array([1,0,3]))).sum()<0: nn=-nn
cr=np.array([3.4,0,10.8]); tan=ro-cr; tan=tan*np.array([.5,.8,1])+np.array([.9,0,-1.2]); kz=Y.ss((ro[:,2:]-6.5)/6.5); tan=tan/np.linalg.norm(tan,axis=1)[:,None]*(1-kz)+np.array([-.75,-.55,-.1])*kz; tan+=rng.normal(size=(NH,3))*.45*np.linalg.norm(tan,axis=1)[:,None]*.55; tan-=nn*(tan*nn).sum(1)[:,None]; tan/=np.linalg.norm(tan,axis=1)[:,None]+1e-9
Lh=np.interp(ro[:,2],[-6,-1,5,10],[.35,.55,1.2,2.3])*rng.uniform(.7,1.2,NH)*np.clip(hairw(ro),.4,1); strands("hair",ro,(tan,nn),Lh,.042,.42)
def onhead(p): c,n_,_,_=tree.find_nearest(Vector(p)); return np.array(c),np.array(n_)*(1 if n_.dot(Vector(p)-Vector((0,0,2)))>0 else -1)
R_=[];N_=[];T_=[]
for i in range(420): k=rng.random(); p=np.array([-10.2,-1.0,3.75])*(1-k)+np.array([-7.4,-5.4,4.05])*k+np.array([-.6,-.5,.55*math.sin(math.pi*k)+rng.normal(0,.17)*(1.2-.8*k)]); c,n_=onhead(p); R_.append(c); N_.append(n_); d=np.array([.62,-.75,.28-.35*k])+rng.normal(0,.16,3); d-=n_*d.dot(n_); T_.append(d/np.linalg.norm(d))
strands("brow",np.array(R_),(np.array(T_),np.array(N_)),rng.uniform(.5,.85,420),.032,.25)
R_=[];N_=[];T_=[]
for i in range(80): k=.16+.84*i/79; c,n_=onhead(np.array([-9.3,-2.0,.95])*(1-k)+np.array([-8.4,-4.5,1.2])*k); R_.append(c); N_.append(np.array([0,0,1.])); d=np.array([-.85,-.45-.4*k,-.38])+rng.normal(0,.07,3); T_.append(d/np.linalg.norm(d))
strands("lash",np.array(R_),(np.array(T_),np.array(N_)),rng.uniform(.55,.8,80),.026,-.18)
# ---- mosquitoes
MOS.clear(); MA=mosquito("ma",MHI,None,1.); MB=mosquito("mb",MHI,None,1.)
c_,n_,_,_=BVHTree.FromPolygons(fv.tolist(),ff.tolist()).ray_cast(Vector((-4.6,-2.2,Y.FZ+20)),Vector((0,0,-1))); SITP=c_+Vector((0,0,1.02)); QS=look(math.radians(150),.18)
for M_,pf,sf,yb in ((MA,Y.pa,Y.sA,0),(MB,Y.pb,lambda t:1.15-.25*Y.land(t),1)):
    Lc,Qs=[],[]
    for x in TT:
        p=Vector(pf(x)); d_=Vector((pf(x+.12)-pf(x-.12))/.24); k=ss(d_.length/9)
        if yb: k*=1-Y.land(x); p=p.lerp(SITP,Y.land(x))
        if d_.length>1e-3 and abs(d_.x)+abs(d_.y)>1e-3: yw=math.atan2(d_.y,d_.x)
        else: yw=0
        near=max(1-ss((x-1.3)/.5),ss((x-15.3)/.4)*(1-ss((x-17)/.5)),ss((x-28.1)/.5)); rest=look(math.radians(-28 if near>.1 else 155+15*math.sin(x)) if not 10.3<x<13.2 else math.radians(-35+8*math.sin(x*1.3)),.10+.08*math.sin(x*2.1),.08*math.sin(x*2.7)); 
        if yb: rest=QS
        Lc.append(p); Qs.append(rest.slerp(look(yw,.12*clamp(-d_.z/12,-1,1),0),k))
    A_=np.array([tuple(q) for q in Qs])
    for i in range(1,len(A_)): A_[i]*=1 if A_[i]@A_[i-1]>=0 else -1
    g_=np.exp(-.5*(np.arange(-9,10)/3.)**2); g_/=g_.sum(); A_=np.stack([np.convolve(np.pad(A_[:,i],9,mode="edge"),g_,"valid") for i in range(4)],1); A_/=np.linalg.norm(A_,axis=1)[:,None]
    anim(M_,"location",Lc); anim(M_,"rotation_quaternion",A_); anim(M_,"scale",[(sf(x),)*3 for x in TT])
slow=lambda x:ss((x-11.0)/.5)*(1-ss((x-12.6)/.5))
wp=np.cumsum([(11.7-7.5*slow(x))/FPS for x in TT])
for (r_,w_,h_),yb in zip(MOS,(0,1)):
    for o,y in w_:
        rot=[]
        for x,ph in zip(TT,wp): s_=Y.land(x) if yb else 0; a=(.22+.66*math.sin(2*math.pi*(ph+h_)))*(1-s_)+.10*s_; rot.append((y*a,.12*math.cos(2*math.pi*(ph+h_))*(1-s_),y*(.28+.90*s_)))
        anim(o,"rotation_euler",rot)
# ---- sound rings: same reach (9 cm) everywhere, so they only arrive when the mosquito is near
RCH=9.0; mRG=bpy.data.materials.new("rg"); mRG.use_nodes=True; t=NT(mRG.node_tree); mRG.node_tree.nodes.clear(); mRG.blend_method="BLEND"; mRG.shadow_method="NONE"; mRG.show_transparent_back=True; e_=t.n("ShaderNodeEmission"); e_.inputs[0].default_value=(*lin("#8CD0FF"),1); oi=t.n("ShaderNodeObjectInfo"); sx=t.n("ShaderNodeSeparateXYZ"); t.l.new(oi.outputs["Color"],sx.inputs[0]); t.l.new(sx.outputs[0],e_.inputs[1]); ad=t.n("ShaderNodeAddShader"); t.l.new(t.n("ShaderNodeBsdfTransparent").outputs[0],ad.inputs[0]); t.l.new(e_.outputs[0],ad.inputs[1]); t.l.new(ad.outputs[0],t.n("ShaderNodeOutputMaterial").inputs[0])
def rings(tag,pf,on,dt=.32,life=1.28,n=4):
    for i in range(n):
        o=torus(f"rg{tag}{i}",1,.008,mRG,None,(0,0,0),(math.pi/2,0,0),n=128); S=[];L=[];C=[]
        for x in TT:
            j=math.floor((x-i*dt)/(n*dt)); t0=j*n*dt+i*dt; u=(x-t0)/life; R=.5+(RCH-.5)*u; a=on(t0+.05)*(1-u)**1.5*ss(u/.08)
            S.append((R,)*3); L.append(tuple(pf(max(t0,-.03)))); C.append((1.5*a,1,1,1))
        anim(o,"scale",S); anim(o,"location",L); anim(o,"color",C); o.visible_shadow=False
rings("a",Y.pa,lambda t:1. if (t<2.2 or 10.6<t<21.2 or t>27.6) else (.55 if 4.5<t<=10.6 else 0.)); rings("b",Y.pb,lambda t:1. if 21.3<t<25.4 else 0.)
# ---- finger swats and misses
with bpy.data.libraries.load(P+"finger.blend") as (a_,b_l): b_l.objects=[n_ for n_ in a_.objects if n_.startswith(("FINGER","nl"))]
for o in b_l.objects: col.objects.link(o)
fg=[o for o in b_l.objects if o.name.startswith("FINGER")][0]; print("FDIM",fg.dimensions[:]); FS=1.75/fg.dimensions[0]; fg.scale=(FS,)*3; fg.rotation_mode="QUATERNION"; fg.location=(0,0,0)
az=Vector((.52,-.42,-.74)).normalized(); ny=Vector((-.5,-.75,.1)); ny=(ny-az*ny.dot(az)).normalized(); nxv=ny.cross(az); fg.rotation_quaternion=Matrix((nxv,ny,az)).transposed().to_quaternion(); FT=empty("ftip"); fg.parent=FT; TP=Vector((-1.75,-9.0,.55)); anim(FT,"location",[TP+az*(17*(1-mj((x-.98)/.55)*(1-mj((x-1.85)/.75))))+Vector((0,0,.0)) for x in TT])
for m in fg.data.materials:
    m.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value=.12
    if "ail" not in m.name:
        t=NT(m.node_tree); b=m.node_tree.nodes["Principled BSDF"]; q=b.inputs["Base Color"]
        if q.links: t.l.new(t.mix(.6,q.links[0].from_socket,lin("#8A5440")),q)
# ---- breath
mBR=rimmat("mbr","#E01424","#FF8A70",.3,.6,1.6,1.1,.5); cl=cloud("br",Y.N,mBR); v_=np.array([v.co[:] for v in cl.data.vertices[-2:]]); cl.data.vertices[-2].co=(-80,-40,-40); cl.data.vertices[-1].co=(30,40,60)
exec(open(P+"world.py").read()); import dyn as Y
for n_,c in ((CA,"#141522"),(CB,"#020306")): n_.outputs[0].default_value=(*lin(c),1)
b2.inputs[1].default_value=.30
def light(n,typ,loc,e,size,c=(1,1,1),sh=False):
    d=bpy.data.lights.new(n,typ); d.energy=e; d.color=c; d.angle=size; d.use_shadow=sh; o=bpy.data.objects.new(n,d); col.objects.link(o); o.rotation_euler=(-Vector(loc)).to_track_quat("-Z","Y").to_euler(); return d
light("key","SUN",(-7,-5,7),2.3,math.radians(5),(1,.89,.78),True); light("ice","SUN",(7,3.5,5),2.4,.1,(.35,.62,1)); light("red","SUN",(-5,5,-2.5),1.1,.1,(1,.12,.08)); light("fill","SUN",(3,-8,-2),.22,.1,(.5,.65,1))
c0=((-4.6,-26.0,2.2),(-.75,-7.5,1.35),40)
CAM=[(0,*c0),(1.6,(-3.8,-25.2,1.9),(-.75,-7.5,1.25),40),(3.6,(-35,-42,4),(-9.5,-1,1.2),40),(5.1,(-37,-44,2),(-14,-2,1.0),40),(6.5,(-46,-36,-1),(-34,-7,-1.6),40),(7.7,(-41,-36,0),(-28.5,-7,-.8),40),(9.2,(-31,-45,1.5),(-17.5,-5,.6),40),(10.4,(-24,-34,5),(-15.5,-7,4.4),40),(11.3,(-20.6,-21.5,6.6),(-16,-9.2,5.7),40),(12.6,(-19.4,-22.5,6.4),(-16.2,-9.3,5.8),40),(14.0,(-18,-81,5),(-14,-7,4.6),40),(14.6,(-17,-78,5),(-13.4,-7,4.4),40),(15.9,(-4.8,-26,2.0),(-.75,-7.5,1.3),40),(17.0,(-4.0,-24.6,1.8),(-.7,-7.5,1.2),40),(18.5,(-14,-65,4),(-6.5,-5,3.0),40),(20.6,(-18,-61,4),(-6.8,-5,3.0),40),(22.3,(-17,-50,Y.FZ+15),(-3.2,0,Y.FZ+9.2),40),(24.3,(-21,-44,Y.FZ+14),(-3.6,0,Y.FZ+8.4),40),(26.4,(-19,-26,Y.FZ+16),(-5.0,-1.5,Y.FZ+9.2),40),(TOTAL,*c0)]
exec(open(P+"camk.py").read()); RA=np.array([[*a,*b_] for a,b_,_ in [camk((f%NF)/FPS) for f in range(NF)]]); gk_=np.exp(-.5*(np.arange(-12,13)/4.)**2); gk_/=gk_.sum(); SM=np.stack([np.convolve(np.pad(RA[:,k],12,mode="wrap"),gk_,"valid") for k in range(6)],1); cd.lens=40; cd.clip_start=1.; cd.clip_end=600; cq=[]; cl=[]
for f in range(-1,NF+1): c,g_=Vector(SM[f%NF][:3]),Vector(SM[f%NF][3:]); cl.append(c); cq.append((g_-c).to_track_quat("-Z","Y"))
for a,b_ in zip(cq,cq[1:]): b_.make_compatible(a)
anim(cam,"location",cl); anim(cam,"rotation_quaternion",cq)
def hide(o,rngs):
    for q in [o]+list(o.children_recursive):
        for t_ in [-1/30]+[x for r_ in rngs for x in r_ if x>=0]: q.hide_render=not any(a<=t_<b_ for a,b_ in rngs); q.keyframe_insert("hide_render",frame=round(t_*FPS))
hide(FT,[(.9,2.8)]); hide(MA,[(-1,21.9),(27.2,99)]); hide(MB,[(20.9,28.0)])
# neutral ear side of the shin/legs only matters below the chest
for n_ in ("hair","head","ear","brow","lash","br"): hide(bpy.data.objects[n_],[(-1,21.5),(27.0,99)])
for n_ in ("foot","foot2"): hide(bpy.data.objects[n_],[(21.0,27.9)])
for n_,k in (("head",.28),("ear",.34),("body",.2),("foot",.30),(fg.name,.25)):
    o=bpy.data.objects[n_]; m=o.modifiers.new("d","DECIMATE"); m.ratio=k; bpy.context.view_layer.update(); hr=o.hide_viewport; me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); old=o.data; o.data=me; print("DEC",n_,len(me.vertices),[a.name for a in me.attributes][:9])
    if n_=="foot": bpy.data.objects["foot2"].data=me
hide(bpy.data.objects["body"],[(1.9,14.9),(17.2,27.95),(28.05,28.6)] and [(1.9,15.1),(17.1,99)]); hide(bpy.data.objects["br"],[(2.0,15.2),(17.1,21.5)])
for n_ in ("leg-7.5","leg8"): hide(bpy.data.objects[n_],[(20.8,28.2)])
e=sc.eevee; sc.render.engine="BLENDER_EEVEE"; sc.render.resolution_x,sc.render.resolution_y=1080,1920; sc.render.fps=FPS; sc.frame_start,sc.frame_end=0,NF-1
e.taa_render_samples=6; e.use_gtao=True; e.gtao_distance=1.6; e.use_soft_shadows=True; e.shadow_cascade_size="2048"; e.use_motion_blur=True; e.motion_blur_shutter=.5; e.motion_blur_steps=1; e.motion_blur_max=40; e.use_bloom=True; e.bloom_intensity=.05; e.bloom_threshold=.9; e.bloom_radius=5.5
sc.view_settings.view_transform="Standard"; sc.render.image_settings.file_format="JPEG"; sc.render.image_settings.quality=96; sc.render.use_persistent_data=True
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=P+"film.blend"); print("SAVED",len(bpy.data.objects))
