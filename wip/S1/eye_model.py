# Glass / porcelain eye on a steel stand, opens into parts along its axis; compact camera with flash; light rays as drawn curves
from wkit import *
import time
random.seed(5); V=Vector; rng=np.random.default_rng(5)
bg=studio_env(base=(.006,.007,.011),boxes=[(-62,14,7,56,6,(.80,.90,1),5),(66,8,5,56,8,(.78,.88,1),4),(175,55,34,7,3.2,(1,.97,.93),10),(140,0,10,30,4.0,(1,.58,.30),8),(-140,10,12,40,2.4,(1,.68,.42),12),(0,84,40,5,2.6,(.85,.92,1),8),(20,-60,50,12,.7,(.7,.8,1),18)])
w_=sc.world.node_tree; lp=w_.nodes.new('ShaderNodeLightPath'); b2=w_.nodes.new('ShaderNodeBackground'); b2.inputs[0].default_value=(.0055,.0062,.0095,1); mxw=w_.nodes.new('ShaderNodeMixShader'); ow=[n for n in w_.nodes if n.type=='OUTPUT_WORLD'][0]; w_.links.new(lp.outputs['Is Camera Ray'],mxw.inputs[0]); w_.links.new(bg.outputs[0],mxw.inputs[1]); w_.links.new(b2.outputs[0],mxw.inputs[2]); w_.links.new(mxw.outputs[0],ow.inputs[0])
SIL=metal("sil",(.44,.455,.49),.20,scr=.06); STL=metal("stl",(.62,.64,.68),.16,aniso=.6,mode="lathe",scr=.04); DRK=metal("drk",(.09,.095,.11),.30,scr=.05); GOLD=metal("gold",(.86,.60,.24),.16,scr=.04); COP=metal("cop",(.86,.36,.15),.18,scr=.03)
GLO=M("glo",(.012,.012,.015),.10,coat=1.,smudge=.04); MAT_=M("mat",(.016,.016,.019),.42,coat=.2,bump=(160,.10)); RED_=M("red",(.62,.008,.014),.16,coat=1.,edge=.35); CER=M("cer",(.80,.775,.74),.13,coat=1.,smudge=.03); RET=M("ret",(.50,.045,.016),.20,coat=1.,edge=.45); CHO=M("cho",(.20,.004,.008),.22,coat=.8); VES=M("ves",(.42,.002,.006),.12,coat=1.); DISC=M("disc",(.90,.52,.22),.3,coat=.6)
def glass(n,ior=1.34,col=(1,1,1)): m=bpy.data.materials.new(n); m.use_nodes=True; I=P(m).inputs; I["Base Color"].default_value=(*col,1); I["Roughness"].default_value=.0; I["IOR"].default_value=ior; I["Transmission Weight"].default_value=1; return m
GL=glass("gl"); GL2=glass("gl2",1.42,(.93,.97,1))
def emis(n,col,s): m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); e=t.nodes.new("ShaderNodeEmission"); o=t.nodes.new("ShaderNodeOutputMaterial"); e.inputs[0].default_value=(*col,1); e.inputs[1].default_value=s; t.links.new(e.outputs[0],o.inputs[0]); m["_"]=1; return m,e
def sm(p,k=4):
    for _ in range(k): p=[p[0]]+[q for a,b in zip(p,p[1:]) for q in ((a[0]*.75+b[0]*.25,a[1]*.75+b[1]*.25),(a[0]*.25+b[0]*.75,a[1]*.25+b[1]*.75))]+[p[-1]]
    return p
def arc(R,a0,a1,n=40): return [(R*math.sin(math.radians(a)),R*math.cos(math.radians(a))) for a in np.linspace(a0,a1,n)]   # a from the front pole
def shell(n,Ro,Ri,a0,a1,mat,par): return lathe(n,arc(Ro,a0,a1)+arc(Ri,a1,a0)+[arc(Ro,a0,a1)[0]],mat,par,200,.004,50)
def noshadow(o): o.visible_shadow=False; return o
EY=empty("ey"); EY.rotation_euler=(math.pi/2,0,0); PARTS=[]
def part(n,zx): e=empty(n,EY); e["zx"]=zx; PARTS.append(e); return e
# back bowl: three layers, blood vessels, nerve
B=part("bowl",0.); shell("scl",1.,.965,96,180,CER,B); shell("cho",.962,.935,93,180,CHO,B); shell("ret",.932,.905,90,180,RET,B)
ring("seam",.985,1.03,-.105,-.02,STL,B,b=.012)
def on(th,ph,R): return (R*math.sin(th)*math.cos(ph),R*math.sin(th)*math.sin(ph),-R*math.cos(th))      # th from the back pole
D0=np.array([.26,0.])                                                                                    # optic disc, polar plane coordinates (angle*dir)
def p3(q,R=.898): th=float(np.hypot(*q)); return on(th,math.atan2(q[1],q[0]),R)
def vessel(q,a,w,L,dep=0):
    pts=[]; st=.03; n=int(L/st)
    for i in range(n):
        pts.append(p3(q)); a+=rng.normal(0,.16)+ (.035 if dep==0 else 0)*math.copysign(1,math.sin(a))*(-1 if math.cos(a)<0 else 1); q=q+st*np.array([math.cos(a),math.sin(a)])
        if np.hypot(*q)>1.50: break
        if dep<3 and i>2 and rng.random()<.16: vessel(q.copy(),a+rng.choice([-1,1])*rng.uniform(.5,.9),w*.62,L*.62,dep+1)
    if len(pts)>3: curve("v",pts,w,VES,B,4)
for a in (62,118,-62,-118,20,-20,90,-90,160,-160): vessel(D0.copy(),math.radians(a),.017 if abs(abs(a)-90)<35 else .011,1.9)
lathe("od",[(0,.0),(.095,.0),(.105,.006),(.10,.016),(.05,.010),(0,.008)],DISC,B,64,.002); o=bpy.context.scene.objects["od"]; o.location=p3(D0,.905); o.rotation_euler=(0,-.26,0)
SPOT,SPE=emis("spot",(1,.06,.02),0.); SP=lathe("sp",[(0,.02),(.16,.02),(.16,.015)],SPOT,B,48,0); SP.location=(0,0,-.90)
ax=V(p3(D0,1.)).normalized(); NV=empty("nv",B); NV.rotation_euler=ax.to_track_quat("Z","Y").to_euler(); lathe("ns",[(.13,.94),(.185,.95),(.19,1.0),(.17,1.06),(.165,1.62),(.15,1.64),(.14,1.62),(.13,.94)],GLO,NV,90,.01); ring("nr",.165,.20,1.05,1.10,RED_,NV,b=.006)
for k in range(37):
    r=.03*math.sqrt(k)*.72; a=k*2.4; curve("nf",[(r*math.cos(a),r*math.sin(a),z+.012*math.sin(k)) for z in np.linspace(1.3,1.72,5)],.0125,COP,NV,3)
# lens with gold rim
L_=part("lens",.95); noshadow(lathe("ln",[(0,.72)]+[(.36*math.sin(u),.58+.13*math.cos(u)) for u in np.linspace(.1,math.pi-.1,40)]+[(0,.44)],GL2,L_,140,0)); ring("lr",.355,.395,.545,.615,GOLD,L_,b=.008)
# toothed steel ring (ciliary body) with gold threads
C_=part("cil",1.45); ring("cr",.62,.70,.50,.62,STL,C_,b=.01)
for k in range(60): a=math.radians(k*6); o=box("ct",(.085,.022,.07),(.585*math.cos(a),.585*math.sin(a),.56),SIL,rot=(0,0,a),b=.005,par=C_)
for k in range(60): a=math.radians(k*6); curve("zt",[(.55*math.cos(a),.55*math.sin(a),.56),(.44*math.cos(a+.03),.44*math.sin(a+.03),.575)],.0035,GOLD,C_,2)
# front: porcelain shell, limbus, iris
F_=part("front",2.05); shell("fs",1.,.955,35.5,90,CER,F_); ring("fr",.99,1.022,-.018,.012,RED_,F_,b=.006); lathe("lim",[(.545,.80),(.585,.818),(.60,.80),(.595,.775),(.55,.76),(.545,.80)],GLO,F_,180,.006)
NT,NR,RI=420,30,.565; th=np.linspace(0,2*np.pi,NT,endpoint=False); ss=np.linspace(0,1,NR); st=np.zeros(NT)
for f in (23,41,67,97,131): st+=np.sin(f*th+rng.uniform(0,6.28)+.6*np.sin(3*th+rng.uniform(0,6)))*rng.uniform(.5,1)
st/=abs(st).max(); S2=np.zeros((NR,NT))
for i,s in enumerate(ss): S2[i]=np.roll(st,int(4*math.sin(s*3)))*(.55+.45*np.sin(s*9+st*2))
me=bpy.data.meshes.new("iris"); me.from_pydata([(0,0,0)]*(NT*NR),[],[(i*NT+j,i*NT+(j+1)%NT,(i+1)*NT+(j+1)%NT,(i+1)*NT+j) for i in range(NR-1) for j in range(NT)]); IR=bpy.data.objects.new("iris",me); sc.collection.objects.link(IR); IR.parent=F_; me.polygons.foreach_set("use_smooth",[True]*len(me.polygons))
def ramp(s): k=[0,.16,.34,.62,.86,1]; C=np.array([(.30,.085,.012),(.95,.46,.10),(.72,.26,.045),(.46,.125,.022),(.16,.036,.010),(.03,.008,.005)]); return np.array([np.interp(s,k,C[:,c]) for c in range(3)])
col=np.ones((NR,NT,4),np.float32)
for i,s in enumerate(ss): col[i,:,:3]=ramp(s)[None]*.72*(1+.75*S2[i])[:,None].clip(.12,2)
at=me.color_attributes.new("c","FLOAT_COLOR","POINT"); at.data.foreach_set("color",col.ravel())
IM=bpy.data.materials.new("irm"); IM.use_nodes=True; t_=IM.node_tree; b=P(IM); ca=t_.nodes.new("ShaderNodeVertexColor"); ca.layer_name="c"; mx=t_.nodes.new("ShaderNodeMix"); mx.data_type="RGBA"; mx.blend_type="MULTIPLY"; mx.inputs[0].default_value=1; mx.inputs[7].default_value=(1,1,1,1); t_.links.new(ca.outputs[0],mx.inputs[6]); t_.links.new(mx.outputs[2],b.inputs["Base Color"]); b.inputs["Metallic"].default_value=.55; b.inputs["Roughness"].default_value=.30; b.inputs["Coat Weight"].default_value=.5; me.materials.append(IM); IRT=mx.inputs[7]
def iris(rp,slit=0.):
    """rp pupil radius; slit 0..1 turns it into a cat's vertical slit"""
    a=rp*(1-slit)+.075*slit; c=rp*(1-slit)+.46*slit; R0=a*c/np.sqrt((c*np.cos(th))**2+(a*np.sin(th))**2); r=R0[None]+(RI-R0)[None]*ss[:,None]; z=.775-.05*(1-ss[:,None])**2*0+.022*S2*np.sin(np.pi*ss)[:,None]+.030*np.exp(-((ss[:,None]-.22)/.10)**2)-.02*(1-ss[:,None]); v=np.stack([r*np.cos(th),r*np.sin(th),z],2).astype(np.float32); me.vertices.foreach_set("co",v.ravel()); me.update()
# glow seen through the pupil (light coming back from the red back wall)
GM=bpy.data.materials.new("gm"); GM.use_nodes=True; t_=GM.node_tree; t_.nodes.clear(); N=t_.nodes.new; tc=N("ShaderNodeTexCoord"); ln=N("ShaderNodeVectorMath"); ln.operation="LENGTH"; mr=N("ShaderNodeMapRange"); mr.inputs[1].default_value=0; mr.inputs[2].default_value=.52; mr.inputs[3].default_value=1.; mr.inputs[4].default_value=.10; GE=N("ShaderNodeEmission"); mu=N("ShaderNodeMath"); mu.operation="MULTIPLY"; GS=mu.inputs[1]; ot=N("ShaderNodeOutputMaterial"); lk=t_.links.new; lk(tc.outputs["Object"],ln.inputs[0]); lk(ln.outputs["Value"],mr.inputs[0]); lk(mr.outputs[0],mu.inputs[0]); lk(mu.outputs[0],GE.inputs[1]); lk(GE.outputs[0],ot.inputs[0]); GC=GE.inputs[0]
GD=lathe("gd",[(0,0),(.53,0),(.53,-.01),(0,-.01)],GM,F_,90,0); GD.location=(0,0,.70)
# cornea
K_=part("cor",3.0); cz=lambda r:.795+.34*math.sqrt(max(0,1-(r/.60)**2)); rs=.585*np.sin(np.linspace(0,math.pi/2,40)); noshadow(lathe("co",[(r,cz(r)) for r in rs]+[(r*.955,cz(r)-.035) for r in rs[::-1]],GL,K_,160,0)); ring("cor",.575,.61,.795,.825,SIL,K_,b=.006)
def explode(x):
    for e in PARTS: e.location=(0,0,e["zx"]*x)
# stand
FL=-1.95; lathe("base",sm([(0,FL+.10),(.20,FL+.11),(.62,FL+.09),(.84,FL+.05),(.88,FL),(0,FL)],3),GLO,None,200,0); ring("baser",.80,.845,FL+.055,FL+.085,RED_,None,b=.006); lathe("post",[(.075,FL+.08),(.075,-1.12),(.0,-1.12)],STL,None,80,.006); lathe("pc",[(.0,FL+.10),(.17,FL+.10),(.17,FL+.19),(.10,FL+.24),(0,FL+.24)],SIL,None,90,.014); lathe("pc2",[(0,-1.20),(.12,-1.20),(.15,-1.16),(.15,-1.08),(.11,-1.02),(0,-1.0)],SIL,None,90,.012)
for n in ("post","pc2"): bpy.context.scene.objects[n].location=(0,.10,0)
bpy.context.scene.objects["pc"].location=(0,.10,0)
o=ring("yoke",1.035,1.085,-.055,.055,STL,EY,a0=200,a1=340,b=.014); o.location=(0,0,-.07)
for a in (205,335): x,y=pl(1.06,a); q=lathe("yk",[(0,-.09),(.05,-.09),(.05,.09),(0,.09)],RED_,EY,40,.01); q.location=(x,y,-.07)
# compact camera with flash, looks along +y at the eye
DY=-6.1; DV=empty("dv"); DV.location=(0,DY,0)
g=sbox(-1.05,-.52,1.05,.52).buffer(.14,16); q=flat("dbody",g,0,.66,GLO,DV,.03); q.rotation_euler=(math.pi/2,0,0); g=sbox(-1.05,.40,1.05,.74).buffer(.06,12); q=flat("dtop",g,0,.68,SIL,DV,.03); q.rotation_euler=(math.pi/2,0,0); g=sbox(-1.02,-.66,1.02,-.60).buffer(.03,8); q=flat("dbot",g,0,.68,SIL,DV,.02); q.rotation_euler=(math.pi/2,0,0)
LB=empty("lb",DV); LB.rotation_euler=(-math.pi/2,0,0); LB.location=(0,0,-.08)
lathe("b1",[(0,.30),(.56,.30),(.58,.34),(.58,.44),(.55,.47),(0,.47)],SIL,LB,160,.012); ring("b2",.40,.53,.46,.80,GLO,LB,b=.014); ring("b3",.525,.542,.56,.60,RED_,LB,b=.004); [box("kn",(.018,.03,.13),(.535*math.cos(a),.535*math.sin(a),.70),DRK,rot=(0,0,a),b=.004,par=LB) for a in np.linspace(0,2*math.pi,72,endpoint=False)]; ring("b4",.36,.42,.60,.78,STL,LB,b=.01); lathe("bi",[(0,.50),(.37,.50),(.37,.52),(0,.52)],MAT_,LB,80,.002)
noshadow(lathe("bg",[(0,.76),(.15,.752),(.28,.725),(.37,.68),(.37,.66),(0,.66)],GL2,LB,120,0)); CAMG,CGE=emis("cg",(1,.05,.02),0.); lathe("cgd",[(0,.60),(.30,.60),(.30,.59)],CAMG,LB,60,0)
box("fh",(.92,.42,.34),(0,.06,1.0),GLO,b=.04,par=DV); FP,FPE=emis("fp",(1,.97,.92),.6); box("fpn",(.76,.02,.22),(0,.275,1.0),FP,b=.008,par=DV); ring("dial",.0001,.15,.0,.11,STL,DV,b=.012).location=(.72,0,.80); lathe("btn",[(0,0),(.085,0),(.085,.10),(.07,.12),(0,.12)],RED_,DV,60,.01).location=(-.72,0,.80)
q=lathe("dp",[(.08,FL+.08),(.08,-.68),(.20,-.68),(.20,-.64),(0,-.64)],STL,None,80,.006); q.location=(0,DY,0); q=lathe("db",sm([(0,FL+.10),(.20,FL+.11),(.50,FL+.09),(.68,FL+.05),(.72,FL),(0,FL)],3),GLO,None,180,0); q.location=(0,DY,0)
# dark glossy floor
FM=M("fm",(.0045,.005,.007),.34); P(FM).inputs["Specular IOR Level"].default_value=.05; tf=FM.node_tree; Nf=tf.nodes.new; gf=Nf("ShaderNodeNewGeometry"); df=Nf("ShaderNodeVectorMath"); df.operation="DISTANCE"; df.inputs[1].default_value=(0,-2.4,FL); mf=Nf("ShaderNodeMapRange"); mf.interpolation_type="SMOOTHSTEP"; mf.inputs[1].default_value=2.2; mf.inputs[2].default_value=7.5; ef=Nf("ShaderNodeEmission"); ef.inputs[0].default_value=(.0055,.0062,.0095,1); xf=Nf("ShaderNodeMixShader"); of=[n for n in tf.nodes if n.type=="OUTPUT_MATERIAL"][0]; lf=tf.links.new; lf(gf.outputs["Position"],df.inputs[0]); lf(df.outputs["Value"],mf.inputs[0]); lf(mf.outputs[0],xf.inputs[0]); lf(P(FM).outputs[0],xf.inputs[1]); lf(ef.outputs[0],xf.inputs[2]); lf(xf.outputs[0],of.inputs[0]); obj("floor",[(-40,-40,FL),(40,-40,FL),(40,40,FL),(-40,40,FL)],[(0,1,2,3)],FM)
# light rays: white in, red back
WR,WRE=emis("wr",(1,.92,.78),4.); RR,RRE=emis("rr",(1,.012,.006),2.6); RIN,ROUT=[],[]
def ray(pts,m,w):
    cu=bpy.data.curves.new("ray","CURVE"); cu.dimensions="3D"; cu.bevel_depth=w; cu.bevel_resolution=3; cu.bevel_factor_mapping_start=cu.bevel_factor_mapping_end="SPLINE"; s=cu.splines.new("POLY"); P_=[V(a).lerp(V(b),i/14) for a,b in zip(pts,pts[1:]) for i in range(14)]+[V(pts[-1])]; s.points.add(len(P_)-1); [setattr(s.points[i],"co",(*p,1)) for i,p in enumerate(P_)]; cu.materials.append(m); o=bpy.data.objects.new("ray",cu); sc.collection.objects.link(o); o.visible_shadow=False; o.hide_render=True; return o
for k in range(9):
    a=k*2.4; r=.25*math.sqrt(k/8); x,z=r*math.cos(a),r*math.sin(a); yi,yl=-(.775+2.05),-(.58+.95)
    RIN.append(ray([(x*.9,DY+.30,1.0+z*.22),(x,yi,z),(x*.86,yl,z*.86),(x*.28,.895,-.05+z*.28)],WR,.010))
    ROUT.append(ray([(x*.28,.895,-.05+z*.28),(x*.86,yl,z*.86),(x,yi,z),(x*1.05,DY+.80,-.08+z*1.05)],RR,.013))
def rays(L,a,b):
    for k,o in enumerate(L):
        d=.05*(k%4)/4; s,e=max(0,min(1,a-d)),max(0,min(1,b-d)); o.hide_render=e-s<.004; o.data.bevel_factor_start=s; o.data.bevel_factor_end=e
# lights
KEY=area((-3.6,-4.6,4.4),(0,0,0),1.1,420,(1,.95,.90),3.2); RIM=area((4.6,1.8,2.4),(0,0,0),.5,300,(.70,.84,1),4.2); WRM=area((-4.2,3.0,-1.0),(0,0,0),.7,160,(1,.50,.26),2.6); fc=bpy.data.collections.new('nofloor'); fc.objects.link(sc.objects['floor']); WRM.light_linking.receiver_collection=fc; fc.collection_objects[0].light_linking.link_state='EXCLUDE'; KE=[(o,o.data.energy) for o in (KEY,RIM,WRM)]
FLS=area((.7,-7.5,1.6),(0,0,0),.55,0,(1,.98,.95)); DKL=area((-4,DY-1,4),(0,DY,0),1.4,260,(.85,.92,1),2.6); DK2=area((4,DY+3,1.5),(0,DY,0),.6,160,(1,.8,.6),3)
