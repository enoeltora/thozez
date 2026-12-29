import sys; sys.path.insert(0,"/home/claude/real")
import __main__
from watch import *
import json
from bpy_extras.object_utils import world_to_camera_view as w2c
A=sys.argv[sys.argv.index("--")+1:]; MODE=A[0]; D_="/home/claude/real/"; FPS=24; TOTAL=22.5; V=Vector
WORDS=json.load(open(D_+"narration_words.json"))
def w_(k,i=0): return [w[1] for w in WORDS if w[0].lower().strip(".,?:")==k][i]
# backdrop far behind the whole watch
bd=bpy.data.objects["bdp"]; bd.location.z=-70; bd.scale=(2.7,2.7,1)
# ================= case, strap, crown =================
CS=empty("case",WATCH); CS.location=(*C0,0); BRSH=metal("brsh",(.46,.47,.50),.24,.6,"lathe",scr=.06); DIAL=metal("dial",(.62,.006,.014),.27,.82,"lathe",scr=.012); P(DIAL).inputs["Coat Weight"].default_value=1; P(DIAL).inputs["Coat Roughness"].default_value=.04; IV=plain("iv",(.86,.83,.78),.35,.3)
lathe("cs",[(0,-1.05),(4.45,-1.05),(4.92,-.62),(4.98,-.45),(4.98,.95),(4.90,1.12),(4.60,1.20),(4.24,1.20),(4.24,-.70),(0,-.70)],BRSH,CS,256,.035)
def lug(sx,sy): g=Polygon([(0,.75),(1.2,.75),(2.05,.35),(2.30,-.35),(2.10,-.85),(1.6,-.80),(1.2,-.95),(0,-.95)]).buffer(.10).buffer(-.10); o=flat("lug",g,0,.78,POL,CS,.06,4); o.matrix_local=Matrix.Translation((sx*2.55,sy*3.95,0))@Matrix(((0,0,1,0),(sy,0,0,0),(0,1,0,0),(0,0,0,1)))
for sx in(-1,1):
    for sy in(-1,1): lug(sx,sy)
CRN=empty("crown",CS); CRN.matrix_local=Matrix.Translation((4.95,0,.25))@Matrix.Rotation(math.pi/2,4,'Y'); flat("cr",gear(.60,34,.02,0,.55,add=.028),.44,.52,POL,CRN,.03); lathe("cr2",[(0,-.1),(.30,-.1),(.30,.2),(0,.2)],BRSH,CRN); lathe("cr3",[(0,.66),(.50,.68),(.44,.76),(0,.79)],POL,CRN,64,.03)
LEA=plain("lea",(.022,.018,.018),.62,.0); t=LEA.node_tree; N=t.nodes.new; tc=N("ShaderNodeTexCoord"); vo=N("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value=9; no=N("ShaderNodeTexNoise"); no.inputs["Scale"].default_value=28; mm=N("ShaderNodeMath"); mm.operation="ADD"; bp=N("ShaderNodeBump"); bp.inputs["Strength"].default_value=.5; bp.inputs["Distance"].default_value=.05
for a,b in ((tc.outputs["Object"],vo.inputs[0]),(tc.outputs["Object"],no.inputs[0]),(vo.outputs[0],mm.inputs[0]),(no.outputs[0],mm.inputs[1]),(mm.outputs[0],bp.inputs["Height"]),(bp.outputs[0],P(LEA).inputs["Normal"])): t.links.new(a,b)
def strap(sy):
    pth=[(5.05+.0*k,.05) for k in range(1)]+[(5.05+8.*math.sin(k*.055),.05-8.*(1-math.cos(k*.055))) for k in range(1,26)]; prof=[]
    for s in np.linspace(-1,1,25): prof.append((s*1.98,.24*(1-abs(s)**6)**.5+.10*(1-abs(s)**10)*(math.exp(-((abs(s)-.62)/.22)**2)*-.35+1)))
    vs=[];K=len(prof)
    for i,(y,z) in enumerate(pth):
        a=i*.055; ny,nz=math.sin(a),math.cos(a)
        for x,h in prof: vs.append((x,sy*(y+ny*h),z+nz*h))
        for x,h in prof[::-1]: vs.append((x,sy*(y-ny*.20),z-nz*.20))
    M2=2*K; fs=[(i*M2+j,i*M2+(j+1)%M2,(i+1)*M2+(j+1)%M2,(i+1)*M2+j) for i in range(len(pth)-1) for j in range(M2)]+[tuple(range(M2))]; o=obj("strap",vs,fs,LEA,50,CS); bm=__import__("bmesh").new(); bm.from_mesh(o.data); __import__("bmesh").ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free()
    for q in range(1,34):
        a=q*.037; y,z=5.05+8.*math.sin(a),.05-8.*(1-math.cos(a)); a2=a+.019; y2,z2=5.05+8.*math.sin(a2),.05-8.*(1-math.cos(a2)); h=.285
        for x in(-1.70,1.70): curve("st",[(x,sy*(y+math.sin(a)*h),z+math.cos(a)*h),(x,sy*((y+y2)/2+math.sin(a)*(h+.03)),(z+z2)/2+math.cos(a)*(h+.03)),(x,sy*(y2+math.sin(a2)*h),z2+math.cos(a2)*h)],.030,IV,CS,2)
    c=lathe("bar",[(0,-2.2),(.09,-2.2),(.09,2.2),(0,2.2)],POL,CS,24,.01); c.rotation_euler=(0,math.pi/2,0); c.location=(0,sy*5.12,-.05)
strap(1); strap(-1)
# ================= bezel, dial, hands: this group lifts away =================
TOP=empty("top",WATCH); TOP.location=(*C0,0)
lathe("bez",[(4.22,1.22),(4.88,1.22),(4.90,1.45),(4.62,1.86),(4.42,1.98),(4.24,1.94),(4.20,1.70)],POL,TOP,256,.03); lathe("dl",[(0,1.60),(4.19,1.60),(4.19,1.67),(0,1.67)],DIAL,TOP,256,.01); lathe("reh",[(4.19,1.67),(4.20,1.90),(4.05,1.68)],DARK,TOP,256,.0)
for k in range(60):
    a=math.radians(90-6*k); o=flat("mt",sbox(-.10 if k%5 else -.0,-.012,.10,.012),1.678,.012,IV,TOP,.002); o.rotation_euler.z=a; o.location.x=3.92*math.cos(a); o.location.y=3.92*math.sin(a)
for k in range(12):
    a=math.radians(90-30*k)
    for q in ((-.13,.13) if k==0 else (0,)): o=flat("ix",sbox(-.42,-.085,.42,.085),1.75,.15,POL,TOP,.045,4); o.rotation_euler.z=a; o.location.x=3.28*math.cos(a)-q*math.sin(a); o.location.y=3.28*math.sin(a)+q*math.cos(a)
def hand(l,w,z,ang,mat): g=Polygon([(-.55,0),(-.40,-w*.6),(0,-w),(l,-.014),(l,.014),(0,w),(-.40,w*.6)]).union(Point(0,0).buffer(w*1.25)); o=flat("hand",g,z,.055,mat,TOP,.022,3); o.rotation_euler.z=math.radians(ang); return o
hand(2.05,.15,1.93,90-304.5,POL); hand(3.10,.12,2.02,90-54,POL); SEC=empty("sec",TOP); g=unary_union([Polygon([(-.9,-.05),(0,-.028),(3.7,-.010),(3.7,.010),(0,.028),(-.9,.05)]),Point(-.95,0).buffer(.17,32),Point(0,0).buffer(.12,32)]); flat("sech",g,2.10,.035,IV,SEC,.008,2); lathe("cap",[(0,1.70),(.10,1.70),(.10,2.14),(.07,2.17),(0,2.18)],POL,TOP,48,.015)
# ================= time =================
def mono(ks):
    x=np.array([k[0] for k in ks],float); y=np.array([k[1] for k in ks],float); d=np.diff(y)/np.diff(x); m=np.r_[d[0],[0 if a*b<=0 else 3*(h0+h1)/((2*h1+h0)/a+(h1+2*h0)/b) for a,b,h0,h1 in zip(d[:-1],d[1:],np.diff(x)[:-1],np.diff(x)[1:])],d[-1]]
    def f(t):
        t=min(max(t,x[0]),x[-1]); i=min(len(x)-2,int(np.searchsorted(x,t,side="right")-1)); h=x[i+1]-x[i]; u=(t-x[i])/h; return float(y[i]*(2*u**3-3*u*u+1)+h*m[i]*(u**3-2*u*u+u)+y[i+1]*(-2*u**3+3*u*u)+h*m[i+1]*(u**3-u*u))
    return f
N0=26; TICK=w_("tick",1)-.02
ph=mono([(0,0),(2.0,16),(3.2,22.0),(w_("but"),N0-.12),(w_("stones"),N0+.02),(w_("ring"),N0+.10),(w_("knocks"),N0+.435),(w_("aside"),N0+.485),(w_("one"),N0+.500),(w_("past")+.25,N0+.517),(w_("other"),N0+.523),(TICK,N0+.5425),(TICK+.35,N0+.57),(w_("in")+.5,N0+1.6),(w_("happens"),N0+6),(w_("eight"),N0+9),(TOTAL,N0+9+8*(TOTAL-w_("eight")))])
UP0=1.55; DN0=w_("almost")-.15
def topk(t): return E((t-UP0)/1.5) if t<10 else 1-E((t-DN0)/1.6)
def pose(t):
    p=ph(t); pose_mv(p); k=topk(t); k1=min(1,k/.35); k2=max(0,(k-.22)/.78); TOP.location=(C0[0]+1.5*k2*k2,C0[1]+13*k2**1.6,1.2*E(k1)+9.5*k2**1.3); TOP.rotation_euler=(math.radians(50)*k2,math.radians(-14)*k2,0)
    _,_,w=beat(p); SEC.rotation_euler.z=math.radians(90-206-w*.75)
MOV=[BAL,FK,ESC,FW,TW,BR,TOP,SEC]
c3=V((*C0,1.0)); hd=V((-.27,-.60,.75)).normalized(); hd2=V((-.10,-.52,.85)).normalized(); br=V((2.02,-1.35,.1)); lk0=V((.10,.80,.08))
SHOTS=[(0,c3+hd*25.5,c3+hd*23.5,c3+V((0,-.1,0)),c3,50,2.8,c3+V((0,-1.5,.7))),
 (UP0+.35,V((-1.6,-9.0,9.6)),br+V((-1.0,-4.6,4.4)),V((.5,-.4,0)),br+V((-.1,.15,0)),50,2.6,br),
 (w_("but")-.35,V((-2.2,-2.0,3.5)),V((-1.75,-1.8,3.1)),V((-.12,.70,.05)),V((-.16,.72,.05)),58,2.4,lk0),
 (w_("this")-.45,V((-2.9,-2.7,5.4)),V((-2.3,-2.2,5.2)),V((-.05,1.75,.25)),V((0,1.65,.2)),50,3.0,V((0,2.0,.4))),
 (w_("one")-.70,V((-.9,-1.9,3.6)),V((-.45,-1.7,3.35)),V((-.02,.72,.05)),V((.0,.70,.05)),58,2.6,V((-.3,.9,.08))),
 (w_("other")-.35,V((-1.25,-1.35,2.75)),V((-1.10,-1.05,2.35)),V((-.34,.72,.05)),V((-.42,.76,.05)),58,2.4,V((-.52,.90,.12))),
 (w_("in")-.15,V((-2.8,-5.2,7.4)),V((-3.4,-7.6,10.2)),V((-.1,1.0,.2)),V((-.3,.7,.2)),50,3.2,V((0,1.5,.4))),
 (DN0+.15,c3+hd2*24.0,c3+hd*25.5,c3,c3+V((0,-.1,0)),50,2.8,c3+V((0,-1.5,.7)))]
TR=[0,1.5,1.25,1.15,1.05,1.0,1.4,1.7]
def pa(i,t): s=SHOTS[i]; t1=SHOTS[i+1][0] if i+1<len(SHOTS) else TOTAL; u=min(1,max(0,(t-s[0])/(t1-s[0]))); u=.6*u+.4*u*u*(3-2*u); return s[1].lerp(s[2],u),s[3].lerp(s[4],u),s[5],s[6],s[7]
def shot(t):
    i=max(k for k in range(len(SHOTS)) if SHOTS[k][0]<=t); c,g,l,f,fo=pa(i,t); T=TR[i]
    if i and t<SHOTS[i][0]+T: w=E((t-SHOTS[i][0])/T); q=pa(i-1,SHOTS[i][0]-1e-3); c=q[0].lerp(c,w); g=q[1].lerp(g,w); l=q[2]+(l-q[2])*w; f=q[3]+(f-q[3])*w; fo=q[4].lerp(fo,w)
    return c,g,l,f,fo
def cam(t):
    c,g,l,f,fo=shot(t); camera(c,g,l,f,fo); dist=(V(fo)-c).length; sc.camera.data.dof.aperture_fstop=f*(1 if dist<7 else 1.0)*.22 if False else f
def key(fr):
    for o in MOV+[sc.camera]: o.keyframe_insert("location",frame=fr); o.keyframe_insert("rotation_euler",frame=fr)
    sc.camera.data.dof.keyframe_insert("focus_distance",frame=fr)
sc.camera.rotation_mode="XYZ"; r=sc.render; r.use_motion_blur=True; r.motion_blur_shutter=.45
def anchors(t):
    pose(t); cam(t); bpy.context.view_layer.update()
    def Q(v): q=w2c(sc,sc.camera,V(v)); return [round(q.x*1080,1),round((1-q.y)*1920,1)]
    s=FK.matrix_world@V((*lk(60),.15)); s2=FK.matrix_world@V((*lk(120),.15)); e=ESC.matrix_world@V((*pl(.97,0),.05)); return {"spring":Q(br+V((.45,.65,.2))),"fork":Q(FK.matrix_world@V((-.34,-.02,.10))),"ruby":Q(s),"ruby2":Q(s2),"ring":Q((-1.05,2.05,.72))}
def rend(t,p,n):
    for o in MOV+[sc.camera]: o.animation_data_clear()
    sc.camera.data.animation_data_clear(); h=.5/FPS
    for fr,tt_ in((9,t-h),(11,t+h)): tt_=max(0,min(TOTAL,tt_)); pose(tt_); cam(tt_); key(fr)
    hair(beat(ph(t))[0]); sc.frame_set(10); sc.cycles.seed=n; sc.render.filepath=p; bpy.ops.render.render(write_still=True)
bpy.context.preferences.edit.keyframe_new_interpolation_type="LINEAR"
w0,h0=(int(x) for x in os.environ.get("RES","576x1024").split("x")); r.resolution_x,r.resolution_y=w0,h0; sc.cycles.samples=int(os.environ.get("SMP","12"))
if MODE=="ticks":
    ts=np.arange(0,TOTAL,.002); w=np.array([beat(ph(t))[2] for t in ts]); n=np.floor(w+.06); out=[round(float(ts[i]),3) for i in range(1,len(ts)) if n[i]>n[i-1]]; json.dump({"t":out,"lock":TICK},open(D_+"ticks.json","w")); print("ticks",len(out),[x for x in out if 4<x<18],"lock",TICK)
elif MODE=="test":
    for a in A[1:]: t=float(a); t0=time.time(); rend(t,f"{D_}test/t_{t:05.2f}.png",int(t*FPS)); json.dump({"v":(0,0),"p":anchors(t)},open(f"{D_}anch/a_{int(round(t*FPS)):05d}.json","w")); print("T",t,round(time.time()-t0,1),flush=True)
else:
    for fi in range(int(A[1]),int(A[2])):
        p=f"{D_}frames/f_{fi:05d}.png"
        if os.path.exists(p): continue
        t=fi/FPS; rend(t,p,fi); json.dump({"v":(0,0),"p":anchors(t)},open(f"{D_}anch/a_{fi:05d}.json","w"))
