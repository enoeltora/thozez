import bpy, bmesh, math, random, sys, numpy as np
from mathutils import Vector, Matrix, Euler, Quaternion
P="/home/claude/kretek/"; sys.path.insert(0,P); FPS=30; TOTAL=33.8; NF=round(TOTAL*FPS); random.seed(4)
exec(open(P+"handdef.py").read())
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; col=sc.collection
FONT=bpy.data.fonts.load("/usr/share/fonts/truetype/google-fonts/ofl/archivoblack/ArchivoBlack-Regular.ttf")
def lin(h,k=1.):
    h=h.lstrip("#"); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]; return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4)*k for x in c)
RED="#E01A2A"; clamp=lambda x,a=0.,b=1.:max(a,min(b,x))
ss=lambda x:(lambda u:u*u*(3-2*u))(clamp(x))
def back(x): x=clamp(x); return 0 if x<=0 else 1+2.4*(x-1)**3+1.4*(x-1)**2
def pop(t,a,b,d=.38): return back((t-a)/d)*(1-ss((t-b)/.22))
# ---------- timeline ----------
T_DIVE=2.3; T_WIDE=8.35; T_POP=11.05; T_SY=12.9; T_TARIK=15.35; T_JB=17.75; T_HD=21.9; T_L=23.6; T_CR=[24.0+.52*i for i in range(7)]; T_RES=27.9; T_ANS=30.6; T_END=TOTAL
# ---------- materials ----------
class NT:
    def __init__(s,t): s.t=t; s.l=t.links
    def n(s,k,**kw):
        x=s.t.nodes.new(k)
        for a,v in kw.items(): setattr(x,a,v)
        return x
    def math(s,op,a,b=None):
        x=s.n("ShaderNodeMath",operation=op)
        for i,v in enumerate((a,b)):
            if v is None: continue
            if isinstance(v,(int,float)): x.inputs[i].default_value=v
            else: s.l.new(v,x.inputs[i])
        return x.outputs[0]
    def mix(s,f,a,b):
        x=s.n("ShaderNodeMix",data_type="RGBA")
        for i,v in ((0,f),(6,a),(7,b)):
            if isinstance(v,(int,float)): x.inputs[i].default_value=v
            elif isinstance(v,tuple): x.inputs[i].default_value=(*v,1)
            else: s.l.new(v,x.inputs[i])
        return x.outputs[2]
    def srange(s,v,a,b,c=0.,d=1.):
        x=s.n("ShaderNodeMapRange",interpolation_type="SMOOTHSTEP"); s.l.new(v,x.inputs[0])
        for i,k in enumerate((a,b,c,d)): x.inputs[i+1].default_value=k
        return x.outputs[0]
def front(o,dy,Q=None):  # move the origin towards the camera: transparent objects sort by their origin
    if Q: d=Q.inverted()@Vector((0,dy,0)); o.data.transform(Matrix.Translation(-d),shape_keys=True); o.location=o.location+d; return o
    q=o.matrix_basis.to_3x3().inverted()@Vector((0,dy,0)) if o.rotation_mode=="XYZ" else Vector((0,dy,0)); T=Matrix.Translation(-q)
    o.data.transform(T,shape_keys=True); o.location=o.location+Vector((0,dy,0)); return o
def mat(name,c,r=.35,m=0.,coat=.35,e=0.):
    M=bpy.data.materials.new(name); M.use_nodes=True; b=M.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value=(*lin(c),1); b.inputs["Roughness"].default_value=r; b.inputs["Metallic"].default_value=m; b.inputs["Coat Weight"].default_value=coat; b.inputs["Coat Roughness"].default_value=.06
    if e: b.inputs["Emission Color"].default_value=(*lin(c),1); b.inputs["Emission Strength"].default_value=e
    return M
def glass(name,face,rim,a0,a1,p=2.2,rough=.08,em=.35,val=False):
    """clear body, coloured bright rim: alpha and colour follow the viewing angle"""
    M=mat(name,face,rough,0,.6); t=NT(M.node_tree); b=M.node_tree.nodes["Principled BSDF"]; lw=t.n("ShaderNodeLayerWeight"); lw.inputs[0].default_value=.5
    f=t.math("POWER",lw.outputs["Facing"],p); c=t.mix(f,lin(face),lin(rim)); t.l.new(c,b.inputs["Base Color"]); t.l.new(c,b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value=em
    al=t.math("ADD",a0,t.math("MULTIPLY",f,a1-a0))
    k=t.n("ShaderNodeValue",name="K"); k.outputs[0].default_value=1.; t.l.new(t.math("MULTIPLY",al,k.outputs[0]),b.inputs["Alpha"]); t.l.new(t.math("MULTIPLY",k.outputs[0],.5),b.inputs["Specular IOR Level"]); t.l.new(t.math("MULTIPLY",k.outputs[0],.6),b.inputs["Coat Weight"])
    M.blend_method="BLEND"; M.shadow_method="NONE"; M.show_transparent_back=False; return M
mWHT=mat("wht","#FBFAF8",.28,e=.12); mBONE=mat("bone","#DCD0C2",.34,e=.03); mBON2=mat("bone2","#DCD0C2",.34,e=.03); mCART=mat("cart","#AEBBC9",.10,coat=1,e=.05); mRED=mat("red",RED,.22,coat=.8,e=.22); mINK=mat("ink","#17131A",.2,coat=.8); mSIL=mat("sil","#D5D8DF",.16,1.,0,e=.30); mCHR=mat("chr","#EDEFF4",.06,1.,0)
mSK=glass("skin","#B23A3E","#FF8A84",.20,.95,1.7,.22,.30); mSK2=glass("skin2","#8F8A92","#FFFFFF",.18,.92,1.7,.22,.30)
mCAP=glass("capsule","#D9DDE6","#FFFFFF",.07,.75,2.4,.05,.45); mFL=glass("fluid","#7FB7E6","#D8F0FF",.38,.85,1.6,.04,.35); mBUB=glass("bubble","#1A1D24","#FFFFFF",.50,1.,1.25,.03,1.0); mWAT=glass("water","#4E9BE0","#8CC6F5",.48,.85,1.8,.05,.25); mGL=glass("glass","#C9D2DC","#59606E",.06,.62,2.6,.03,.05)
mGLOW=mat("glow","#FF3040",.4,e=3.5); mWG=mat("wglow","#FFFFFF",.4,e=2.5); mPT=mat("pt","#EAF6FF",.3,e=1.0); mDST=mat("dst","#FFB0AC",.5,e=.7); mDSTs=mat("dstr","#FF2C3C",.5,e=1.2); mGRY=mat("gry","#8E8A92",.3)
# ---------- mesh helpers ----------
def obj(name,data,m=None,parent=None,loc=(0,0,0),rot=(0,0,0)):
    o=bpy.data.objects.new(name,data); col.objects.link(o); o.location=loc; o.rotation_euler=rot
    if m: data.materials.clear(); data.materials.append(m)
    if parent: o.parent=parent
    return o
def empty(n,loc=(0,0,0),parent=None,rot=(0,0,0)): return obj(n,None,None,parent,loc,rot)
def smooth(o): o.data.polygons.foreach_set("use_smooth",[True]*len(o.data.polygons)); return o
def pyd(name,vs,fs,m,parent=None,loc=(0,0,0),rot=(0,0,0)): me=bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in vs],[],[tuple(f) for f in fs]); me.update(); return smooth(obj(name,me,m,parent,loc,rot))
def lvs(prof,n): return [(r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n),z) for i in range(n) for r,z in prof]
def lathe(name,prof,m,parent=None,loc=(0,0,0),rot=(0,0,0),n=64):
    k=len(prof); fs=[(i*k+j,((i+1)%n)*k+j,((i+1)%n)*k+j+1,i*k+j+1) for i in range(n) for j in range(k-1)]; return pyd(name,lvs(prof,n),fs,m,parent,loc,rot)
def shapes(o,profs,n=64):
    o.shape_key_add(name="Basis"); out=[]
    for i,p in enumerate(profs):
        k=o.shape_key_add(name=f"k{i}"); k.data.foreach_set("co",np.array(lvs(p,n),np.float32).ravel()); out.append(k)
    return out
def sphere(name,r,m,parent=None,loc=(0,0,0),seg=48): bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=seg,v_segments=seg//2,radius=r); me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); return smooth(obj(name,me,m,parent,loc))
def cube(name,s,m,parent=None,loc=(0,0,0),bev=.05,rot=(0,0,0)):
    x,y,z=[v/2 for v in s]; o=pyd(name,[(a*x,b*y,c*z) for a in (-1,1) for b in (-1,1) for c in (-1,1)],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m,parent,loc,rot)
    if bev: d=o.modifiers.new("b","BEVEL"); d.width=bev; d.segments=4; o.data.use_auto_smooth=True
    return o
def torus(name,R,r,m,parent=None,loc=(0,0,0),rot=(0,0,0),n=96): return lathe(name,[(R+r*math.cos(a),r*math.sin(a)) for a in [2*math.pi*i/16 for i in range(17)]],m,parent,loc,rot,n)
_c=bpy.data.curves.new("cal","FONT"); _c.body="H"; _c.font=FONT; _c.size=1; _o=bpy.data.objects.new("cal",_c); col.objects.link(_o); bpy.context.view_layer.update(); CAPK=max(v[1] for v in _o.bound_box); bpy.data.objects.remove(_o)
def text(name,s,h,m,parent=None,loc=(0,0,0),depth=.12,bev=.035,sp=.96,align="CENTER"):
    c=bpy.data.curves.new(name,"FONT"); c.body=s; c.font=FONT; c.size=h/CAPK; c.extrude=depth; c.bevel_depth=bev*h; c.bevel_resolution=2; c.offset=-bev*h*.55; c.align_x=align; c.space_character=sp; c.resolution_u=6
    e=empty("E"+name,loc,parent); o=obj(name,c,m,e,(0,0,-h/2),(math.pi/2,0,0)); return e
def bone(name,a,b,ra,rb,m,parent):
    d=b-a; L=d.length; s=min(ra,rb)*.52; q=d.to_track_quat("Z","Y")
    pr=[]
    for i in range(13): an=-math.pi/2+math.pi*.80*i/12; pr.append((ra*math.cos(an),ra*.86+ra*.86*math.sin(an)))
    pr+= [(s*1.05,ra*2.0),(s,L*.42),(s*.96,L*.55),(s*1.08,L-rb*1.9)]
    for i in range(13): an=-math.pi*.30+math.pi*.80*i/12; pr.append((rb*math.cos(an),L-rb*.86+rb*.86*math.sin(an)))
    pr[0]=(0,pr[0][1]); pr[-1]=(0,pr[-1][1]); o=lathe(name,pr,m,parent,a,n=40); o.rotation_mode="QUATERNION"; o.rotation_quaternion=q; return o
# ---------- hands ----------
H=np.load(P+"hand.npz"); HV,HF,HW=H["v"],H["f"],H["w"]
IP=[Vector(p) for p in F["idx"][0]]; AX=(IP[1]-IP[0]).normalized(); J0=IP[0]; UP=.36       # joint of the story: index MCP; UP = full pull
LH=empty("LH"); RH=empty("RH",(6.7,0,0)); RH.scale=(-1,1,1); PL={}
def hand(tag,root,msk):
    f=HF if tag=="L" else HF; o=pyd("skin"+tag,HV,f,msk,root); o.shape_key_add(name="B"); k=o.shape_key_add(name="pull"); k.data.foreach_set("co",(HV+HW[:,None]*np.array(AX)[None]*1.).astype(np.float32).ravel()); k.slider_max=2; front(o,-2.)
    g=empty("pull"+tag,(0,0,0),root)
    for n,(p,r) in F.items():
        q=[Vector(x) for x in p]
        for i in range(3):
            if n=="idx" and i==0: continue
            d=(q[i+1]-q[i]).normalized(); a=q[i]+d*r[i]*.10; b=q[i+1]-d*r[i+1]*(.10 if i<2 else -.25)
            bone(f"b{tag}{n}{i}",a,b,r[i]*.62,r[i+1]*(.60 if i<2 else .42),mBONE if n=="idx" else mBON2,g if n=="idx" else root)
        if n in CARP and n!="idx": a=Vector(CARP[n]); d=(q[0]-a).normalized(); bone(f"m{tag}{n}",a,q[0]-d*.08,.33,r[0]*.62,mBON2,root)
    for i,(x,y,z,r) in enumerate(((.5,.05,.45,.36),(0,.05,.5,.37),(-.5,.05,.42,.34),(.28,.05,-.1,.34),(-.28,.05,-.1,.35),(.72,.05,.0,.27))): sphere(f"c{tag}{i}",r,mBON2,root,(x,y,z),24)
    bone(f"ra{tag}",Vector((.3,.05,-3.4)),Vector((.3,.05,-.45)),.4,.42,mBONE,root); bone(f"ul{tag}",Vector((-.4,.05,-3.4)),Vector((-.4,.05,-.5)),.3,.3,mBONE,root)
    # ---- detailed knuckle joint, z axis along the finger
    J=empty("J"+tag,J0,root); J.rotation_mode="QUATERNION"; J.rotation_quaternion=AX.to_track_quat("Z","Y"); JU=empty("JU"+tag,(0,0,0),J)
    ca=J.rotation_quaternion.inverted()@(Vector(CARP["idx"])-J0); ld=ca.length
    R=.42; head=[(0,-ld)]+[(.30*math.sin(math.pi*u/12),-ld+.30-.30*math.cos(math.pi*u/12)) for u in range(1,8)]+[(.20,-ld+.8),(.19,-1.6),(.21,-1.15),(.30,-.88),(.40,-.68)]+[(R*math.cos(a),-R-.03+R*math.sin(a)) for a in [math.pi*(-.10+.60*i/16) for i in range(17)]]; head[-1]=(0,-.03)
    lathe("head"+tag,head,mBONE,J,n=64); lathe("hc"+tag,[((R+.022)*math.cos(a),-R-.03+(R+.022)*math.sin(a)) for a in [math.pi*(.08+.42*i/20) for i in range(21)]],mCART,J)
    L1=(IP[1]-IP[0]).length; cup=[(0,.05)]+[(.40*i/10,.05-.40+math.sqrt(max(0,.50**2-(.40*i/10)**2))*.82-.01) for i in range(1,11)]
    cz=cup[-1][1]; cup=[(r,z+.05-cup[1][1]) for r,z in cup]; cz=cup[-1][1]; base=cup+[(.44,cz+.05),(.445,cz+.14),(.40,cz+.30),(.28,cz+.52),(.21,.95),(.195,1.2),(.23,1.45),(.31,L1-.30),(.31,L1-.16),(.2,L1-.05),(0,L1-.02)]
    cup2=cup[:]; lathe("base"+tag,base,mBONE,JU,n=64); lathe("cc"+tag,[(r,z-.018) for r,z in cup]+[(.445,cz+.01),(.44,cz+.06)],mCART,JU)
    def capp(g,w): # capsule profile: from the metacarpal neck over the gap to the phalanx
        out=[]
        for i in range(25):
            u=i/24; z=-.72+(cz+.40+g+.72)*u; r=.36+.17*math.sin(math.pi*u)**.7-w*math.exp(-((z-.0-g/2)/.16)**2); out.append((r,z))
        return out
    CP=lathe("cap"+tag,capp(0,0),mCAP,J); kc=shapes(CP,[capp(UP,.10)])
    front(CP,-.5,J.rotation_quaternion); rb1=torus("cr1"+tag,.365,.022,mRED,J,(0,0,-.72)); rb2=torus("cr2"+tag,.375,.022,mRED,JU,(0,0,cz+.40))
    def flp(g,w):  # fluid lens between the cartilage surfaces
        up=[(r*.98,z-.02+g) for r,z in cup]; lo=[(r*.98,-.03-(R+.022)+math.sqrt((R+.023)**2-(r*.98)**2)) for r,z in cup][::-1]
        mid=[(.47-w,(up[-1][1]+lo[0][1])/2+dz*(up[-1][1]-lo[0][1])) for dz in (.32,.12,-.12,-.32)]; return up+mid+lo
    FLU=lathe("flu"+tag,flp(0,0),mFL,J); kf=shapes(FLU,[flp(UP,.09)]); front(FLU,-.25,J.rotation_quaternion)
    BB=lathe("bub"+tag,[(math.cos(a),math.sin(a)) for a in [-math.pi/2+math.pi*i/24 for i in range(25)]],mBUB,J)
    PL[tag]=dict(skin=k,g=g,JU=JU,kc=kc[0],kf=kf[0],bub=BB,J=J)
    return o
hand("L",LH,mSK); hand("R",RH,mSK2)
J=PL["L"]["J"]; bpy.context.view_layer.update(); JM=J.matrix_world.copy()
# fluid particles racing in from the sides, too slow to fill the middle
PTS=[]; rng=random.Random(3); me0=bpy.data.meshes.new("p0"); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1); bm.to_mesh(me0); bm.free(); me0.materials.append(mPT)
for i in range(150):
    a=rng.uniform(0,2*math.pi); r0=rng.uniform(.33,.47); o=bpy.data.objects.new(f"fp{i}",me0); col.objects.link(o); o.parent=J; o.scale=[rng.uniform(.007,.014)]*3; PTS.append((o,a,r0,rng.uniform(.0,1),rng.uniform(-.5,.5)))
FLASH=torus("flash",1,.022,mWG,None,rot=(math.pi/2-.22,0,0),n=96); BURST=[]
for i in range(26):
    o=bpy.data.objects.new(f"bu{i}",me0); col.objects.link(o); o.parent=J; BURST.append((o,Vector((math.cos(i*2.4)*1,math.sin(i*2.4)*.9,rng.uniform(-.7,.7))),rng.uniform(.5,1.1)))
# red finger sleeve, chrome eye and cable that pull the finger
SLV=empty("slv",IP[2],LH); SLV.rotation_mode="QUATERNION"; SLV.rotation_quaternion=(IP[3]-IP[2]).normalized().to_track_quat("Z","Y")
lathe("sl",[(.53,-.30),(.565,-.27),(.565,-.20),(.54,-.17),(.535,.4),(.51,.95),(.44,1.18),(.30,1.33),(.14,1.39),(0,1.40)],mRED,SLV)
for z in (-.02,.18,.38,.58): torus("slr",.542,.018,mCHR,SLV,(0,0,z))
torus("eye",.17,.05,mCHR,SLV,(0,0,1.55),(math.pi/2,0,0)); torus("eye2",.17,.05,mCHR,SLV,(0,0,1.80),(math.pi/2,0,math.pi/2)); lathe("cab",[(0,1.9),(.07,1.9),(.07,16),(0,16)],mCHR,SLV,n=20)
# ---------- 3D words ----------
# fw() places a word in front of the camera-facing plane; W = (object, in, out, spin)
W=[]
def fw(name,s,h,m,loc,a,b,**k): e=text(name,s,h,m,None,loc,**k); W.append((e,a,b)); return e
Jp=JM@Vector((0,0,0))
fw("kr","KRETEK!",.60,mSIL,(1.0,-2.6,2.55),-1,2.35,depth=.16)
def lab(name,s,loc,a,b,to,m=mWHT,h=.075):
    e=text(name,s,h,m,None,loc,depth=.012); W.append((e,a,b)); d=Vector(to)-Vector(loc); s_=1 if d.x>0 else -1; wid=len(s)*h*.52
    p0=Vector((s_*wid,0,0)); v=(Vector(to)-Vector(loc))-p0; o=lathe("ln"+name,[(0,0),(.006,0),(.006,v.length),(0,v.length)],m,e,p0,n=10); o.rotation_mode="QUATERNION"; o.rotation_quaternion=v.to_track_quat("Z","Y"); sphere("dt"+name,.017,mRED,e,v+p0,16)
jx,jy,jz=Jp
lab("l1","TULANG",(jx-.44,jy-.75,jz+1.15),3.6,7.1,(jx-.10,jy-.30,jz+.72)); lab("l2","KAPSUL",(jx+.46,jy-.75,jz+.80),4.3,7.1,(jx+.42,jy-.34,jz+.22)); lab("l3","CAIRAN",(jx-.42,jy-.75,jz-.72),5.0,7.1,(jx-.26,jy-.42,jz+.0))
GAS=fw("gas","GAS!",.20,mRED,(jx+.0,jy-1.0,jz-.74),T_POP+.12,T_SY-.35,depth=.06)
# ---------- syringe ----------
SX=-15.; SY=empty("sy",(SX,0,0)); RB=1.05; Z0=1.6; Z1=7.0
lathe("bar",[(.30,Z0-.62),(.30,Z0-.28),(.42,Z0-.2),(RB-.12,Z0-.06),(RB,Z0+.1),(RB,Z1),(RB+.42,Z1+.02),(RB+.42,Z1+.16),(RB,Z1+.18)],mGL,SY,n=96); front(col.objects["bar"],-2.); torus("rim",RB+.42,.06,mSIL,SY,(0,0,Z1+.09))
lathe("tip",[(0,Z0-1.15),(.40,Z0-1.15),(.46,Z0-1.08),(.46,Z0-.42),(.40,Z0-.34),(.31,Z0-.34)],mRED,SY)
for i in range(9): cube(f"tk{i}",(.55 if i%2==0 else .32,.03,.05),mINK,SY,((-.15 if i%2==0 else -.03)*1-.32,-RB*.96,Z0+.7+i*.52),0)
PLG=empty("plg",(0,0,0),SY); ZP=4.3
lathe("pist",[(0,-.05),(RB-.10,-.05),(RB-.03,.02),(RB-.03,.16),(RB-.09,.22),(RB-.09,.32),(RB-.03,.38),(RB-.03,.52),(RB-.12,.58),(0,.58)],mRED,PLG,(0,0,ZP),n=96); lathe("rod",[(0,.5),(.26,.5),(.26,4.6),(.0,4.6)],mCHR,PLG,(0,0,ZP)); lathe("thumb",[(0,4.5),(.95,4.5),(1.02,4.57),(1.02,4.7),(.95,4.78),(0,4.78)],mSIL,PLG,(0,0,ZP))
def wprof(top): return [(0,Z0-.55),(.24,Z0-.55),(.26,Z0-.22),(RB-.16,Z0),(RB-.05,Z0+.14)]+[(RB-.05,Z0+.14+(top-Z0-.14)*i/6) for i in range(1,7)]+[(.5,top),(0,top)]
WAT=lathe("wat",wprof(ZP-.06),mWAT,SY,n=96); PU=1.25; kw=shapes(WAT,[wprof(ZP-.06+PU)],96)[0]; front(WAT,-1.2)
SB=[]
for i in range(46):
    r=rng.uniform(.05,.12) if i>12 else rng.uniform(.17,.30); a=rng.uniform(0,2*math.pi); q=(RB-.12-r)*math.sqrt(rng.random()); SB.append((sphere(f"sb{i}",1,mBUB,SY,seg=28),r,q*math.cos(a),q*math.sin(a)*.9-.05,rng.uniform(Z0+.4,ZP+.5),rng.uniform(0,.7),rng.uniform(.25,.8)))
fw("tt","TUTUP",.46,mINK,(SX+2.15,-1.0,Z0-.75),T_SY+.75,T_JB-.25); fw("tr","TARIK!",.78,mRED,(SX,-2.2,Z1+.95),T_TARIK-.05,T_JB-.25,depth=.14)
ARW=empty("arw",(SX+1.95,-.8,5.2)); pyd("ar",[(-.16,0,-.9),(.16,0,-.9),(.16,0,.3),(.45,0,.3),(0,0,1.),(-.45,0,.3),(-.16,0,.3)],[(0,1,2,6),(5,6,2,3),(5,3,4)],mRED,ARW).modifiers.new("s","SOLIDIFY").thickness=.2; fw("gs2","GAS",.95,mSIL,(1.0,-2.6,2.6),T_ANS+1.1,T_END-.42,depth=.16); fw("kr2","KRETEK!",.60,mSIL,(1.0,-2.6,2.55),T_END-.36,99,depth=.16); W.append((ARW,T_TARIK,T_JB-.3))
# ---------- 20 minutes: a clock ring around the joint ----------
CK=empty("ck",(jx,jy+.55,jz+.12)); CK.scale=(.9,)*3; TK=[]
for i in range(60):
    a=math.pi/2-2*math.pi*i/60; r=1.02; big=i%5==0; e=empty(f"cke{i}",(r*math.cos(a),0,r*math.sin(a)),CK,(0,-a,0)); g1=cube(f"ckg{i}",(.15 if big else .09,.03,.026),mSIL,e,bev=.008); r1=cube(f"ckr{i}",(.17 if big else .11,.05,.036),mGLOW,e,(0,-.01,0),.008); TK.append((e,g1,r1))
torus("ckt",1.17,.018,mCHR,CK,rot=(math.pi/2,0,0)); W.append((CK,T_JB+.15,T_HD+.1))
NUM=[]
for i in range(21): e=text(f"nm{i}",str(i),.36,mSIL,None,(jx,jy-1.05,jz-.86),depth=.06); NUM.append(e)
fw("mn","MENIT",.17,mWHT,(jx,jy-1.05,jz-1.18),T_JB+.9,T_HD-.05,depth=.03)
# ---------- 50 years, one hand only ----------
CNT=[]; VAL=["0","5.200","10.400","15.600","20.900","26.100","31.300","36.500×"]
for i,s in enumerate(VAL): CNT.append(text(f"ct{i}",s,1.02,mSIL,None,(3.15,-2.8,10.3),depth=.16))
fw("ki","KIRI",.72,mRED,(-.1,-2.2,-2.5),T_HD+.75,26.1); fw("ka","KANAN",.64,mWHT,(6.7,-2.2,-2.5),T_HD+.95,26.1); fw("th","50 TAHUN",.95,mRED,(3.3,-2.8,-2.4),26.2,T_RES-.1)
def check(n,x,a):
    e=empty(n,(x,-2.3,-2.6)); p=[(-.95,0,.05),(-.60,0,.40),(-.2,0,0),(.78,0,.98),(1.13,0,.63),(-.2,0,-.72)]; o=pyd(n+"m",p,[(0,1,2,5),(2,3,4,5)],mWHT,e); d=o.modifiers.new("s","SOLIDIFY"); d.thickness=.3; b=o.modifiers.new("b","BEVEL"); b.width=.06; b.segments=3; W.append((e,a,T_ANS-.15))
check("ck1",-.1,29.15); check("ck2",6.8,29.4)
SCN=empty("scn",(3.55,-.2,0)); cube("scb",(12.4,.05,.07),mGLOW,SCN,bev=.02); lathe("scr",[(6.2,0),(6.32,0),(6.32,.05),(6.2,.05)],mGLOW,SCN,n=96).scale=(1,.4,1)
# ---------- dust ----------
for nm,m,n in (("d1",mDST,260),("d2",mDSTs,130)):
    vs=[];fs=[];bm=bmesh.new()
    for i in range(n):
        x=rng.choice([rng.uniform(-6,14)]*3+[rng.uniform(-22,-8)]); bmesh.ops.create_icosphere(bm,subdivisions=1,radius=rng.uniform(.015,.055),matrix=Matrix.Translation((x,rng.uniform(3.5,11),rng.uniform(-7,17))))
    me=bpy.data.meshes.new(nm); bm.to_mesh(me); bm.free(); obj(nm,me,m)
# ---------- world: screen-space glow for the camera, studio softboxes for reflections ----------
wd=bpy.data.worlds.new("w"); sc.world=wd; wd.use_nodes=True; w=NT(wd.node_tree); wd.node_tree.nodes.clear(); wo=w.n("ShaderNodeOutputWorld"); b1=w.n("ShaderNodeBackground"); b2=w.n("ShaderNodeBackground"); lp=w.n("ShaderNodeLightPath"); mx=w.n("ShaderNodeMixShader")
wc=w.n("ShaderNodeTexCoord"); sp=w.n("ShaderNodeSeparateXYZ"); w.l.new(wc.outputs["Window"],sp.inputs[0]); CA=w.n("ShaderNodeRGB",name="A"); CB=w.n("ShaderNodeRGB",name="B")
dx=w.math("MULTIPLY",w.math("SUBTRACT",sp.outputs[0],.5),.85); dy=w.math("SUBTRACT",sp.outputs[1],.47); dd=w.math("SQRT",w.math("ADD",w.math("MULTIPLY",dx,dx),w.math("MULTIPLY",dy,dy)))
w.l.new(w.mix(w.srange(dd,.0,.52),CA.outputs[0],CB.outputs[0]),b1.inputs[0])
g=w.n("ShaderNodeSeparateXYZ"); w.l.new(wc.outputs["Generated"],g.inputs[0]); X,Y,Zz=g.outputs
def box(u,cu,wu,v,cv,wv):
    a=w.math("SUBTRACT",1.,w.srange(w.math("ABSOLUTE",w.math("SUBTRACT",u,cu)),wu*.8,wu)); b=w.math("SUBTRACT",1.,w.srange(w.math("ABSOLUTE",w.math("SUBTRACT",v,cv)),wv*.8,wv)); return w.math("MULTIPLY",a,b)
en=w.mix(w.srange(Zz,-.5,.7),(.10,.09,.10),(.42,.43,.47)); en=w.mix(box(X,-.62,.24,Zz,.25,.6),en,(2.6,2.6,2.7)); en=w.mix(box(X,.75,.12,Zz,.1,.7),en,(2.0,1.9,1.9)); en=w.mix(w.srange(Zz,.82,.95),en,(2.2,2.2,2.3)); en=w.mix(box(X,.2,.12,Zz,-.55,.2),en,(1.2,.05,.08))
w.l.new(en,b2.inputs[0]); w.l.new(lp.outputs["Is Camera Ray"],mx.inputs[0]); w.l.new(b2.outputs[0],mx.inputs[1]); w.l.new(b1.outputs[0],mx.inputs[2]); w.l.new(mx.outputs[0],wo.inputs[0])
BG=[(0,"#8E0F1B","#0A0608"),(2.6,"#8E0F1B","#0A0608"),(3.6,"#4A0810","#080507"),(12.4,"#5A0A14","#080507"),(13.3,"#FFFFFF","#C9CBD2"),(17.3,"#FFFFFF","#C9CBD2"),(18.2,"#F0283A","#8A0A16"),(21.6,"#F0283A","#8A0A16"),(22.6,"#5E0B15","#0A0608"),(27.9,"#5E0B15","#0A0608"),(28.6,"#8C8088","#141014"),(30.4,"#8C8088","#141014"),(31.4,"#8E0F1B","#0A0608"),(TOTAL,"#8E0F1B","#0A0608")]
for t,a,b in BG:
    for n,c in ((CA,a),(CB,b)): n.outputs[0].default_value=(*lin(c),1); n.outputs[0].keyframe_insert("default_value",frame=t*FPS)
CR=empty("cr")
def light(n,typ,loc,e,size,c=(1,1,1)):
    d=bpy.data.lights.new(n,typ); d.energy=e; d.color=c
    if typ=="AREA": d.size=size
    else: d.angle=size
    o=bpy.data.objects.new(n,d); col.objects.link(o); o.location=loc; o.rotation_euler=(-Vector(loc)).to_track_quat("-Z","Y").to_euler(); return o
k_=light("key","SUN",(-5,-7,8),1.75,math.radians(6)); k_.data.use_shadow=True; light("rim","SUN",(6,8,5),1.6,.1,(1,.75,.74)).data.use_shadow=False; light("fill","SUN",(7,-6,1),.55,.1).data.use_shadow=False
# ---------- motion ----------
def crack(t,t0,g0): # rises to g0 (tension), then snaps open
    return g0*ss((t-t0+1.2)/1.2) if t<t0 else g0+(1-g0)*back((t-t0)/.16)
def pullL(t):
    if t<2.2: return .55+.45*back((t+.03)/.14) if t<1.3 else 1-ss((t-1.3)/.8)
    if t<T_WIDE: return .12*ss((t-6.1)/2.0)
    if t<T_JB+1.1: return .12+.88*back((t-T_WIDE)/.30) if t<T_WIDE+.3 else 1.
    if t<T_CR[0]-.25: return 1-ss((t-T_JB-1.1)/2.2)
    if t<T_CR[-1]+.45:
        i=max([j for j,c in enumerate(T_CR) if t>=c-.25]); u=t-T_CR[i]; return .3*ss((u+.25)/.25) if u<0 else (.3+.7*back(u/.1))*(1-ss((u-.1)/.17))
    return .55*ss((t-T_END+.75)/.72)
def bubL(t):
    if t<2.2: return back((t+.03)/.12)*(1-ss((t-1.5)/.7))
    if t<T_JB+1.1: return back((t-T_POP)/.16)
    if t<T_CR[0]-.25: return 1-ss((t-T_JB-1.0)/2.7)
    if t<T_CR[-1]+.45: i=max([j for j,c in enumerate(T_CR) if t>=c-.25]); u=t-T_CR[i]; return back(u/.09)*(1-ss((u-.1)/.17))
    return back((t-T_ANS-.55)/.3)*(1-ss((t-T_END+.55)/.3))*.75
POPS=[0-.03,T_POP]+T_CR
def flash(t):
    d=[t-p for p in POPS if 0<=t-p<.55]; return d[0]/.55 if d else -1
def plunge(t): return ss((t-T_TARIK)/1.15)
Cj=lambda x,y,z:(jx+x,jy+y,jz+z)
CAM=[(0,(2.2,-13.4,5.1),(1.05,0,6.25),45),(1.2,(1.4,-12.9,5.2),(1.05,0,6.25),45),(2.25,(.9,-12.2,5.3),(1.1,0,5.6),45),(3.45,Cj(-.9,-5.2,.5),Cj(0,0,.12),50),(6.0,Cj(.5,-4.9,.7),Cj(0,0,.10),50),(8.3,Cj(.15,-4.1,.35),Cj(0,0,.10),50),(10.4,Cj(-.5,-3.5,.15),Cj(0,0,.12),50),(T_POP+.05,Cj(-.45,-3.7,.12),Cj(0,0,.04),50),(12.3,Cj(-.1,-4.3,.2),Cj(0,0,-.02),50),
(13.3,(SX+3.0,-17.4,5.4),(SX,0,5.6),42),(15.2,(SX+.8,-16.8,5.6),(SX,0,5.55),42),(17.5,(SX-1.7,-16.4,6.2),(SX,0,5.7),42),(18.55,Cj(-.6,-5.5,.4),Cj(0,0,-.05),50),(21.6,Cj(.6,-5.7,.3),Cj(0,0,-.05),50),(23.0,(4.2,-27.4,6),(3.35,0,4.3),46),(25.5,(3.2,-27,5.6),(3.35,0,4.3),46),(27.9,(2.2,-27,5.2),(3.35,0,4.2),46),(30.2,(3.0,-26.6,5.0),(3.35,0,4.2),46),(31.5,(1.2,-13.6,5.0),(1.05,0,6.25),45),(TOTAL,(2.2,-13.4,5.1),(1.05,0,6.25),45)]
def camk(t):
    t=clamp(t,0,TOTAL); i=max(j for j in range(len(CAM)-1) if CAM[j][0]<=t); a,b=CAM[i],CAM[i+1]; h=b[0]-a[0]; u=(t-a[0])/h; out=[]
    def vec(j,c): return Vector(CAM[j][c]) if c<3 else Vector((CAM[j][3],0,0))
    def tan(j,c):
        if j==0 or j==len(CAM)-1: return (vec(1,c)-vec(0,c))/CAM[1][0]*.6 
        d0=(vec(j,c)-vec(j-1,c))/(CAM[j][0]-CAM[j-1][0]); d1=(vec(j+1,c)-vec(j,c))/(CAM[j+1][0]-CAM[j][0]); return Vector([0 if x*y<=0 else 2*x*y/(x+y) for x,y in zip(d0,d1)])
    for c in (1,2,3): out.append(vec(i,c)*(2*u**3-3*u*u+1)+tan(i,c)*h*(u**3-2*u*u+u)+vec(i+1,c)*(-2*u**3+3*u*u)+tan(i+1,c)*h*(u**3-u*u))
    return out
cd=bpy.data.cameras.new("cam"); cam=bpy.data.objects.new("cam",cd); col.objects.link(cam); sc.camera=cam; cd.clip_end=300; cd.clip_start=.05; cam.rotation_mode="QUATERNION"
KS=mSK.node_tree.nodes["K"].outputs[0]; KC=mCAP.node_tree.nodes["K"].outputs[0]; KF=mFL.node_tree.nodes["K"].outputs[0]
kf=lambda o,p,f:o.keyframe_insert(p,frame=f)
def show(o,s,f):
    s=max(s,1e-4); o.scale=(s,s,s); kf(o,"scale",f)
LA=PL["L"]; RA=PL["R"]
for p in (RA,): p["bub"].scale=(1e-4,)*3
for f in range(-1,NF+1):
    t=f/FPS; c,g_,ln=camk(t); cam.location=c; cam.rotation_quaternion=(g_-c).to_track_quat("-Z","Y"); cd.lens=ln.x; kf(cam,"location",f); kf(cam,"rotation_quaternion",f); cd.keyframe_insert("lens",frame=f)
    if cam.animation_data and f==-1: pass
    p=pullL(t); b=bubL(t); LA["skin"].value=p*UP; LA["skin"].keyframe_insert("value",frame=f); LA["g"].location=AX*p*UP; kf(LA["g"],"location",f); LA["JU"].location=(0,0,p*UP); kf(LA["JU"],"location",f); SLV.location=IP[2]+AX*p*UP; kf(SLV,"location",f)
    for k in (LA["kc"],LA["kf"]): k.value=p; k.keyframe_insert("value",frame=f)
    wob=1+.03*math.sin(t*9); g=p*UP; BBs=(.35*b*(.55+.45*p)*wob,.35*b*(.55+.45*p)*wob,max(.012,.46*g+.02)*b/wob); LA["bub"].scale=[max(x,1e-4) for x in BBs]; LA["bub"].location=(0,-.02,g*.5+.0); kf(LA["bub"],"scale",f); kf(LA["bub"],"location",f)
    macro=ss((t-2.5)/.8)*(1-ss((t-12.5)/.5))+ss((t-17.9)/.5)*(1-ss((t-21.8)/.6)); KS.default_value=1-.93*macro; KS.keyframe_insert("default_value",frame=f)
    c_=lin("#DCD0C2"); d_=lin("#2A0508"); mBON2.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(*[x+(y-x)*macro for x,y in zip(c_,d_)],1); mBON2.node_tree.nodes["Principled BSDF"].inputs["Base Color"].keyframe_insert("default_value",frame=f); mBON2.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value=.03*(1-macro); mBON2.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].keyframe_insert("default_value",frame=f)
    KF.default_value=1-.62*b; KF.keyframe_insert("default_value",frame=f)
    rush=ss((t-T_WIDE)/2.4) if t<T_JB+1.4 else 1-ss((t-T_JB-1.4)/1.8)
    vis=ss((t-4.6)/.8)*(1-ss((t-21)/.6))
    for o,a,r0,q,z in PTS:
        r=r0-.10*rush*(.5+q) - (.22*(t-T_POP<0)*0); a2=a+.25*t*(.3+q); rr=r+.012*math.sin(t*3+a*5); zc=-.03-.442+math.sqrt(max(.01,.442**2-min(rr,.43)**2)); o.location=(rr*math.cos(a2),rr*math.sin(a2),zc+(g+.07)*(.5+z*.7)); kf(o,"location",f); s=.011*vis*(.6+q*.6); show(o,s,f)
    fl=flash(t); FLASH.location=JM@Vector((0,0,g/2))+Vector((0,-.62,0)); kf(FLASH,"location",f); s=((.35+1.5*(1-(1-fl)**3)) if (t<2 or t>22) else (.35+.42*(1-(1-fl)**3))) if fl>=0 else 0; FLASH.scale=(max(s,1e-4),max(s,1e-4),max(1e-4,s*(1-fl) if fl>=0 else 0)); kf(FLASH,"scale",f)
    for o,d,sp_ in BURST: o.location=d*(.35+1.5*sp_*(1-(1-max(fl,0))**3)); kf(o,"location",f); show(o,.032*(1-fl)*sp_ if fl>=0 else 0,f)
    for o,a,b_ in W: show(o,pop(t,a,b_),f)
    if t>17: 
        n=int(20*ss((t-T_JB-.7)/2.7)); 
    else: n=0
    for i,e in enumerate(NUM): show(e,pop(t,T_JB+.55,T_HD-.05) if i==n else 0,f)
    for i,(e,g1,r1) in enumerate(TK): show(r1,1 if (i<n and t>17) else 0,f)
    nc=sum(t>=c for c in T_CR); 
    for i,e in enumerate(CNT): show(e,pop(t,T_L-.05,T_ANS-.25)*(1+.10*(1-ss((t-T_CR[max(nc-1,0)])/.25)) if nc else 1) if i==nc else 0,f)
    q=plunge(t)*(1+.012*math.sin(t*22)*ss((t-T_TARIK)/.2)); PLG.location=(0,0,PU*q); kf(PLG,"location",f); kw.value=q; kw.keyframe_insert("value",frame=f)
    for o,r,x,y,z,dl,v in SB: u=clamp((t-T_TARIK-.12-dl)/.6); zz=min(z+v*max(0,t-T_TARIK-dl)*.55,ZP-.1+PU*plunge(t)-r); o.location=(x+.03*math.sin(t*4+z*9),y,max(zz,Z0+.3)); kf(o,"location",f); show(o,r*back(u),f)
    s0=clamp((t-T_RES)/1.5); SCN.location=(3.55,-.2,-3.2+13*ss(s0)); kf(SCN,"location",f); show(SCN,ss((t-T_RES)/.15)*(1-ss((t-T_RES-1.4)/.15)),f)
    RH.location=(6.7,0,-16*(1-ss((t-T_HD-.0)/1.0))-16*ss((t-T_ANS)/.8)); kf(RH,"location",f)
for a in bpy.data.actions:
    for fc in a.fcurves:
        for k in fc.keyframe_points: k.interpolation="LINEAR"
LEAD=sphere("lead",1,mCHR,seg=64); torus("lb",1.0,.05,mRED,LEAD)
for f in range(-1,NF+1):
    t=f/FPS; c,g_,ln=camk(t); q=(g_-c).to_track_quat("-Z","Y"); s=0; d=5
    if 12.2<t<13.6: u=(t-12.2)/1.4; d=3.6+(15.5-3.6)*ss(u)**1.5; s=(.10+.62*ss(u/.45))*(1-ss((u-.86)/.14)); sx=.0+.5*math.sin(math.pi*u); sy=-.1+.7*math.sin(math.pi*u)
    if 17.25<t<18.5: u=(t-17.25)/1.25; d=15-11.4*ss(u); s=(.10+.55*(1-ss((u-.55)/.45)))*ss(u/.18); sx=.6*math.sin(math.pi*u); sy=.6*math.sin(math.pi*u)
    if s: LEAD.location=c+q@Vector((sx,sy,-d)); LEAD.rotation_euler=(.4+t*3,t*2,0)
    kf(LEAD,"location",f); kf(LEAD,"rotation_euler",f); show(LEAD,s,f)
for a in [LEAD.animation_data.action]:
    for fc in a.fcurves:
        for k in fc.keyframe_points: k.interpolation="LINEAR"
print("CAM0",camk(0),"CAME",camk(TOTAL),camk(33.7))
# hide what is off stage
def hide(o,rngs):
    for t in [-1]+[x for r in rngs for x in r]:
        h=not any(a<=t<b for a,b in rngs)
        for q in [o]+list(o.children_recursive): q.hide_render=h; q.keyframe_insert("hide_render",frame=round(t*FPS) if t>=0 else -1)
hide(SY,[(12.2,18.5)]); hide(LH,[(-.5,13.2),(17.6,99)]); hide(RH,[(21.8,31.6)])
e=sc.eevee; sc.render.engine="BLENDER_EEVEE"; sc.render.resolution_x,sc.render.resolution_y=1080,1920; sc.render.fps=FPS; sc.frame_start,sc.frame_end=0,NF-1
e.taa_render_samples=12; e.use_gtao=False; e.gtao_distance=.6; e.use_soft_shadows=True; e.shadow_cascade_size="2048"; e.use_motion_blur=True; e.motion_blur_shutter=.5; e.motion_blur_steps=1; e.motion_blur_max=40; e.use_bloom=True; e.bloom_intensity=.045; e.bloom_threshold=.95; e.bloom_radius=5.5
sc.view_settings.view_transform="Standard"; sc.render.image_settings.file_format="JPEG"; sc.render.image_settings.quality=96; sc.render.use_persistent_data=True
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=P+"film.blend"); print("SAVED",len(bpy.data.objects))
