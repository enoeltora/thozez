P="/home/claude/gatal/"; exec(open(P+"base.py").read())
from dots import *; import dots as DT
rng=np.random.default_rng(3); ss=lambda x:(lambda u:u*u*(3-2*u))(clamp(x)); mj=lambda x:(lambda u:u*u*u*(10-15*u+6*u*u))(clamp(x)); K_="/home/claude/idn/kit/indo-diorama-shorts/scripts/world_film/"
# ---- mosquito and rim materials from ex35/ex31
s35=open(K_+"ex35_angin/film.py").read(); exec(s35[s35.index("def rimmat"):s35.index("mBLK=rimmat")]); SRC=open(K_+"ex31_nyamuk/film.py").read(); exec(s35[s35.index("mBLK=rimmat"):s35.index("# ---- hand: skin")])
kf=lambda o,p,f:o.keyframe_insert(p,frame=f)
def anim(o,path,vals,idx=None):   # bulk keys, one per frame -1..NF
    vals=np.asarray(vals,float); vals=vals[:,None] if vals.ndim==1 else vals; o.animation_data_create(); 
    if not o.animation_data.action: o.animation_data.action=bpy.data.actions.new(o.name)
    for i in range(vals.shape[1]):
        fc=o.animation_data.action.fcurves.new(path,index=(i if idx is None else idx)); fc.keyframe_points.add(len(vals)); c=np.empty(len(vals)*2); c[0::2]=np.arange(-1,NF+1); c[1::2]=vals[:,i]; fc.keyframe_points.foreach_set("co",c); fc.keyframe_points.foreach_set("interpolation",[1]*len(vals)); fc.update()
TT=[f/FPS for f in range(-1,NF+1)]
# ---- timeline functions
def bump(t): return ss((t-1.25)/1.1)*(1-ss((t-2.95)/.75))+ss((t-11.2)/1.5)*(1-ss((t-22.7)/1.3))*(1+.13*ss((t-17)/2))
def flush(t): return .9*ss((t-1.2)/.9)*(1-ss((t-2.95)/.75))+(.75*ss((t-10.6)/1.8)+.45*ss((t-16.4)/2.2))*(1-ss((t-22.6)/1.4))
def press(t): return ss((t-15.95)/.35)*(1-ss((t-19.05)/.5))
BH,BW=1.05,1.55
def dispz(x,y,z): return BH*np.exp(-((x/BW)**2+((y-.2)/BW)**2)**1.15)*np.exp(np.minimum(z,0)/1.5)
def dispp(x,y,z): return -.34*np.exp(-(((x-.0)/.95)**2+((y-.35)/.6)**2))*np.exp(np.minimum(z,0)/1.0)
def keys(o,V,R):       # V vertices, R root points (hairs move as a whole)
    o.shape_key_add(name="Basis")
    for n,fn,tm in (("b",dispz,bump),("p",dispp,press)):
        k=o.shape_key_add(name=n); q=V.copy(); q[:,2]+=fn(R[:,0],R[:,1],R[:,2]); k.slider_max=2; k.data.foreach_set("co",q.astype(np.float32).ravel())
        anim_key(o,n,[tm(t) for t in TT])
def anim_key(o,n,v): sk=o.data.shape_keys; anim(sk,f'key_blocks["{n}"].value',v,0)
def surf(t,x,y): return float(bump(t)*dispz(x,y,0.)+press(t)*dispp(x,y,0.))
def grid(nx,ny): i=np.arange(nx-1)[:,None]*ny; j=np.arange(ny-1)[None]; return np.stack([i+j,i+ny+j,i+ny+j+1,i+j+1],-1).reshape(-1,4)
# ---- skin top
sx_=lambda n,a,k:a*np.sinh(np.linspace(-1,1,n)*k)/math.sinh(k)
X=sx_(240,13,1.6); Yy=13*np.linspace(0,1,130)**1.7; GX,GY=np.meshgrid(X,Yy,indexing="ij"); hz=lambda x,y:.05*np.sin(x*.9+y*.4)+.04*np.sin(y*1.3-x*.3)-.012*y**2
V=np.stack([GX,GY,hz(GX,GY)],-1).reshape(-1,3)
def bmpn(t,h,s,d,prev=None):
    b=t.n("ShaderNodeBump"); b.inputs["Strength"].default_value=s; b.inputs["Distance"].default_value=d; t.l.new(h,b.inputs["Height"]); 
    if prev: t.l.new(prev,b.inputs["Normal"])
    return b.outputs[0]
def noise(t,v,sc,det=3.): q=t.n("ShaderNodeTexNoise"); q.inputs["Scale"].default_value=sc; q.inputs["Detail"].default_value=det; t.l.new(v,q.inputs["Vector"]); return q.outputs["Fac"]
def voro(t,v,sc,f="F1"): q=t.n("ShaderNodeTexVoronoi",feature=f); q.inputs["Scale"].default_value=sc; t.l.new(v,q.inputs["Vector"]); return q.outputs["Distance"]
mTOP=rimmat("top","#B4704E","#FF9A6A",.40,.22,3.2,.10); t=NT(mTOP.node_tree); b=mTOP.node_tree.nodes["Principled BSDF"]; tc=t.n("ShaderNodeTexCoord").outputs["Object"]; at=lambda n:t.n("ShaderNodeAttribute",attribute_name=n).outputs["Fac"]
FL=t.n("ShaderNodeValue",name="FL"); ln=t.srange(voro(t,tc,1.7,"DISTANCE_TO_EDGE"),0.,.10,1.,0.); po=t.srange(voro(t,tc,5.2),.02,.13,1.,0.); n1=noise(t,tc,.9)
c=t.mix(t.srange(n1,.35,.7),lin("#A4603F"),lin("#C98462")); c=t.mix(t.math("MULTIPLY",ln,.35),c,lin("#6E2E1E")); c=t.mix(t.math("MULTIPLY",po,.6),c,lin("#4A1B12")); c=t.mix(t.math("MULTIPLY",at("fl"),FL.outputs[0]),c,lin("#D0141C")); t.l.new(c,b.inputs["Base Color"])
h=t.math("SUBTRACT",t.math("MULTIPLY",noise(t,tc,9.),.3),t.math("ADD",t.math("MULTIPLY",ln,.8),po)); t.l.new(bmpn(t,h,.55,.05),b.inputs["Normal"])
top=pyd("top",V.tolist(),grid(240,130).tolist(),mTOP); top.data.attributes.new("fl","FLOAT","POINT").data.foreach_set("value",np.exp(-((V[:,0]/2.1)**2+((V[:,1]-.2)/2.1)**2)).astype(np.float32)); keys(top,V,np.c_[V[:,:2],np.zeros(len(V))]); anim(mTOP.node_tree,'nodes["FL"].outputs[0].default_value',[flush(t_) for t_ in TT],0)
# ---- hairs
B=MB_(); R=[]
for i in range(150):
    x=rng.uniform(-8,8); y=.10+9*rng.random()**1.5
    if abs(x)<.45 and y<1.4: continue
    L=rng.uniform(.8,1.7); a=rng.normal(.5,.35); z=float(hz(x,y)); p=[(x,y,z-.05),(x+.12*L*math.cos(a),y+.05,z+.35*L),(x+.42*L*math.cos(a),y+.15*math.sin(a),z+.68*L),(x+.85*L*math.cos(a),y+.3*math.sin(a),z+.86*L)]; n0=len(B.v); B.tube(crv(p,8),[.026*(1-.85*k/8) for k in range(9)],0,5); R+=[(x,y,0)]*(len(B.v)-n0)
hm=bpy.data.meshes.new("hair"); hm.from_pydata(B.v,[],B.f); hr=smooth(obj("hair",hm,rimmat("mhair","#160B08","#C98A5A",.3,.4,2.,.25))); keys(hr,np.array(B.v,float),np.array(R,float))
# ---- cut face with carved channels
NERVE=[[(5.6,-.55,-9.6),(4.3,-.8,-7.4),(3.35,-1.0,-5.2),(2.55,-.62,-3.6),(2.0,-.45,-2.7)]]; nT=NERVE[0][-1]
BRN=[[nT,(1.45,-.45,-2.35),(1.0,-.45,-1.95),tuple(END[0])],[nT,(1.85,-.45,-2.2),(1.6,-.45,-1.75),tuple(END[1])],[nT,(2.3,-.45,-2.3),(2.35,-.45,-1.9),tuple(END[2])],[nT,(2.65,-.45,-2.5),(3.0,-.45,-2.2),tuple(END[3])]]
nx,nz=300,260; X=np.linspace(-13,13,nx) if 0 else sx_(nx,13,1.4); Z=-14*np.linspace(0,1,nz)**1.35; GX,GZ=np.meshgrid(X,Z,indexing="ij"); wo_=.13*np.sin(GX*2.9)+.09*np.sin(GX*6.7+1)+.05*np.sin(GX*13+2); dep=GZ-wo_*np.clip(-GZ/.8,0,1)
yy=.05*np.sin(GX*2.1+GZ*3)+.04*np.sin(GX*5.3-GZ*4.1); chan=lambda d,w,h:h*(lambda u:u*u*(3-2*u))(np.clip(1.35-d/w,0,1))
yy=yy+np.maximum(chan(abs(GZ-zv(GX)),1.0,1.15),np.maximum.reduce([chan(np.hypot(GX-c[0],GZ-c[2]),k*1.12,1.2) for c,k in CELLS])); yy[:,0]=0; yy+=np.clip(-GZ-.05,0,.12)*.0
V=np.stack([GX,yy,GZ+hz(GX,0)*np.exp(GZ)],-1).reshape(-1,3); mCUT=mat("cut","#4A0E16",.42,0,.35); t=NT(mCUT.node_tree); b=mCUT.node_tree.nodes["Principled BSDF"]; tc=t.n("ShaderNodeTexCoord").outputs["Object"]; D=at("dep")
mp=t.n("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(.55,1,3.2); t.l.new(tc,mp.inputs["Vector"]); fib=noise(t,mp.outputs[0],2.4,5.); ce=t.srange(voro(t,tc,6.5,"DISTANCE_TO_EDGE"),0,.09,1.,0.); fe=t.srange(voro(t,tc,1.15,"DISTANCE_TO_EDGE"),0,.12,1.,0.)
der=t.mix(t.srange(fib,.38,.66),lin("#2E060C"),lin("#7C1A24")); epi=t.mix(t.math("MULTIPLY",ce,.75),t.mix(t.srange(D,-.95,-.2),lin("#7E2A20"),lin("#C06A48")),lin("#4A130E")); cor=lin("#E0B48C"); fat=t.mix(fe,t.mix(noise(t,tc,1.3),lin("#A86A1E"),lin("#D69A3C")),lin("#3E1408"))
c=t.mix(t.srange(D,-1.02,-.93),der,epi); c=t.mix(t.srange(D,-.20,-.15),c,cor); c=t.mix(t.srange(D,-8.3,-8.5),c,fat); c=t.mix(t.math("MULTIPLY",t.srange(D,-1.12,-1.0),t.srange(D,-.90,-.98)),c,lin("#1C0406")); DD=t.n("ShaderNodeSeparateXYZ"); t.l.new(tc,DD.inputs[0]); c=t.mix(t.srange(DD.outputs[1],.2,1.0),c,lin("#140206")); t.l.new(c,b.inputs["Base Color"])
hh=t.math("ADD",t.math("MULTIPLY",fib,.9),t.math("MULTIPLY",ce,t.math("MULTIPLY",t.srange(D,-1.02,-.93),-.35))); t.l.new(bmpn(t,hh,.6,.09),b.inputs["Normal"])
cut=pyd("cut",V.tolist(),grid(nx,nz)[:,::-1].tolist(),mCUT); cut.data.attributes.new("dep","FLOAT","POINT").data.foreach_set("value",dep.astype(np.float32).ravel()); keys(cut,V,np.c_[V[:,0],np.zeros(len(V)),V[:,2]])
# ---- collagen strands
B=MB_()
for i in range(95):
    x=rng.uniform(-9,9); z=rng.uniform(-8.0,-1.5); L=rng.uniform(1.6,4.); s_=rng.normal(0,.22); p=[(x+L*(u-.5),float(-.03+.02*rng.normal()),z+s_*L*(u-.5)+.10*math.sin(u*5+i)) for u in np.linspace(0,1,7)]
    if any(abs(q[2]-float(zv(q[0])))<1.15 or any(math.hypot(q[0]-c[0],q[2]-c[2])<k*1.35 for c,k in CELLS) for q in p): continue
    B.tube(crv(p,16),[.045*math.sin(math.pi*(k+.6)/17.2)+.006 for k in range(17)],0,6)
hm=bpy.data.meshes.new("col"); hm.from_pydata(B.v,[],B.f); smooth(obj("col",hm,rimmat("mcol","#6A1620","#FF6A5A",.35,.4,2.4,.10)))
# ---- vessel
xs=np.linspace(-12,12,200); n=40
def ves(k): 
    v=[]
    for x in xs:
        r_=VR*1.08*(1+k*.42*math.exp(-(x/3.2)**2)); dz=.21*math.cos(.7*x+.5); u=Vector((-dz,0,1)).normalized()
        v+=[(x+u.x*r_*math.sin(a),.10-r_*math.cos(a),float(zv(x))+u.z*r_*math.sin(a)) for a in np.linspace(0,2*math.pi,n,endpoint=False)]
    return v
mVES=glass("ves","#7A0C16","#FF6A60",.20,.92,1.5,.14,.32); ve=pyd("ves",ves(0),[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(199) for j in range(n)],mVES); ve.shape_key_add(name="Basis"); k=ve.shape_key_add(name="w"); k.data.foreach_set("co",np.array(ves(1),np.float32).ravel()); anim_key(ve,"w",[float(wide(t_))/.42 for t_ in TT])
# ---- nerve with travelling pulses
B=MB_(); S=[]; LN=0
def ner(p,r0,r1,s0,rev):
    c_=crv(p,40); L=[0]
    for a,b_ in zip(c_,c_[1:]): L.append(L[-1]+(b_-a).length)
    n0=len(B.v); B.tube(c_,[r0+(r1-r0)*k/40+.018*math.sin(k*1.55) for k in range(41)],0,14); S.extend(np.repeat([s0+(L[-1]-l if rev else l) for l in L],14).tolist()); return L[-1]
for q in BRN: l_=ner(q,.11,.05,0,True)
ner(NERVE[0],.24,.15,1.75,True)
for e_ in END:
    for a in range(5): d=Vector((math.cos(a*1.257+.3)*.22,-.05,.16+.08*math.sin(a*2.1))); n0=len(B.v); B.tube([Vector(e_),Vector(e_)+d*.6,Vector(e_)+d],[.05,.035,.03],0,8); S.extend([0.]*(len(B.v)-n0)); n0=len(B.v); B.ell(Vector(e_)+d,(.055,)*3,0,10); S.extend([0.]*(len(B.v)-n0))
hm=bpy.data.meshes.new("nerve"); hm.from_pydata(B.v,[],B.f); hm.attributes.new("s","FLOAT","POINT").data.foreach_set("value",np.array(S,np.float32)); mNER=rimmat("mner","#8FA6C8","#E6F4FF",.25,.7,1.8,.30); smooth(obj("nerve",hm,mNER)); t=NT(mNER.node_tree); b=mNER.node_tree.nodes["Principled BSDF"]; ph=t.n("ShaderNodeValue",name="PH"); on=t.n("ShaderNodeValue",name="ON")
fr=t.math("FRACT",t.math("SUBTRACT",t.math("DIVIDE",at("s"),2.6),ph.outputs[0])); pu=t.math("MULTIPLY",t.srange(fr,.55,.95),t.srange(fr,1.0,.95)); pk=t.math("MULTIPLY",pu,on.outputs[0]); old=b.inputs["Emission Color"].links[0].from_socket; t.l.new(t.mix(pk,old,lin("#CFEBFF")),b.inputs["Emission Color"]); t.l.new(t.math("ADD",.30,t.math("MULTIPLY",pk,5.)),b.inputs["Emission Strength"])
pon=lambda x:ss((x-13.05)/.35)*(1-.45*ss((x-15.6)/.6)+.45*ss((x-19.6)/.5))*(1-ss((x-22.4)/.8)); anim(mNER.node_tree,'nodes["PH"].outputs[0].default_value',[x*2.0 for x in TT],0); anim(mNER.node_tree,'nodes["ON"].outputs[0].default_value',[pon(x) for x in TT],0)
# ---- guard cells
mMEM=glass("mem","#5E86B8","#D8F0FF",.13,.92,1.7,.10,.45); mNUC=rimmat("nuc","#27408A","#8FC4FF",.3,.6,1.8,.35); mREC=mat("rec","#EAF3FF",.25,0,.6,.45)
def hot(i,x): return ss((x-7.35)/.35)*(1-ss((x-9.4)/.8)) if i==0 else ss((x-16.4)/.4)*(1-ss((x-19.0)/.8))
for i,(c0,k) in enumerate(CELLS):
    E=empty(f"cell{i}",c0); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=5,radius=k)
    for v in bm.verts: d_=v.co.normalized(); v.co*=1+.035*math.sin(d_.x*9+i)*math.sin(d_.z*8+2)+.018*math.sin(d_.y*17+d_.x*13)
    me=bpy.data.meshes.new("mem"); bm.to_mesh(me); bm.free(); o=smooth(obj(f"mem{i}",me,mMEM,E)); front(o,-1.0); sphere(f"nuc{i}",k*.40,mNUC,E,(k*.12,k*.25,-k*.05)); B=MB_()
    for v in REC:
        v=Vector(v); a=v*k*.98; u=v.orthogonal().normalized(); m_=v*k*1.13; B.tube([a,m_],[.022,.020],0,6); [B.tube([m_,m_+(v*.10+u*s_*.085)],[.020,.026],0,6) for s_ in (-1,1)]
    me=bpy.data.meshes.new("rec"); me.from_pydata(B.v,[],B.f); smooth(obj(f"rec{i}",me,mREC,E))
    q=[1+hot(i,x)*(.055*math.sin(x*15)+.05) for x in TT]; anim(E,"scale",np.repeat(np.array(q)[:,None],3,1))
# ---- needle, mosquito
MOS.clear(); MA=mosquito("ma",MHI,None,1.25); mSTY=rimmat("sty","#8C96AC","#FFFFFF",.18,.8,1.6,.5); NE=empty("needle"); lathe("ne",[(0,0),(.055,0),(.050,-.55),(.040,-.93),(0,-1)],mSTY,NE,n=20)
YAW=math.radians(-48); QS=look(YAW,.36); tipL=Vector((1.0,0,-.72))*1.25; HOLE=Vector((.02,-.02,.42)); SIT=HOLE-QS@tipL
W2=lambda t:Vector((.05*math.sin(t*3.1),.04*math.sin(t*2.3+1),.07*math.sin(t*3.7)))
def mpos(t):
    if t<2.9: u=mj((t-.62)/1.35); return SIT+Vector((4.8*u,-1.5*math.sin(math.pi*u*.6),.5*ss((t-.55)/.5)+6.4*u))+W2(t)*ss((t-.6)/.5)
    if t<8: u=1-mj((t-2.75)/1.05); v=mj((t-6.4)/1.2); return SIT+Vector((-3.6*u+4*v,-1.2*u,6.6*u+7*v))
    if t<21: return SIT+Vector((6,0,12))
    a=SIT+Vector((-6.2,-1.,8.6)); b_=Vector((.0,-3.4,4.25)); u=mj((t-22.0)/1.5); v=mj((t-25.35)/1.5); return a.lerp(b_,u).lerp(SIT,v)+W2(t)*(1-ss((t-26.2)/.6))*1.6
def sit(t): return (1-ss((t-.45)/.25)) if t<2.8 else (ss((t-3.6)/.25)*(1-ss((t-6.35)/.25)) if t<10 else ss((t-26.65)/.3))
def ndep(t): return 4.75*(1-mj((t-.12)/.5)) if t<2.8 else (2.75*mj((t-3.75)/.65)*(1-mj((t-5.95)/.45)) if t<10 else 4.75*mj((t-26.6)/.55))
Lc,Qs,Nz=[],[],[]
for t_ in TT:
    p=mpos(t_); d_=(mpos(t_+.1)-mpos(t_-.1))/.2; k=ss(d_.length/3)*(1-sit(t_)); tz=ss((t_-22.6)/.6)*(1-ss((t_-25.5)/.7)); q=QS.slerp(look(YAW,.12,-.5*clamp(d_.x/4,-1,1)),k); q=q.slerp(look(math.radians(-78)+.18*math.sin(t_*2.1),.10,.10*math.sin(t_*2.7)),tz); Lc.append(p); Qs.append(q); tw=p+q@tipL; Nz.append((*(tw+Vector((0,-.05,.06))),max(1e-3,ndep(t_))))
for a,b_ in zip(Qs,Qs[1:]): b_.make_compatible(a)
anim(MA,"location",Lc); anim(MA,"rotation_quaternion",Qs); Nz=np.array(Nz); anim(NE,"location",Nz[:,:3]); anim(NE,"scale",np.stack([np.where(Nz[:,3]>.02,1,1e-3)]*2+[Nz[:,3]],1)); NE.rotation_euler=(.045,0,0)
for r_,w_,h_ in MOS:
    for o,y in w_:
        rot=[]
        for x in TT: s_=sit(x); a=(.22+.62*math.sin(2*math.pi*(11.7*x+h_)))*(1-s_)+.10*s_; rot.append((y*a,.12*math.cos(2*math.pi*(11.7*x+h_))*(1-s_),y*(.28+.90*s_)))
        anim(o,"rotation_euler",rot)
# ---- buzz rings
mRNG=mat("rng","#BFE4FF",.4,0,0,1.6)
for i in range(6):
    o=torus(f"rg{i}",1,.016,mRNG,None,(0,0,0),(math.pi/2,0,0)); s_=[]; l_=[]
    for x in TT:
        t0=23.55+.36*i; u=(x-t0)/1.05; p=mpos(t0); s_.append((.7+2.3*u,)*2+((1-u)*(.7+2.3*u),) if 0<u<1 else (1e-3,)*3); l_.append(tuple(p+Vector((0,.35,.1))))
    anim(o,"scale",s_); anim(o,"location",l_)
# ---- finger
with bpy.data.libraries.load(P+"finger.blend") as (a_,b_l): b_l.objects=[n_ for n_ in a_.objects if n_.startswith(("FINGER","nl"))]
for o in b_l.objects: col.objects.link(o)
fg=[o for o in b_l.objects if o.name.startswith("FINGER")][0]; FS=.62; fg.scale=(FS,)*3; fg.rotation_mode="QUATERNION"; fg.location=(0,0,0)
az=Vector((.50,.34,.79)).normalized(); ny=Vector((-.62,-.70,.42)); ny=(ny-az*ny.dot(az)).normalized(); nxv=ny.cross(az); fg.rotation_quaternion=Matrix((nxv,ny,az)).transposed().to_quaternion()
FT=empty("ftip"); fg.parent=FT; Lf=[]
for x in TT:
    u=mj((x-15.2)/.8)*(1-mj((x-19.05)/1.0)); s_=math.sin(2*math.pi*2.1*(x-16.0))*ss((x-16.)/.25)*(1-ss((x-18.7)/.35)); px=.10+.62*s_; Lf.append((px+4.6*(1-u),.30+1.2*(1-u),surf(x,px,.3)-.06+6.8*(1-u)+.05*abs(s_)))
anim(FT,"location",Lf)
for a_ in (fg,):
    for m in a_.data.materials:
        b=m.node_tree.nodes["Principled BSDF"]; b.inputs["Coat Weight"].default_value=.25
# ---- clouds
def cloud(name,N,m,disc=False):
    bm=bmesh.new()
    if disc:
        bm.free(); pr=[(0,.022),(.045,.028),(.10,.055),(.145,.045),(.16,0),(.145,-.045),(.10,-.055),(.045,-.028),(0,-.022)]; iv=np.array(lvs(pr,12)); fs=[[i*9+j,((i+1)%12)*9+j,((i+1)%12)*9+j+1,i*9+j+1] for i in range(12) for j in range(8)]
    else: bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1); iv=np.array([v.co[:] for v in bm.verts]); fs=[[v.index for v in f.verts] for f in bm.faces]; bm.free()
    me=bpy.data.meshes.new(name); fs=np.array(fs); me.from_pydata(np.tile(iv,(N,1)).tolist()+[(-40,-12,-30),(40,14,30)],[],(fs[None]+np.arange(N)[:,None,None]*len(iv)).reshape(-1,fs.shape[1]).tolist()); return smooth(obj(name,me,m))
mSAL=rimmat("msal","#F09A10","#FFF0A0",.2,.9,1.6,.9,.6); mHIS=rimmat("mhis","#F01020","#FF9A80",.2,.9,1.6,.75,.45); mPLA=rimmat("mpla","#6FB4E6","#F0FAFF",.12,1.,1.5,.6,.4); mRBC=rimmat("mrbc","#B00814","#FF6A50",.26,.6,1.8,.35,.3)
cloud("sal",DT.NS,mSAL); cloud("his",DT.NH,mHIS); cloud("pla",DT.NP,mPLA); cloud("rbc",DT.NB,mRBC,True)
# ---- alarm rings on the bump (payoff)
mALR=mat("alr","#FF2434",.3,0,.4,1.5)
for i in range(4):
    o=torus(f"al{i}",1,.020,mALR); s_=[]
    for x in TT: u=(x-(20.35+.5*i))/1.1; s_.append((.6+2.6*u,.6+2.6*u,(1-u)*1.5) if 0<u<1 else (1e-3,)*3)
    anim(o,"scale",s_); o.location=(0,.2,1.12)
exec(open(P+"world.py").read())
for n_,c in ((CA,"#141420"),(CB,"#020306")): n_.outputs[0].default_value=(*lin(c),1)
b2.inputs[1].default_value=.40
def light(n,typ,loc,e,size,c=(1,1,1),sh=False):
    d=bpy.data.lights.new(n,typ); d.energy=e; d.color=c; d.angle=size; d.use_shadow=sh; o=bpy.data.objects.new(n,d); col.objects.link(o); o.rotation_euler=(-Vector(loc)).to_track_quat("-Z","Y").to_euler(); return d
light("key","SUN",(-6,-7,6.5),2.1,math.radians(6),(1,.90,.80),True); light("ice","SUN",(6,5,6),2.2,.1,(.35,.62,1)); light("red","SUN",(7,1,-2),.8,.1,(1,.13,.08)); light("fill","SUN",(3,-8,-3),.35,.1,(.5,.65,1))
CAM=[(0,(1.7,-13.6,3.3),(-.35,0,1.15),40),(1.3,(1.2,-13.0,2.9),(-.1,0,.95),40),(2.7,(.4,-12.0,1.9),(0,0,.35),40),(4.3,(-.1,-10.4,-.8),(0,0,-1.45),40),(5.9,(-.8,-9.2,-1.6),(-.6,0,-1.95),40),(7.3,(-2.1,-6.9,-2.0),(-2.1,0,-2.25),40),(8.9,(-1.7,-7.4,-2.3),(-1.75,0,-2.45),40),(10.5,(-.1,-8.6,-3.5),(-.2,0,-4.0),40),(11.6,(.3,-10.4,-1.8),(0,0,-2.4),40),(12.5,(.6,-11.4,.2),(.2,0,-.9),40),(13.7,(1.9,-8.2,-1.2),(1.9,0,-1.7),40),(15.0,(2.7,-9.4,-2.0),(2.3,0,-2.7),40),(16.3,(.8,-13.2,1.6),(.25,0,-.3),40),(19.0,(-.5,-12.8,1.6),(0,0,-.7),40),(20.9,(-1.0,-14.4,2.2),(0,0,-1.0),40),(22.5,(-.4,-14.0,3.0),(0,0,.6),40),(23.9,(.3,-13.0,3.9),(0,0,3.6),40),(25.3,(1.0,-13.2,3.9),(-.05,0,3.2),40),(TOTAL,(1.7,-13.6,3.3),(-.35,0,1.15),40)]
exec(open(P+"camk.py").read()); RA=np.array([[*a,*b_] for a,b_,_ in [camk((f%NF)/FPS) for f in range(NF)]]); gk_=np.exp(-.5*(np.arange(-15,16)/5.)**2); gk_/=gk_.sum(); SM=np.stack([np.convolve(np.pad(RA[:,k],15,mode="wrap"),gk_,"valid") for k in range(6)],1); cd.lens=40; cq=[]; cl=[]
for f in range(-1,NF+1): c,g_=Vector(SM[f%NF][:3]),Vector(SM[f%NF][3:]); cl.append(c); cq.append((g_-c).to_track_quat("-Z","Y"))
for a,b_ in zip(cq,cq[1:]): b_.make_compatible(a)
anim(cam,"location",cl); anim(cam,"rotation_quaternion",cq)
def hide(o,rngs):
    for q in [o]+list(o.children_recursive):
        for t_ in [-1/30]+[x for r_ in rngs for x in r_ if x>=0]: q.hide_render=not any(a<=t_<b_ for a,b_ in rngs); q.keyframe_insert("hide_render",frame=round(t_*FPS))
hide(MA,[(-1,2.6),(2.75,8),(21.9,99)]); hide(NE,[(-1,.75),(3.7,6.5),(26.5,99)]); hide(FT,[(15.1,20.2)])
e=sc.eevee; sc.render.engine="BLENDER_EEVEE"; sc.render.resolution_x,sc.render.resolution_y=1080,1920; sc.render.fps=FPS; sc.frame_start,sc.frame_end=0,NF-1
e.taa_render_samples=8; e.use_gtao=True; e.gtao_distance=.8; e.use_soft_shadows=True; e.shadow_cascade_size="2048"; e.use_motion_blur=True; e.motion_blur_shutter=.5; e.motion_blur_steps=1; e.motion_blur_max=40; e.use_bloom=True; e.bloom_intensity=.05; e.bloom_threshold=.9; e.bloom_radius=5.5
sc.view_settings.view_transform="Standard"; sc.render.image_settings.file_format="JPEG"; sc.render.image_settings.quality=96; sc.render.use_persistent_data=True
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=P+"film.blend"); print("SAVED",len(bpy.data.objects))
