exec(open("/home/claude/angin/base.py").read())
from air import BX,CX,PX,zA,zB,zP
eout=lambda x:1-(1-clamp(x))**3
mj=lambda x:(lambda u:u*u*u*(10-15*u+6*u*u))(clamp(x))
SRC=open("/home/claude/idn/kit/indo-diorama-shorts/scripts/world_film/ex31_nyamuk/film.py").read()
# ---- materials: edges change hue ----
def rimmat(name,c,rim,r=.3,coat=.5,p=2.2,em=.5,face=0.,bump=0.):
    M=mat(name,c,r,0,coat); t=NT(M.node_tree); b=M.node_tree.nodes["Principled BSDF"]; lw=t.n("ShaderNodeLayerWeight"); lw.inputs[0].default_value=.5; f=t.math("POWER",lw.outputs["Facing"],p)
    k=t.mix(f,lin(c,face),lin(rim)); t.l.new(k,b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value=em; return M
mBLK=rimmat("mblk","#1B2440","#8FC4FF",.24,.8,2.4,.55); mBLK2=rimmat("mblk2","#232C48","#9CC8FF",.4,.3,2.,.5); mBND=mat("bnd","#F4F6FA",.35,0,.3,.30); mBNR=mat("bnr","#FF2434",.3,0,.5,.9); mEYE=rimmat("meye","#D98A10","#FFE28C",.14,1.,1.6,.6,.35)
mWNG=glass("wng","#7FA6D0","#E4F3FF",.30,.85,1.5,.1,.7); mWNG.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value=0
a=SRC.index("# ---------- mosquito"); b=SRC.index("# ---------- timeline"); src=SRC[a:b].replace("lambda u:2 if (u*7)%1<.24 and u>.05 else 0","lambda u:2 if (u*7)%1<.24 and u>.05 else (4 if u>.22 else 0)").replace("for m in (mBLK,mBLK2,mBND,mEYE)","for m in (mBLK,mBLK2,mBND,mEYE,mBEL)"); mBEL=rimmat("mbel","#A80612","#FF7A4A",.2,.9,1.8,.7,.35); exec(src)
# ---- hand: skin with creases, pores, warm blood tint ----
H=np.load(P+"hand.npz"); hv,hf=H["v"],H["f"]; HM=bpy.data.meshes.new("hand"); HM.from_pydata(hv.tolist(),[],hf.tolist()); HM.update(); HM.polygons.foreach_set("use_smooth",[True]*len(hf))
nr=np.empty(len(hv)*3,np.float32); HM.vertices.foreach_get("normal",nr); nr=nr.reshape(-1,3)
E_=np.concatenate([hf[:,[0,1]],hf[:,[1,2]],hf[:,[2,0]]]); E_=np.concatenate([E_,E_[:,::-1]]); q=hv.astype(float).copy()
def lap(x): s=np.zeros_like(x); c=np.zeros(len(x)); np.add.at(s,E_[:,0],x[E_[:,1]]); np.add.at(c,E_[:,0],1); return s/(c[:,None] if x.ndim>1 else c)
for _ in range(10): q=lap(q)
cav=((q-hv)*nr).sum(1); cav=np.clip(cav/.035,0,1)
def seg(a,b,w): a,b=np.array(a,float),np.array(b,float); u=np.clip(((hv-a)@(b-a))/((b-a)@(b-a)),0,1); return np.exp(-(((hv-a-u[:,None]*(b-a))[:,[0,2]]**2).sum(1))/w**2)
pal_=np.clip(nr[:,1]*2+.3,0,1); ln=np.zeros(len(hv))
for a,b in (((1.5,1,3.3),(-.3,1.2,3.0)),((-.3,1.2,3.0),(-1.6,1,3.35)),((1.55,1.2,2.95),(.2,1.2,2.35)),((.2,1.2,2.35),(-1.5,1,1.5)),((1.45,1.3,2.8),(.45,1.35,1.7)),((.45,1.35,1.7),(.25,1.3,.2))): ln=np.maximum(ln,seg(a,b,.055))
for x0,z0,an,Ls in ((1.22,4.2,7,(1.0,1.95,3.15)),(.32,4.4,1.5,(1.0,2.15,3.5)),(-.58,4.12,-4,(1.0,2.0,3.3)),(-1.42,3.6,-11,(.8,1.55,2.5))):
    s_,c_=math.sin(math.radians(an)),math.cos(math.radians(an))
    for L in Ls:
        for dz,w in ((-.05,1.),(.07,.7)): cx,cz=x0+s_*(L+dz),z0+c_*(L+dz); ln=np.maximum(ln,w*seg((cx-.45*c_,0,cz+.45*s_),(cx+.45*c_,0,cz-.45*s_),.032))
ln*=pal_
for k,v in (("cav",cav),("lin_",ln),("pal",pal_)): HM.attributes.new(k,"FLOAT","POINT").data.foreach_set("value",v.astype(np.float32))
hv2=hv-nr*(ln*.035)[:,None]; HM.vertices.foreach_set("co",hv2.astype(np.float32).ravel()); HM.update()
mSKN=rimmat("skn","#B06A48","#FF9A6A",.42,.18,2.6,.22); t=NT(mSKN.node_tree); b=mSKN.node_tree.nodes["Principled BSDF"]; at=lambda n:t.n("ShaderNodeAttribute",attribute_name=n).outputs["Fac"]; tc=t.n("ShaderNodeTexCoord")
nz=t.n("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=.8; t.l.new(tc.outputs["Object"],nz.inputs["Vector"]); c=t.mix(at("pal"),lin("#8A4B31"),lin("#CF8A68")); c=t.mix(t.math("MULTIPLY",t.srange(nz.outputs["Fac"],.4,.7),.45),c,lin("#C4604A")); c=t.mix(t.math("ADD",t.math("MULTIPLY",at("cav"),.55),t.math("MULTIPLY",at("lin_"),.75)),c,lin("#4E1A12")); t.l.new(c,b.inputs["Base Color"])
vo=t.n("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value=11.; t.l.new(tc.outputs["Object"],vo.inputs["Vector"]); bp=t.n("ShaderNodeBump"); bp.inputs["Strength"].default_value=.22; bp.inputs["Distance"].default_value=.03; t.l.new(vo.outputs["Distance"],bp.inputs["Height"]); t.l.new(bp.outputs[0],b.inputs["Normal"])
HS=.80
def mkhand(tag):
    r=empty("H"+tag); r.rotation_mode="QUATERNION"; m=empty("Hm"+tag,(0,0,0),r); m.scale=(HS*MIR,HS,HS); obj("hand"+tag,HM,mSKN,m)
    lathe("cuf"+tag,[(1.02,-1.9),(1.2,-1.85),(1.24,-1.7),(1.24,-1.3),(1.16,-1.2),(1.0,-1.2)],mSTL,m,n=80); lathe("slv"+tag,[(1.12,-1.75),(1.5,-1.95),(1.62,-3.2),(1.5,-3.6),(0,-3.6)],mSLV,m,n=80); return r
MIR=1
mSTL=mat("stl","#AEB8CC",.18,1.,0,.05); mSLV=rimmat("slv","#A00812","#FF6A3A",.4,.3,2.2,.5)
def hrot(tilt,roll=0.,yaw=0.):     # fingers to the left, palm down, tilted to the camera
    s,c=math.sin(tilt),math.cos(tilt); M=Matrix(((0,0,-1),(c,-s,0),(-s,-c,0))) ; return (Euler((0,roll,yaw)).to_matrix()@M).to_quaternion()
HA,HB=mkhand("A"),mkhand("B")
def putHand(r,cx,z,tilt,roll,f,dx=0.):
    q=hrot(tilt,roll); r.rotation_quaternion=q; r.location=Vector((cx+dx,0,z))-q@Vector((0,0,3.6*HS)); kf(r,"location",f); kf(r,"rotation_quaternion",f)
kf=lambda o,p,f:o.keyframe_insert(p,frame=f)
def show(o,s,f): s=max(s,1e-4); o.scale=(s,s,s); kf(o,"scale",f)
# bite bump for the teaser, on the palm side
bi=np.argmin(((hv-np.array([.1,1.1,3.1]))**2)[:,[0,2]].sum(1)+(nr[:,1]<.5)*99); bp_=Vector(hv[bi]); bn=Vector(nr[bi]); mBMP=rimmat("bmp","#D2382A","#C9744E",.34,.5,1.5,.30,.6)
BMP=empty("bmp",bp_-bn*.02,col.objects["HmA"]); BMP.rotation_mode="QUATERNION"; BMP.rotation_quaternion=bn.to_track_quat("Z","Y"); lathe("bmpm",[(x/20*.62,.11*math.exp(-(x/20/.55)**2*1.4)-.012) for x in range(21)],mBMP,BMP,n=48)
rd_=random.Random(5); bm=bmesh.new()
for _ in range(900): bmesh.ops.create_icosphere(bm,subdivisions=1,radius=rd_.uniform(.015,.05),matrix=Matrix.Translation((rd_.uniform(-20,20),rd_.uniform(3,10),rd_.uniform(-14,16))))
me=bpy.data.meshes.new("dust"); bm.to_mesh(me); bm.free(); obj("dust",me,mat("dst2","#2A5C88",.5,e=.55))
MA=mosquito("ma",MHI,None,1.25); MB=mosquito("mb",MHI,None,1.05); M0=mosquito("m0",MHI,None,.62); M1=mosquito("m1",MHI,None,.62)
# ---- lab swatters ----
mSOL=rimmat("sol","#5E6C8E","#CFE6FF",.24,.6,2.,.35); mSOL.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value=.75; mPRF=rimmat("prf","#C4060F","#FF7A3A",.28,.7,2.,.6,.25); mDRK=rimmat("drk","#161A28","#7F98D0",.3,.4,2.4,.35); mGOL=mat("gol","#F0940C",.25,.6,.3,.12)
def paddle(k,m,holes):
    r=empty(f"P{k}",(CX+PX[k],0,6)); h=empty(f"Ph{k}",(0,0,0),r,(PT,0,0)); c=bpy.data.curves.new(f"pc{k}","CURVE"); c.dimensions="2D"; c.fill_mode="BOTH"; c.extrude=.05; c.bevel_depth=.025; c.bevel_resolution=2; c.resolution_u=8
    def ring(x,y,R,n):
        s=c.splines.new("POLY"); s.points.add(n-1); s.use_cyclic_u=True
        for i in range(n): a=2*math.pi*i/n; s.points[i].co=(x+R*math.cos(a),y+R*math.sin(a),0,1)
    ring(0,0,1.72,96)
    if holes:
        for i in range(-6,7):
            for j in range(-6,7):
                x=(i+.5*(j%2))*.50; y=j*.433
                if math.hypot(x,y)<1.42: ring(x,y,.165,20)
    obj(f"pd{k}",c,m,h); torus(f"pr{k}",1.74,.085,m if holes else mSTL,h,n=96)
    lathe(f"hb{k}",[(0,.02),(.42,.02),(.46,.08),(.46,.24),(.36,.32),(.22,.40),(.20,.75),(0,.75)],mDRK,h,n=48); torus(f"hg{k}",.30,.05,mGOL,h,(0,0,.33))
    for i in range(6): a=i*math.pi/3; lathe(f"bt{k}{i}",[(0,.13),(.05,.13),(.055,.10),(.055,.05),(0,.05)],mSTL,h,(.60*math.cos(a),.60*math.sin(a),0),n=6)
    for i in range(3): a=i*2*math.pi/3+.5; d=Vector((math.cos(a),math.sin(a),0)); p0,p1=d*.3+Vector((0,0,.3)),d*1.55+Vector((0,0,.08)); o=lathe(f"st{k}{i}",[(0,0),(.04,0),(.04,(p1-p0).length),(0,(p1-p0).length)],mSTL,h,p0,n=10); o.rotation_mode="QUATERNION"; o.rotation_quaternion=(p1-p0).to_track_quat("Z","Y")
    lathe(f"rd{k}",[(0,.2),(.13,.2),(.13,15),(0,15)],mSTL,r,n=24); lathe(f"rs{k}",[(.0,1.5),(.22,1.5),(.25,1.55),(.25,2.6),(.22,2.65),(0,2.65)],mDRK,r,n=32); torus(f"rg{k}",.25,.035,mGOL if not holes else mPRF,r,(0,0,1.75),n=48); return r
PT=math.radians(-24); PD=[paddle(0,mSOL,False),paddle(1,mPRF,True)]
W=[]
def fw(name,s,h,m,loc,a,b,**k): e=text(name,s,h,m,None,loc,**k); W.append((e,a,b)); return e
mTWH=mat("twh","#E9EEF6",.25,0,.6,.35); mTRD=mat("trd","#FF1F2E",.25,0,.7,.55)
fw("l0","RAPAT",.27,mTWH,(CX+PX[0],-2.2,-.70),14.0,20.5,depth=.05); fw("l1","BERLUBANG",.27,mTRD,(CX+PX[1],-2.2,-.70),14.15,20.5,depth=.05); fw("x2","2x",1.05,mTRD,(CX+PX[1]+.05,-2.6,.55),18.75,20.5,depth=.16)
HIT=[torus(f"ht{i}",1,.03,mTWH,None,(CX+PX[1],-.6,2.45),(math.pi/2,0,0)) for i in range(2)]
# surf trail: a thin gold line behind the mosquito
def trail(n,fn,t0,t1,k=70):
    c=bpy.data.curves.new(n,"CURVE"); c.dimensions="3D"; s=c.splines.new("POLY"); s.points.add(k-1); c.bevel_depth=.022
    for i in range(k): s.points[i].co=(*fn(t0+(t1-t0)*i/(k-1)),1)
    return obj(n,c,mat("tr"+n,"#FFC04A",.4,e=1.2)),c
# ---- air mesh, moved per frame by rend.py ----
AN=3600; ico=bmesh.new(); bmesh.ops.create_icosphere(ico,subdivisions=1,radius=1); IV=np.array([v.co[:] for v in ico.verts],np.float32); IF=np.array([[v.index for v in f.verts] for f in ico.faces]); ico.free()
me=bpy.data.meshes.new("air"); me.from_pydata(np.tile(IV,(AN,1)).tolist()+[(-40,-12,-30),(40,14,30)],[],(IF[None]+np.arange(AN)[:,None,None]*len(IV)).reshape(-1,3).tolist()); me.attributes.new("spd","FLOAT","POINT")
mAIR=mat("airm","#3E86B8",.4,0,0,1.); t=NT(mAIR.node_tree); b=mAIR.node_tree.nodes["Principled BSDF"]; q=t.n("ShaderNodeAttribute",attribute_name="spd").outputs["Fac"]; t.l.new(t.mix(q,lin("#1F5E90"),lin("#9FDCFF")),b.inputs["Emission Color"]); t.l.new(t.math("ADD",.35,t.math("MULTIPLY",q,.95)),b.inputs["Emission Strength"]); mAIR.shadow_method="NONE"; smooth(obj("air",me,mAIR))
exec(open(P+"world.py").read())
for n,c in ((CA,"#1A1424"),(CB,"#030408")): n.outputs[0].default_value=(*lin(c),1)
b2.inputs[1].default_value=.42
def light(n,typ,loc,e,size,c=(1,1,1),sh=False):
    d=bpy.data.lights.new(n,typ); d.energy=e; d.color=c; d.angle=size; d.use_shadow=sh; o=bpy.data.objects.new(n,d); col.objects.link(o); o.rotation_euler=(-Vector(loc)).to_track_quat("-Z","Y").to_euler(); return d
light("key","SUN",(-5,-8,3.5),2.3,math.radians(6),(1,.90,.80),True); light("ice","SUN",(6,5,7),2.6,.1,(.35,.62,1)); light("red","SUN",(7,3,-3),1.5,.1,(1,.13,.08)); light("fill","SUN",(4,-6,-5),.35,.1,(.45,.6,1))
# ---- motion paths ----
def pA(t):       # mosquito in world A
    w=Vector((.07*math.sin(t*3.1),.06*math.sin(t*2.3+1),.09*math.sin(t*3.7)))
    if t<3.6: u=mj((t+.05)/.95); return Vector((-.55,-.9,3.55)).lerp(Vector((-1.35,-2.2,1.35)),u)+Vector((.0,0,-.10*max(0,t-.9)))+w*ss(t/.6)
    if t<27.3:
        z=zA(t); a=Vector((-.3,-1.0,3.7)); 
        u=ss((t-21.9)/1.7); p=a.lerp(Vector((-1.7,-2.0,1.0)),u); p.x+=.7*math.sin(math.pi*u); 
        v=ss((t-24.0)/1.1); return p.lerp(Vector((-.45,-2.0,2.55)),v)+w
    u=ss((t-27.3)/1.02); return Vector((-.45,-2.0,2.55)).lerp(Vector((-.55,-.9,3.55)),u)+w*(1-u)
def pB(t):       # hovers, feels the air, turns, surfs in front of the palm, slips away to the side
    w=Vector((.06*math.sin(t*3.1),.05*math.sin(t*2.3+1),.08*math.sin(t*3.7))); p=Vector((BX-.4,-1.0,.3)); s=ss((t-6.9)/1.6); lead=zB(t)-2.35; z=p.z+(min(p.z,lead)-p.z) if t>6 else p.z
    d=max(0,t-9.0); z=-math.log(math.exp(-p.z*2.2)+math.exp(-lead*2.2))/2.2; x=p.x-.35*s+.9*ss(d/1.6)-2.7*ss((t-10.9)/2.4); y=p.y-.9*ss(d/2.5); jit=.10*s*(1-ss(d/1.))*math.sin(t*19); return Vector((x+jit,y,z))+w
def pP(k,t):
    x=CX+PX[k]; z0=1.6; w=Vector((.05*math.sin(t*3.3+k),.04*math.sin(t*2.6),.06*math.sin(t*3.9+k)))
    if k==0: z=zP(0,t); u=ss((t-15.05)/.95); return Vector((x,-.9,z0)).lerp(Vector((x-1.0,-2.3,.55)),u)+w
    h=zP(1,t)-.42; p=Vector((x-.1,-.75,z0+1.0)); u=ss((t-17.8)/.7); p.z-=.12*u; return Vector((p.x,p.y,min(p.z,h)))+w*(1-ss((t-18.2)/.4))
TB,TC=trail("tb",pB,8.8,13.4),trail("tc",pA,21.9,23.9)
v3=lambda x,y,z:(x,y,z); b_=lambda x,y,z:(BX+x,y,z); c_=lambda x,y,z:(CX+x,y,z)
CAM=[(0,(.9,-14.6,1.9),(0,0,4.35),40),(1.0,(.5,-14.0,1.8),(0,0,3.9),40),(2.6,(-.9,-13.2,1.9),(0,0,3.3),40),
(3.85,b_(1.6,-15.6,4.2),b_(0,0,5.6),40),(5.8,b_(.8,-14.8,1.6),b_(0,0,3.6),40),(8.7,b_(-.2,-14.0,-.8),b_(0,0,1.4),40),(11.0,b_(-1.0,-13.8,-3.6),b_(0,0,-1.1),40),(13.1,b_(-1.6,-14.6,-5.8),b_(-.2,0,-3.4),40),
(14.45,c_(.9,-17.2,.6),c_(0,0,3.9),40),(17.0,c_(.1,-16.6,.8),c_(0,0,3.8),40),(20.15,c_(-.8,-16.0,1.0),c_(0,0,3.7),40),
(21.4,(-1.2,-15.4,1.6),(0,0,4.3),40),(23.7,(.3,-14.2,1.4),(0,0,3.2),40),(24.9,(.6,-10.2,3.2),(.25,0,4.65),40),(27.0,(-.2,-9.6,3.4),(.25,0,4.7),40),(TOTAL,(.9,-14.6,1.9),(0,0,4.35),40)]
exec(open(P+"camk.py").read())
RAW=[camk(((f%NF)+.0)/FPS) for f in range(NF)]; RA=np.array([[*a,*b] for a,b,_ in RAW]); gk=np.exp(-.5*(np.arange(-15,16)/4.5)**2); gk/=gk.sum(); SM=np.stack([np.convolve(np.pad(RA[:,k],15,mode="wrap"),gk,"valid") for k in range(6)],1)
def yawto(d): return math.atan2(d.y,d.x)
for f in range(-1,NF+1):
    t=f/FPS; c,g_=Vector(SM[f%NF][:3]),Vector(SM[f%NF][3:]); ln_=Vector((40,0,0)); cam.location=c; cam.rotation_quaternion=(g_-c).to_track_quat("-Z","Y"); cd.lens=ln_.x; kf(cam,"location",f); kf(cam,"rotation_quaternion",f)
    op=ss((t-23.9)/1.)*(1-ss((t-27.2)/.7)); putHand(HA,.35,zA(t),math.radians(30+42*op),-.10*(1-op)+.03*math.sin(t*1.3),f,.4*op); putHand(HB,BX+.35,zB(t),math.radians(28),-.06+.03*math.sin(t*1.1),f)
    for r,fn in ((MA,pA),(MB,pB),(M0,lambda t:pP(0,t)),(M1,lambda t:pP(1,t))):
        p=fn(t); r.location=p; d=(fn(t+.1)-fn(t-.1))/.2; k=ss(d.length/1.6)
        base=look(math.radians(-150),.05); go=look(yawto(d)*.35+math.radians(-150)*.65,.45,0); q=base.slerp(go,k); rl=-.9*k*clamp(d.x/1.5,-1,1)
        if r is M1: h=ss((t-18.55)/.4); q=q@Quaternion((1,0,0),2.6*h)@Quaternion((0,0,1),.4*h)
        if r is MB: q=q@Quaternion((1,0,0),.22*ss((t-6.9)/1)*(1-ss((t-9)/1))*math.sin(t*17))
        r.rotation_quaternion=q@Quaternion((1,0,0),rl); kf(r,"location",f); kf(r,"rotation_quaternion",f)
    for k in (0,1): PD[k].location=(CX+PX[k],0,zP(k,t)); kf(PD[k],"location",f)
    for o,a,b in W: show(o,pop(t,a,b),f)
    for i,o in enumerate(HIT): u=(t-18.6-.14*i)/.6; s=.4+1.5*eout(u); o.scale=(s,s,max(1e-4,1-u)*s) if 0<u<1 else (1e-4,)*3; kf(o,"scale",f)
    for (o,c),a,b in ((TB,8.8,13.4),(TC,21.9,23.9)): e=clamp((t-a)/(b-a)); c.bevel_factor_end=e; c.bevel_factor_start=max(0,e-.45); c.keyframe_insert("bevel_factor_end",frame=f); c.keyframe_insert("bevel_factor_start",frame=f)
    show(BMP,back((t-24.45)/.5)*(1+.06*math.sin(t*7))*(1-ss((t-27.3)/.5)),f)
    for r,w,ph in MOS:
        dead=ss((t-18.6)/.2) if r is M1 else 0; a=.22+.62*math.sin(2*math.pi*(11.7*t+ph))*(1-dead)
        for o,y in w: o.rotation_euler=(y*a,.12*math.cos(2*math.pi*(11.7*t+ph)),y*.28); kf(o,"rotation_euler",f)
for a in bpy.data.actions:
    for fc in a.fcurves:
        for k in fc.keyframe_points: k.interpolation="LINEAR"
def hide(o,rngs):
    for t in [-1]+[x for r in rngs for x in r]:
        h=not any(a<=t<b for a,b in rngs)
        for q in [o]+list(o.children_recursive): q.hide_render=h; q.keyframe_insert("hide_render",frame=round(t*FPS) if t>=0 else -1)
AR=[(-2,3.6),(20.4,99)]; BR=[(2.95,14.1)]; CR=[(13.3,21.1)]
for o in (HA,MA): hide(o,AR)
hide(TC[0],[(21.9,23.95)])
for o in (HB,MB,TB[0]): hide(o,BR)
for o in (PD[0],PD[1],M0,M1,*HIT): hide(o,CR)
e=sc.eevee; sc.render.engine="BLENDER_EEVEE"; sc.render.resolution_x,sc.render.resolution_y=1080,1920; sc.render.fps=FPS; sc.frame_start,sc.frame_end=0,NF-1
e.taa_render_samples=11; e.use_gtao=True; e.gtao_distance=.8; e.use_soft_shadows=True; e.shadow_cascade_size="2048"; e.use_motion_blur=True; e.motion_blur_shutter=.5; e.motion_blur_steps=1; e.motion_blur_max=40; e.use_bloom=True; e.bloom_intensity=.05; e.bloom_threshold=.9; e.bloom_radius=5.5
sc.view_settings.view_transform="Standard"; sc.render.image_settings.file_format="JPEG"; sc.render.image_settings.quality=96; sc.render.use_persistent_data=True
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=P+"film.blend"); print("SAVED",len(bpy.data.objects))
