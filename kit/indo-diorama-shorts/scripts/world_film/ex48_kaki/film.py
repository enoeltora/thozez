P="/home/claude/kaki/"; exec(open(P+"base.py").read().replace("TOTAL=32.0","TOTAL=27.9"))
import dyn as Y; rng=np.random.default_rng(3); mj=lambda x:float(Y.mj(x)); K_="/home/claude/idn/kit/indo-diorama-shorts/scripts/world_film/"
s35=open(K_+"ex35_angin/film.py").read(); exec(s35[s35.index("def rimmat"):s35.index("mBLK=rimmat")]); SRC=open(K_+"ex31_nyamuk/film.py").read(); exec(s35[s35.index("mBLK=rimmat"):s35.index("# ---- hand: skin")])
s38=open(K_+"ex38_gatal/film.py").read(); exec(s38[s38.index("def anim(o"):s38.index("# ---- timeline functions")]); exec(s38[s38.index("def bmpn"):s38.index("mTOP=rimmat")]); exec(s38[s38.index("def cloud"):s38.index("mSAL=")].replace("subdivisions=2","subdivisions=1"))
s44=open(K_+"ex44_ngiung/film.py").read(); exec(s44[s44.index("from mathutils.bvhtree"):s44.index("anim(mSKN.node_tree")]); exec(s44[s44.index("# ---- hair, brows"):s44.index("# ---- mosquitoes")])
mHAR.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value=.035; mHAR.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value=.75; mHAR.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value=0; HDOBS=[bpy.data.objects[n] for n in ("head","ear","hair","brow","lash")]
# ---- red "near the floor" glow on every body material
LOWS=[]
def low(M,h=17.):
    t=NT(M.node_tree); b=M.node_tree.nodes["Principled BSDF"]; v=t.n("ShaderNodeValue",name="LOW"); v.outputs[0].default_value=0; z=t.n("ShaderNodeSeparateXYZ"); t.l.new(t.n("ShaderNodeNewGeometry").outputs["Position"],z.inputs[0]); g=t.math("MULTIPLY",t.srange(z.outputs[2],1.,h,1.,0.),v.outputs[0]); ec,es=b.inputs["Emission Color"],b.inputs["Emission Strength"]; c0=ec.links[0].from_socket if ec.links else tuple(ec.default_value[:3]); s0=es.links[0].from_socket if es.links else es.default_value
    t.l.new(t.mix(g,c0,lin("#FF1420")),ec); a=t.math("MULTIPLY",g,1.15); t.l.new(t.math("ADD",s0,a) if not isinstance(s0,float) else t.math("ADD",a,s0),es); LOWS.append(M)
# ---- body
def restco(M):
    nt=M.node_tree; a=nt.nodes.new("ShaderNodeAttribute"); a.attribute_name="rest"
    for l in list(nt.links):
        if l.from_node.type=="TEX_COORD": nt.links.new(a.outputs["Vector"],l.to_socket)
mSKB=skin("sknb",.9); restco(mSKB)
def cloth(n,c,rim,em):
    M=rimmat(n,c,rim,.8,0,2.6,em); t=NT(M.node_tree); b=M.node_tree.nodes["Principled BSDF"]; tc=t.n("ShaderNodeTexCoord").outputs["Object"]; t.l.new(bmpn(t,t.math("ADD",t.math("MULTIPLY",noise(t,tc,.35),3.),noise(t,tc,5.)),.45,.10),b.inputs["Normal"]); restco(M); return M
mTEE=cloth("tee","#2B3548","#8FB4E8",.26); mSHO=cloth("sho","#12141C","#6F90C0",.20)
B=np.load(P+"body.npz"); bv=B["v"].astype(float); bf=B["f"][:,::-1]; bw=B["w"].astype(float); cl=B["cl"]
_z=np.load(P+"foot.npz"); FV=_z["v"].astype(float); FF=_z["f"]; sv0=Y.lbs(bv,bw,0.); TR={y:BVHTree.FromPolygons((FV*np.array([1,-1 if y<0 else 1,1])+np.array([0,y,0])).tolist(),FF.tolist()) for y in (-9,9)}; dS_=(270-225)*math.pi/180
for i in np.where((sv0[:,2]<24)&(np.abs(np.abs(sv0[:,1])-9)<8)&(bw[:,2]>.9))[0]:
    p=sv0[i]; z=p[2]; y=-9 if p[1]<0 else 9; q_=Vector((p[0],p[1],min(z,22.5))); c_=TR[y].find_nearest(q_)[0]; ax=Vector((3.3,y+.1*(1 if y>0 else -1),q_.z)); n_=(c_-ax); n_.z=0; n_.normalize(); off=-.35+.39*float(Y.ss((z-11.5)/5.)); w_=float(Y.ss((z-18.)/5.5)); tg=np.array([c_.x+n_.x*off,c_.y+n_.y*off,z]); d_=(tg*(1-w_)+p*w_)-p; c,s=math.cos(-dS_),math.sin(-dS_); bv[i]+=np.array([d_[0]*c-d_[2]*s,d_[1],d_[0]*s+d_[2]*c])
np.savez(P+"body2.npz",v=bv,w=bw)
BO=skinobj("body",bv,bf,mSKB,2,1e6); me=BO.data
for n_ in ("lip","hair","nail","thin","canal"): me.attributes.new(n_,"FLOAT","POINT")
rs=bv.copy(); s0=Y.lbs(bv,bw,0.); lg=(Y.J0["hip"][0]-bv[:,0]>10)&(bw[:,1]+bw[:,2]>.6); rs[lg]=np.stack([s0[:,0]-3.2,np.where(s0[:,1]<0,-(s0[:,1]+9),s0[:,1]-9),s0[:,2]-8],1)[lg]; me.attributes.new("rest","FLOAT_VECTOR","POINT").data.foreach_set("vector",rs.astype(np.float32).ravel()); me.materials.append(mTEE); me.materials.append(mSHO); mi=np.rint(np.median(cl[bf],1)).astype(np.int32); me.polygons.foreach_set("material_index",mi)
far=[(-400,-300,-50),(400,300,300)]
# ---- feet (left = near the camera, mirrored)
OFF=np.array([3.2,0,8.]); fv,ff=load("foot",(0,0,0)); nl=sum(np.exp(-((((fv[:,0]-x1-.55)/(r_*.75))**2+((fv[:,1]-y)/(r_*.72))**2)**2))*(fv[:,2]>r_*1.25) for y,x1,r_ in ((-2.25,-14.2,1.12),(-.35,-14.5,.78),(1.05,-13.7,.72),(2.25,-12.6,.68),(3.3,-11.3,.64)))
mSKF=skin("sknf",.9); FR=skinobj("footR",fv-OFF,ff,mSKF,12,.10,dict(nail=np.clip(nl,0,1)))
m=FR.modifiers.new("d","DECIMATE"); m.ratio=.34; bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(FR.evaluated_get(bpy.context.evaluated_depsgraph_get())); FR.modifiers.clear(); FR.data=me; FL=obj("footL",me.copy(),None); FL.scale=(1,-1,1)
c=np.empty(len(me.vertices)*3); me.vertices.foreach_get("co",c); c=c.reshape(-1,3); wt=Y.ss((1.5-c[:,0])/6.5)*Y.ss((5-c[:,2])/6); a=-.36*wt; r=c.copy(); r[:,0]=c[:,0]*np.cos(a)-c[:,2]*np.sin(a); r[:,2]=c[:,0]*np.sin(a)+c[:,2]*np.cos(a); FL.shape_key_add(name="Basis"); k=FL.shape_key_add(name="tap"); k.data.foreach_set("co",r.ravel())
anim(FL.data.shape_keys,'key_blocks["tap"].value',[Y.tap(max(0,t)) for t in TT],0)
QK=[Y.q(t) for t in TT]
for o,y in ((FR,9),(FL,-9)): X_=[Y.footT(k) for k in QK]; anim(o,"location",[(p[0],y,p[1]) for a,p in X_]); anim(o,"rotation_euler",[(0,-a,0) for a,p in X_])
HR=empty("HR"); X_=[Y.headT(k) for k in QK]; anim(HR,"location",[(p[0],0,p[1]) for a,p in X_]); anim(HR,"rotation_euler",[(0,-a+.06*math.sin(t*1.3)*(1-k)+.0,(.10*math.sin(t*.8))*(1-k)) for (a,p),t,k in zip(X_,TT,QK)])
for o in HDOBS: o.parent=HR
torus("collar",6.1,.55,mTEE,HR,(2.9,0,-16.6),(0,-.10,0))
for M in (mSKN,mSKF,mSKB,mTEE,mSHO): low(M)
LW=[ss((t-14.6)/1.2)*(1-ss((t-18.6)/.5))*(.86+.14*math.sin(t*3.)) for t in TT]
for M in LOWS: anim(M.node_tree,'nodes["LOW"].outputs[0].default_value',LW,0)
# ---- where things sit: world points on the seated body
def lw(y): return fv*np.array([1,-1,1])+np.array([0,y,0])
ft=BVHTree.FromPolygons(lw(-9).tolist(),ff.tolist()); LP=[]
for p in Y.LANDP: h=ft.ray_cast(Vector((p[0],p[1],30)),Vector((0,0,-1))); h=h if h[0] else ft.find_nearest(Vector(p)); LP.append(tuple(h[0]))
np.save(P+"landp.npy",np.array(LP)); print("LP",np.round(LP,1).tolist()); Y.LANDP=np.array(LP)
sv=Y.lbs(bv,bw,0.); st_=BVHTree.FromPolygons(sv.tolist(),B["f"].tolist()); h=st_.ray_cast(Vector((42,-17.5,140)),Vector((0,0,-1))); SH=tuple(h[0]+Vector((0,0,2.1))); a0,p0=Y.headT(0.); hc,hn=onhead((-4.5,-4.5,9.5)); hc=hc+hn*2.0; ca,sa=math.cos(a0),math.sin(a0); HS=(hc[0]*ca-hc[2]*sa+p0[0],hc[1],hc[0]*sa+hc[2]*ca+p0[1]); np.save(P+"sits.npy",np.array([SH,HS])); print("SIT",SH,HS)
# ---- bites: kind 0 body vertex, 1 left foot, 2 right foot, 3 head
def pick(pos,ok,n,dmin):
    out=[]; idx=rng.permutation(np.where(ok)[0])
    for i in idx:
        if all(np.linalg.norm(pos[i]-pos[j])>dmin for j in out): out.append(i)
        if len(out)>=n: break
    return out
DT=[]   # set, kind, x,y,z(rest/local), delay, radius, weights
def add(s,k,pts,ws,r): 
    n=len(pts); dl=rng.permutation(n)/max(n,1)
    for p,w_,d in zip(pts,ws,dl): DT.append([s,k,*p,d,r*rng.uniform(.8,1.2),*w_])
W0=[[0]*5]; nrb=np.empty(len(bv)*3,np.float32); BO.data.vertices.foreach_get("normal",nrb); nrb=nrb.reshape(-1,3)
for k,y,n in ((1,-9,24),(2,9,10)): L=lw(y); i=pick(L,(fv[:,2]>1.2)&(fv[:,2]<19)&((L[:,1]<y+1.)|(fv[:,2]>4)),n,2.5); add(0,k,fv[i]*np.array([1,-1 if k==1 else 1,1]),W0*len(i),1.0)
i=pick(sv,(sv[:,2]>22)&(sv[:,2]<40)&(sv[:,0]<9)&(sv[:,1]<-5),5,5.); add(0,0,bv[i],bw[i],1.0)
LV=Y.lbs(bv,bw,1.); i=pick(LV,(LV[:,2]>.6)&(LV[:,2]<5.5)&(LV[:,1]<-3)&(LV[:,0]>-30),34,4.2); add(1,0,bv[i],bw[i],1.25); i=pick(LV,(LV[:,2]>.6)&(LV[:,2]<5)&(LV[:,1]>6),8,8); add(1,0,bv[i],bw[i],1.25); i=pick(fv,(fv[:,0]>5.5)&(fv[:,2]<12),3,3); add(1,1,fv[i]*np.array([1,-1,1]),W0*3,1.2)
i=pick(sv,(sv[:,2]>86)&(sv[:,1]<-7)&(sv[:,0]<50),11,3.6); add(2,0,bv[i],bw[i],.9); i=pick(hv,(hv[:,1]<-2)&(hv[:,2]>-9)&(hv[:,0]<-1)&(hv[:,2]<8),9,3.); add(2,3,hv[i],W0*9,.75)
np.save(P+"bites.npy",np.array(DT,float)); print("BITES",len(DT))
exec(s38[s38.index("def cloud"):s38.index("mSAL=")].replace("def cloud(","def cloud2(")); mBT=rimmat("mbt","#FF1626","#FF9A80",.25,.8,1.6,2.0,1.); mBG=rimmat("mbg","#FFB02E","#FFF0B8",.25,.8,1.6,1.7,1.); cloud2("dots",sum(d[0]<2 for d in DT),mBT); cloud2("dotg",sum(d[0]==2 for d in DT),mBG)
mBR=rimmat("mbr","#E01424","#FF8A70",.3,.6,1.6,1.1,.5); cloud("br",Y.N,mBR)
for n_ in ("dots","dotg","br"): v=bpy.data.objects[n_].data.vertices; v[-2].co,v[-1].co=far
# ---- bacteria: gold clusters on the toes
i=pick(fv,(fv[:,0]<-7.5)&(fv[:,0]>-15.4)&(fv[:,2]>.9)&(nl<.1),60,1.0); pn=np.empty((0,3)); BB=[];BC=[]
fn=np.cross(fv[ff[:,1]]-fv[ff[:,0]],fv[ff[:,2]]-fv[ff[:,0]]); vn=np.zeros_like(fv); [np.add.at(vn,ff[:,j],fn) for j in range(3)]; vn/=np.linalg.norm(vn,axis=1)[:,None]+1e-9; s_=np.sign((vn*(fv-np.array([-8,0,1.5]))).sum()); vn*=s_
bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1); iv=np.array([v.co[:] for v in bm.verts]); ifc=np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free()
for j in i:
    n=rng.integers(5,13); c_=fv[j]; nn_=vn[j]; r=rng.uniform(.10,.16)
    for q_ in range(n): d=rng.normal(size=3); d-=nn_*d.dot(nn_); d/=np.linalg.norm(d); BB.append(c_+d*r*1.7*math.sqrt(q_)*.75+nn_*(r*.7+(.9*r if q_%4==0 else 0))); BC.append((c_,r))
BB=np.array(BB); rr=np.array([b[1] for b in BC])*rng.uniform(.85,1.1,len(BC)); cc=np.array([b[0] for b in BC]); full=(BB[:,None]+iv[None]*rr[:,None,None]-OFF).reshape(-1,3); zero=np.repeat(cc-OFF,len(iv),0); mGD=rimmat("mgd","#E39A1C","#FFF0B0",.22,1.,1.5,.85,.5)
GB=pyd("bact",full.tolist(),(ifc[None]+np.arange(len(BB))[:,None,None]*len(iv)).reshape(-1,3).tolist(),mGD,FL); GB.shape_key_add(name="Basis"); k=GB.shape_key_add(name="z"); k.data.foreach_set("co",zero.ravel()); anim(GB.data.shape_keys,'key_blocks["z"].value',[1-back((t-2.45)/.7)+ss((t-9)/.4) if t<9.5 else 1. for t in TT],0)
# ---- stool
mCH=rimmat("mch","#3A4150","#CFE2FF",.18,.6,2.,.25); mCH.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value=.9; mSE=rimmat("mse","#7E0A14","#FF5A48",.38,.5,2.2,.30); SL=empty("stool"); lathe("seat",[(0,35.5),(15.2,35.5),(16.2,36.2),(16.4,37.6),(15.6,38.9),(13.5,39.4),(0,39.5)],mSE,SL); torus("sring",15.8,.55,mCH,SL,(0,0,35.2)); torus("sring2",13.6,.5,mCH,SL,(0,0,13))
for i in range(4):
    a=math.pi/4+i*math.pi/2; p1,p2=Vector((11*math.cos(a),11*math.sin(a),35)),Vector((16*math.cos(a),16*math.sin(a),.6)); d=p2-p1; o=lathe(f"sleg{i}",[(0,0),(.95,0),(.85,d.length),(1.2,d.length),(1.2,d.length+.5),(0,d.length+.5)],mCH,SL,p1,n=20); o.rotation_euler=d.to_track_quat("Z","Y").to_euler()
anim(SL,"location",[(48.5,150*(mj((t-10.05)/.95)*(1-mj((t-19.35)/1.0))),0) for t in TT])
# ---- fan
FA=empty("fan",(-46,-4,0),None,(0,0,-.62)); mFB=rimmat("mfb","#B9101E","#FF8A70",.3,.7,2.2,.30); lathe("fbase",[(0,0),(11,0),(11.6,.8),(11,2.0),(4,3.4),(2.2,4.4),(0,4.4)],mFB,FA); lathe("fpole",[(1.3,3),(1.3,26)],mCH,FA,n=32); FH=empty("fhead",(0,0,26),FA,(0,math.pi/2,0)); lathe("fmot",[(0,-9),(3.2,-8.6),(4.4,-7),(4.6,-3),(3.4,-2.2),(0,-2.2)],mFB,FH); FB=empty("frot",(0,0,0),FH)
lathe("fhub",[(0,-1.6),(2.4,-1.6),(2.5,1.),(1.8,1.9),(0,2.2)],mCH,FB)
mBLD=glass("mbld","#8FB4E8","#FFFFFF",.45,.9,1.5,.12,.35)
for i in range(3):
    vs=[];fs=[];n1,n2=12,10
    for a in range(n1+1):
        for b_ in range(n2+1): u,w_=a/n1,b_/n2; R=2.2+10.2*u; wd=(.62+.38*math.sin(math.pi*u**.8))*(.62 if u<1 else .5); th=i*2*math.pi/3+(w_-.5)*wd*1.9+.25*u; vs.append((R*math.cos(th),R*math.sin(th),(w_-.5)*3.6*(1-.35*u)))
    fs=[(a*(n2+1)+b_,(a+1)*(n2+1)+b_,(a+1)*(n2+1)+b_+1,a*(n2+1)+b_+1) for a in range(n1) for b_ in range(n2)]; o=pyd(f"fbl{i}",vs,fs,mBLD,FB); s=o.modifiers.new("s","SOLIDIFY"); s.thickness=.25
anim(FB,"rotation_euler",[13.5*max(0,t-23.3+.25*math.exp(-max(0,t-23.3)*3)) if t>23 else 0. for t in TT],2)
CG=MB_()
for z0 in (3.6,-3.6):
    for i in range(40):
        a=i*2*math.pi/40; s=1 if z0>0 else -1; CG.tube([(R*math.cos(a+.25*(R/14)),R*math.sin(a+.25*(R/14)),z) for R,z in ((3,z0*1.15),(7,z0*1.12),(11,z0*.95),(13.4,z0*.55),(14.1,0))],.10,0,6)
me=bpy.data.meshes.new("cage"); me.from_pydata(CG.v,[],CG.f); smooth(obj("cage",me,mCH,FH)); torus("cr1",14.1,.42,mCH,FH); torus("cr2",11,.14,mCH,FH,(0,0,3.45)); torus("cr3",7,.14,mCH,FH,(0,0,4.05)); lathe("cbad",[(0,4.6),(2.6,4.5),(3.1,4.1),(3.1,3.8),(0,3.8)],mFB,FH,n=48)
# ---- mosquitoes: malaria ones (brown, no stripes) and the striped dengue one
MOS.clear(); mB1=rimmat("mb1","#6A4020","#FFC890",.35,.5,1.8,1.0); mB2=rimmat("mb2","#7A5028","#FFC890",.5,.2,1.8,.9); mB3=mat("mb3","#B98450",.5,0,.2,.3)
def brown(me): me=me.copy(); [me.materials.__setitem__(i,m) for i,m in ((0,mB1),(1,mB2),(2,mB3))]; return me
MBR,MBL=brown(MHI),brown(MLO); MM=[mosquito(f"mm{i}",MBR if i<3 else MBL) for i in range(Y.NM)]; NMM=len(MOS); AE=[mosquito("ae0",MHI),mosquito("ae1",MHI)]
def fly(M_,pf,sf,lf,sitq):
    Lc,Qs=[],[]
    for x in TT:
        p=Vector(pf(x)); d_=Vector((pf(x+.10)-pf(x-.10))/.20); k=ss(d_.length/12)*(1-lf(x)); yw=math.atan2(d_.y,d_.x) if abs(d_.x)+abs(d_.y)>1e-3 else 0; Lc.append(p); Qs.append(sitq.slerp(look(yw,clamp(-d_.z/60,-.5,.5),0),k))
    A_=np.array([tuple(q) for q in Qs])
    for i in range(1,len(A_)): A_[i]*=1 if A_[i]@A_[i-1]>=0 else -1
    g_=np.exp(-.5*(np.arange(-6,7)/2.)**2); g_/=g_.sum(); A_=np.stack([np.convolve(np.pad(A_[:,i],6,mode="edge"),g_,"valid") for i in range(4)],1); A_/=np.linalg.norm(A_,axis=1)[:,None]; anim(M_,"location",Lc); anim(M_,"rotation_quaternion",A_); anim(M_,"scale",[(sf(x),)*3 for x in TT])
for i,M_ in enumerate(MM): fly(M_,lambda t,i=i:Y.mpos(i,(t%TOTAL)),lambda t,i=i:Y.msc(i,t%TOTAL),lambda t,i=i:Y.mland(i,t%TOTAL),look([2.6,.4,-2.4,1.9,-.6][i%5],.34))
fly(AE[0],lambda t:Y.apos(t,SH),lambda t:1.9,Y.aland,look(.35,.05)); o2=np.array([0,-4,7.]); fly(AE[1],lambda t:Y.apos(t-.18,HS)+o2*(1-Y.aland(t-.18)),lambda t:1.7,lambda t:Y.aland(t-.18),look(-.5,-.25,.75))
for j,(r_,w_,h_) in enumerate(MOS):
    lf=(lambda x,j=j:Y.mland(j,x%TOTAL)) if j<NMM else (lambda x,j=j:Y.aland(x-.18*(j-NMM)))
    for o,y in w_: anim(o,"rotation_euler",[(y*((.22+.66*math.sin(2*math.pi*(11.7*x+h_)))*(1-lf(x))+.10*lf(x)),.12*math.cos(2*math.pi*(11.7*x+h_))*(1-lf(x)),y*(.28+.90*lf(x))) for x in TT])
# ---- world, floor, light
mFL_=mat("flr","#0A0C12",.5,0,0.); mFL_.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value=.16; t=NT(mFL_.node_tree); b=mFL_.node_tree.nodes["Principled BSDF"]; sx=t.n("ShaderNodeSeparateXYZ"); gp=t.n("ShaderNodeNewGeometry").outputs["Position"]; t.l.new(gp,sx.inputs[0]); m2=lambda v,c,w_:t.math("POWER",t.math("ABSOLUTE",t.math("DIVIDE",t.math("SUBTRACT",v,c),w_)),2.); rd=t.math("SQRT",t.math("ADD",m2(sx.outputs[0],20.,1.),m2(sx.outputs[1],20.,1.))); t.l.new(t.srange(rd,150.,420.,1.,0.),b.inputs["Alpha"]); mFL_.blend_method="BLEND"; mFL_.show_transparent_back=False; e2=t.math("ADD",m2(sx.outputs[0],38.,92.),m2(sx.outputs[1],0.,48.)); v=t.n("ShaderNodeValue",name="LOW"); b.inputs["Emission Color"].default_value=(*lin("#FF1420"),1); t.l.new(t.math("MULTIPLY",t.srange(e2,0.,1.,.16,0.),v.outputs[0]),b.inputs["Emission Strength"]); anim(mFL_.node_tree,'nodes["LOW"].outputs[0].default_value',LW,0)
lathe("floor",[(0,0),(440,0)],mFL_,None,(20,20,-.02),n=96)
exec(open(P+"world.py").read()); import dyn as Y
for n_,c in ((CA,"#151724"),(CB,"#020306")): n_.outputs[0].default_value=(*lin(c),1)
b2.inputs[1].default_value=.30
exec(s44[s44.index("def light(n,typ"):s44.index("c0=((")])
c0=((-36,-47,18),(-4.6,-9.6,10.5),40)
CAM=[(0,*c0),(1.9,(-37,-44,16.5),(-5.4,-9.6,10.),40),(3.5,(-31,-31,13.5),(-10.4,-10,6.6),40),(5.2,(-29,-33,13),(-10.0,-10,7.4),40),(7.0,(-112,-196,92),(22,0,80),40),(9.8,(-92,-160,66),(14,0,54),40),(12.0,(-172,-112,122),(30,0,22),40),(13.9,(-158,-112,104),(32,0,20),40),(15.5,(-14,-108,24),(20,-10,10),40),(18.3,(34,-104,21),(56,-10,9),40),(19.7,(-62,-178,96),(42,0,72),40),(20.9,(-34,-104,134),(41,-5,111),40),(22.5,(-31,-97,131),(41,-6,110),40),(24.0,(-46,-150,48),(-19,-6,29),40),(25.9,(-38,-145,44),(-18,-6,28),40),(TOTAL,*c0)]
exec(s44[s44.index('exec(open(P+"camk.py")'):s44.index("hide(FT,")].replace("sc.camera","sc.camera"))
for M_ in MM[5:]: hide(M_,[(5.2,26.9)])
for M_ in AE: hide(M_,[(18.3,24.4)])
hide(FA,[(22.3,27.5)]); hide(SL,[(5.4,11.1),(19.2,23.6)]); hide(BO,[(-1,99)])
for n_ in ("head","ear","hair","brow","lash","collar"): hide(bpy.data.objects[n_],[(5.5,23.9)])
hide(GB,[(2.4,9.6)]); hide(bpy.data.objects["br"],[(2.4,10.5),(22.5,27.1)]); hide(bpy.data.objects["dots"],[(7.8,19.3)]); hide(bpy.data.objects["dotg"],[(21.0,23.9)]); hide(FR,[(-1,99)])
for n_,k in (("head",.22),("ear",.22)):
    o=bpy.data.objects[n_]; m=o.modifiers.new("d","DECIMATE"); m.ratio=k; bpy.context.view_layer.update(); hr=o.hide_render; me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data=me; print("DEC",n_,len(me.vertices))
tail=s44[s44.index("e=sc.eevee"):]; exec(tail.replace("gtao_distance=1.6","gtao_distance=4."))
