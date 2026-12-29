import sys; sys.path.insert(0,"/home/claude/real")
from wkit import *
import time
# dark studio: long cool strips, a soft top panel and one small warm light
bg=studio_env(base=(.006,.007,.011),boxes=[(-62,28,6,50,7,(.80,.90,1),5),(66,20,4,55,13,(.78,.88,1),4),(175,70,34,7,3.6,(1,.97,.93),14),(150,8,12,8,10,(1,.42,.14),8),(-140,30,14,16,2.6,(1,.62,.34),12),(0,82,40,4,2.4,(.85,.92,1),8),(20,-40,60,20,.25,(.5,.6,1),20)])
STEEL=metal("steel",(.43,.45,.49),.23,scr=.07); POL=metal("pol",(.52,.54,.58),.16,scr=.05); SUN=metal("sun",(.36,.38,.43),.26,.75,"lathe"); GEN=metal("gen",(.20,.215,.25),.25,.0,"stripes",scr=.06); PER=metal("per",(.085,.092,.110),.27,0,"perl",scr=.05); GOLD=metal("gold",(.80,.48,.24),.16,.55,"lathe"); GOLP=metal("golp",(.84,.53,.28),.09); DARK=metal("darkm",(.10,.105,.12),.30,scr=.10); BLU=metal("blu",(.030,.075,.32),.13,scr=.05); RUB=ruby(); RUBA=ruby("ruba",.10)
WATCH=empty("watch"); MV=empty("mv",WATCH); 
E_=(0.,0.); PV=(0.,1.1547); D=1.53; RR_=.28; B_=(0.,PV[1]+D); HW=3.4
C0=(-.35,.55)
# ---- main plate with pearl pattern, recesses and rim
lathe("plate",[(0,-.62),(4.05,-.62),(4.12,-.55),(4.12,-.30),(4.02,-.24),(3.86,-.24),(3.86,-.30),(0,-.30)],PER,MV,192,.02).location=(*C0,0)
for a in range(0,360,30): lathe("dt",[(0,-.24),(.045,-.24),(.045,-.215),(0,-.205)],POL,MV,24,.005).location=(C0[0]+3.94*math.cos(math.radians(a)),C0[1]+3.94*math.sin(math.radians(a)),0)
# ---- escape wheel
ESC=empty("esc",MV); tt=[]
for k in range(15):
    q=24*k; tt.append(Polygon([pl(.74,q+1.6),pl(.80,q+1.5),pl(.965,q),pl(1.0,q+2.4),pl(.95,q+4.0),pl(.85,q+6.6),pl(.795,q+11.),pl(.74,q+15)]))
ring_=Point(0,0).buffer(.80,96).difference(Point(0,0).buffer(.675,96)); sp=[LineString([pl(.05,90*k),pl(.70,90*k)]).buffer(.045) for k in range(4)]
flat("escw",unary_union([ring_,Point(0,0).buffer(.17,48),*sp,*tt]),.0,.085,POL,ESC,.012); lathe("escp",[(0,-.45),(.05,-.45),(.05,-.40),(.10,-.40),(.10,.10),(.055,.10),(.055,.30),(.02,.33),(0,.33)],POL,ESC,48,.008)
flat("epin",gear(.155,9,.02,0,.12,add=.045),-.20,.24,STEEL,ESC,.006)
# ---- pallet fork (lever) with two ruby stones
FK=empty("fork",MV); FK.location=(*PV,0); L_=D-RR_; lk=lambda a:(pl(1.,a)[0]-PV[0],pl(1.,a)[1]-PV[1])
def stone(a,s):
    c=lk(a); u=np.array(pl(1,a)); v=np.array((-u[1],u[0])); c=np.array(c); w=.060; pts=[c+v*w,c-v*w+u*.045*1.,c-v*w+u*.34,c+v*w+u*.34] if s else [c+v*w,c-v*w+u*.045,c-v*w+u*.34,c+v*w+u*.34]; return Polygon([tuple(p) for p in pts])
STN=[stone(120,1),stone(60,0)]
for i,s in enumerate(STN): flat(f"stone{i}",s,.0,.15,RUBA,FK,.008)
ca=[np.array(lk(a))+np.array(pl(1,a))*.20 for a in(120,60)]
arm=LineString([tuple(ca[0]+np.array((-.05,-.02))),(-.30,.05),(0,.10),(.30,.05),tuple(ca[1]+np.array((.05,-.02)))]).buffer(.115,24); lev=Polygon([(-.10,.0),(.10,.0),(.052,.75),(.062,L_-.16),(-.062,L_-.16),(-.052,.75)]); horn=Point(0,L_-.06).buffer(.19,48).intersection(sbox(-.3,L_-.22,.3,L_+.075)); notch=sbox(-.050,L_-.10,.050,L_+.2); cres=Point(0,D).buffer(RR_+.030,64)
fk=unary_union([arm,lev,horn,Point(0,0).buffer(.17,48)]).buffer(-.03).buffer(.03).difference(unary_union([notch,cres.difference(sbox(-.045,0,.045,3)),*[s.buffer(.004) for s in STN]])); fk=fk if not isinstance(fk,MultiPolygon) else max(fk.geoms,key=lambda g:g.area)
flat("forkb",fk,.0,.10,STEEL,FK,.012); lathe("fkp",[(0,-.40),(.045,-.40),(.045,-.06),(.085,-.06),(.085,.075),(.045,.075),(.045,.30),(.018,.33),(0,.33)],POL,FK,48,.006)
# ---- balance: rim with screws, two arms, roller with ruby pin, hairspring
BAL=empty("bal",MV); BAL.location=(*B_,0); zb=.62; rim=Point(0,0).buffer(1.30,160).difference(Point(0,0).buffer(1.13,160)); arms=[LineString([pl(.1,a),pl(1.2,a)]).buffer(.055) for a in(0,120,240)]
flat("rim",unary_union([rim,Point(0,0).buffer(.17,48),*arms]),zb,.17,GOLP,BAL,.018)
for k in range(12):
    a=15+30*k; s=lathe("bs",[(0,0),(.030,0),(.030,.06),(.058,.06),(.062,.075),(.062,.135),(.05,.15),(0,.15)],GOLP,BAL,32,.006); s.rotation_euler=(0,math.pi/2,math.radians(a)); s.location=(*pl(1.285,a),zb)
lathe("staff",[(0,-.30),(.02,-.30),(.045,-.24),(.045,.45),(.085,.47),(.085,.95),(.04,1.0),(.04,1.18),(.016,1.22),(0,1.22)],POL,BAL,48,.006); lathe("roller",[(0,.17),(.33,.17),(.33,.235),(0,.235)],POL,BAL,96,.012); pin=Point(0,-RR_).buffer(.043,24).intersection(sbox(-.1,-RR_-.043,.1,-RR_+.022)); flat("ipin",pin,.05,.30,RUBA,BAL,.005)
HS=curve("hair",[(0,0,0)]*900,.0085,BLU,MV,res=2); lathe("collet",[(.05,.80),(.135,.80),(.135,.93),(.05,.93)],GOLP,BAL,48,.01)
def hair(phi):
    n=900; tn=11; r0,r1=.135,.98; P_=HS.data.splines[0].points; a=math.radians(phi)
    u=np.linspace(0,1,n); th=2*math.pi*tn*u+a*(1-u); rr=r0+(r1-r0)*u-.035*np.sin(math.pi*u)*a/2.4; x=B_[0]+rr*np.cos(th); y=B_[1]+rr*np.sin(th); co=np.c_[x,y,np.full(n,.865),np.ones(n)].astype(np.float32); P_.foreach_set("co",co.ravel()); HS.data.update_tag()
# ---- gear train and barrel with the mainspring
FW=empty("fw",MV); a=math.radians(218); FW.location=(1.72*math.cos(a),1.72*math.sin(a),0); flat("fwg",gear(1.72-.155,82,1.33,5,.17,.075),-.20,.075,GOLD,FW,.008); lathe("fwp",[(0,-.45),(.04,-.45),(.04,.0),(.11,.0),(.11,.12),(.04,.14),(.04,.34),(0,.36)],POL,FW,48,.006); flat("fwpn",gear(.17,10,.02,0,.13,add=.045),-.02,.22,STEEL,FW,.006)
TW=empty("tw",MV); a2=math.radians(150); TW.location=(FW.location.x+1.62*math.cos(a2),FW.location.y+1.62*math.sin(a2),0); flat("twg",gear(1.45,76,1.20,5,.17,.08),.05,.075,GOLD,TW,.008); lathe("twp",[(0,-.45),(.05,-.45),(.05,.10),(.12,.12),(.12,.2),(.04,.22),(.04,.36),(0,.38)],POL,TW,48,.006)
BR=empty("barrel",MV); BR.location=(2.02,-1.35,0); flat("bg",gear(1.42,96,1.30,0,.1,add=.05).union(Point(0,0).buffer(1.32,96).difference(Point(0,0).buffer(1.24,96))),-.10,.10,SUN,BR,.008); lathe("bwall",[(1.24,-.28),(1.33,-.28),(1.33,.26),(1.24,.26)],SUN,BR,160,.012); lathe("bfl",[(0,-.28),(1.25,-.28),(1.25,-.24),(0,-.24)],SUN,BR,128,.004); lathe("arb",[(0,-.24),(.24,-.24),(.24,.24),(.17,.27),(.17,.36),(0,.36)],POL,BR,64,.015)
def ribs(n,r0,r1,tn,h,w,mat,par,K=1500): # flat spring standing on edge
    u=np.linspace(0,1,K); th=2*math.pi*tn*u; r=r0+(r1-r0)*u; x,y=r*np.cos(th),r*np.sin(th); vs=[]; 
    for i in range(K): c,s=math.cos(th[i]),math.sin(th[i]); vs+=[(x[i]-c*w/2,y[i]-s*w/2,-h/2),(x[i]+c*w/2,y[i]+s*w/2,-h/2),(x[i]+c*w/2,y[i]+s*w/2,h/2),(x[i]-c*w/2,y[i]-s*w/2,h/2)]
    return obj(n,vs,[(i*4+k,i*4+(k+1)%4,(i+1)*4+(k+1)%4,(i+1)*4+k) for i in range(K-1) for k in range(4)],mat,30,par)
MS=ribs("ms",.25,1.21,13,.40,.030,metal("msm",(.52,.56,.66),.16,scr=.08),BR); MS.location.z=-.0
# ---- bridges with waves, polished edges, jewels and blue screws
def hull(*c): return unary_union([Point(x,y).buffer(r,64) for x,y,r in c]).convex_hull
bz=.40; fwx,fwy=FW.location.x,FW.location.y; twx,twy=TW.location.x,TW.location.y
tb=unary_union([hull((fwx,fwy,.42),(twx,twy,.46)),hull((twx,twy,.46),(-3.35,1.35,.42)),hull((fwx,fwy,.42),(-1.05,-2.65,.40))]).buffer(.25).buffer(-.25).difference(unary_union([Point(fwx,fwy).buffer(.20),Point(twx,twy).buffer(.22)])); flat("trainb",tb,bz+.07,.15,GEN,MV,.030,4)
eb=unary_union([hull((0,0,.26),(.95,-.35,.22)),hull((.95,-.35,.22),(1.30,.42,.30))]).buffer(.15).buffer(-.15).difference(Point(0,0).buffer(.15)); flat("escb",eb,bz+.05,.13,GEN,MV,.028,4)
fb=unary_union([hull((PV[0],PV[1],.21),(-.95,1.55,.24)),hull((-.95,1.55,.24),(-1.35,1.10,.24))]).buffer(.15).buffer(-.15).difference(Point(*PV).buffer(.12)); flat("palb",fb,bz+.05,.12,GEN,MV,.026,4)
bc=unary_union([hull((B_[0],B_[1],.36),(1.15,3.35,.40)),hull((1.15,3.35,.40),(2.35,3.05,.55))]).buffer(.2).buffer(-.2).difference(Point(*B_).buffer(.19)); BC=flat("balcock",bc,1.33,.20,GEN,MV,.034,4); lathe("bcf",[(0,-.3),(.42,-.3),(.42,1.24),(0,1.24)],GEN,MV,64,.02).location=(2.35,3.05,0)
for x,y,z,r in((0,0,bz+.09,.10),(PV[0],PV[1],bz+.08,.082),(fwx,fwy,bz+.12,.135),(twx,twy,bz+.12,.15),(B_[0],B_[1],1.41,.13)): jewel(x,y,z,r,RUB,GOLP,MV)
for x,y,z,r,a in((-3.35,1.35,bz+.145,.16,35),(-1.05,-2.65,bz+.145,.16,110),(1.30,.42,bz+.115,.13,70),(-1.35,1.10,bz+.11,.11,15),(2.35,3.05,1.43,.20,50),(.55,-3.0,-.30,.15,80),(3.2,.9,-.30,.15,5)): screw(x,y,z,r,BLU,MV,a)
for x,y in((-3.35,1.35),(-1.05,-2.65),(1.30,.42),(-1.35,1.10)): lathe("post",[(0,-.3),(.2,-.3),(.2,bz),(0,bz)],STEEL,MV,48,.01).location=(x,y,0)
# ================= the beat =================
AMP=138.
def beat(ph): # ph counts half swings; returns balance angle, fork angle, escape wheel angle
    phi=AMP*math.cos(math.pi*ph); k=math.floor(ph); f=ph-k; s=1 if k%2==0 else -1
    lim=5.0; fa=math.degrees(math.atan2(RR_*math.sin(math.radians(phi)),D-RR_*math.cos(math.radians(phi)))) if abs(phi)<60 else 99*np.sign(phi); fa=max(-lim,min(lim,fa))
    # wheel is free only while neither stone is in its path: from the middle of the fork's travel on
    u=(1-s*fa/lim)/2; w=k+E(min(1,max(0,(u-.5)/.42))) if abs(phi)<60 or s*phi<0 else k
    return phi,fa,w
H_=3.45
def pose_mv(ph):
    phi,fa,w=beat(ph); BAL.rotation_euler.z=math.radians(phi); FK.rotation_euler.z=math.radians(-fa); hair(phi); e=132+H_-12*w; ESC.rotation_euler.z=math.radians(e); FW.rotation_euler.z=math.radians(12*w*9/82+2); TW.rotation_euler.z=math.radians(-12*w*9/82*10/76+1); BR.rotation_euler.z=math.radians(12*w*.002)
L=[area((-4.5,3.5,6),(0,.6,0),2.4,46,(.82,.91,1),1.0),area((5.5,1.5,4.5),(0,.8,0),2.0,70,(.86,.93,1),.7),area((1.5,-6,3.2),(0,.4,0),.8,42,(1,.45,.16),2.2)]
def bg_plane(): # soft blue-black haze behind
    m=bpy.data.materials.new("bdm"); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N=t.nodes.new; e=N("ShaderNodeEmission"); o=N("ShaderNodeOutputMaterial"); tc=N("ShaderNodeTexCoord"); g=N("ShaderNodeTexGradient"); g.gradient_type="SPHERICAL"; mp=N("ShaderNodeMapping"); mp.vector_type="TEXTURE"; mp.inputs["Scale"].default_value=(9,13,1); c=N("ShaderNodeValToRGB"); c.color_ramp.interpolation="EASE"; q=c.color_ramp.elements; q[0].color=(.0008,.0009,.0014,1); q[1].color=(.016,.021,.034,1)
    for a,b in ((tc.outputs["Object"],mp.inputs[0]),(mp.outputs[0],g.inputs[0]),(g.outputs[0],c.inputs[0]),(c.outputs[0],e.inputs[0]),(e.outputs[0],o.inputs[0])): t.links.new(a,b)
    camera((0,-5,1),(0,0,1),50,2); q=obj("bdp",[(-30,-40,0),(30,-40,0),(30,40,0),(-30,40,0)],[(0,1,2,3)],m,par=sc.camera); q.location=(0,0,-26); q.visible_glossy=False; q.visible_diffuse=False; return q
bg_plane(); setup(720,1280,int(os.environ.get("SMP","16"))); sc.cycles.adaptive_threshold=.08; sc.cycles.adaptive_min_samples=4; bg.inputs[1].default_value=1.
if __name__=="__main__":
    A=sys.argv[sys.argv.index("--")+1:]
    V={"esc":((-1.0,-3.6,3.7),(.0,.72,.05),60,2.2,(0,.95,.08),.22),"all":((-3.2,-9.5,10.5),(0,.6,0),48,3.2,(0,.6,.2),.22),"bal":((2.4,-1.2,3.6),(.0,2.2,.6),50,2.2,(-.1,1.7,.7),.6)}
    for n in A: c,g,l,f,fo,ph=V[n]; pose_mv(ph); camera(c,g,l,f,fo); sc.render.filepath=f"/home/claude/real/test/w_{n}.png"; t0=time.time(); bpy.ops.render.render(write_still=True); print("T",n,round(time.time()-t0,1),flush=True)
