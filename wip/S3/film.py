exec(open("/home/claude/uang/base.py").read())
T=TOTAL; eout=lambda x:1-(1-clamp(x))**3
mSTG=mat("stage","#1B161D",.22,.0,.9,.02); mGLDc=mat("gold","#F2A93B",.20,.85,.3,.16); mGLD2=mat("gold2","#C97F1C",.28,.85,.2,.10); mEGG=mat("egg","#E0A477",.36,0,.45,.05)
mFW=mat("figw","#D3D2D9",.26,0,.8,.03); mFR=mat("figr",RED,.22,0,.9,.18); mNOTE=mat("note","#D81E30",.5,0,.1,.16); mNOTL=mat("notel","#FFD9D6",.5,0,.1,.18); mBAND=mat("band","#FFFFFF",.35,0,.4,.2)
mPAP=mat("paper","#F4B9B4",.6,0,0,.08); t_=NT(mPAP.node_tree); g_=t_.n("ShaderNodeTexCoord"); s_=t_.n("ShaderNodeSeparateXYZ"); t_.l.new(g_.outputs["Object"],s_.inputs[0]); wv=t_.math("SINE",t_.math("MULTIPLY",s_.outputs[2],150.)); t_.l.new(t_.mix(t_.srange(wv,-.6,.6),lin("#C6323F"),lin("#FFE3DF")),mPAP.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
# ---------- tracks: bulk f-curves ----------
FR=list(range(-1,NF+1)); TR={}
def key(o,p,v,ob=None):
    TR.setdefault((o,p),[]).append(tuple(v) if hasattr(v,"__len__") else (v,))
def flush():
    for (o,p),L in TR.items():
        A=np.array(L,np.float32); idb=o; assert len(A)==len(FR),(o.name,p,len(A))
        if not idb.animation_data: idb.animation_data_create()
        if not idb.animation_data.action: idb.animation_data.action=bpy.data.actions.new(o.name)
        for i in range(A.shape[1]):
            fc=idb.animation_data.action.fcurves.new(p,index=i); y=A[:,i]
            if np.ptp(y)<1e-6: fc.keyframe_points.add(1); fc.keyframe_points[0].co=(0,y[0]); continue
            fc.keyframe_points.add(len(FR)); fc.keyframe_points.foreach_set("co",np.stack([np.array(FR,np.float32),y],1).ravel()); fc.keyframe_points.foreach_set("interpolation",[1]*len(FR)); fc.update()
def S(o,s): s=max(s,1e-4); key(o,"scale",(s,s,s)); key(o,"hide_render",s<2e-3)
def multi(name,parts):   # join finished helper objects into one mesh datablock
    bpy.ops.object.select_all(action="DESELECT")
    for p in parts:
        p.select_set(True); bpy.context.view_layer.objects.active=p
    bpy.context.view_layer.update()
    for p in parts:
        bpy.context.view_layer.objects.active=p
        for m in list(p.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.context.view_layer.objects.active=parts[0]; bpy.ops.object.join(); o=bpy.context.object; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); me=o.data; me.name=name; me.use_auto_smooth=True; bpy.data.objects.remove(o); return me
def inst(name,me,parent=None): return obj(name,me,None,parent)
# ---------- meshes ----------
def coin():
    R,h=.42,.07; a=lathe("c",[(0,-h+.02),(R*.80,-h+.02),(R*.84,-h),(R*.97,-h),(R,-h+.025),(R,h-.025),(R*.97,h),(R*.84,h),(R*.80,h-.02),(0,h-.02)],mGLDc,n=48)
    pts=[]; 
    for i in range(10): r=.24 if i%2==0 else .11; b=math.pi/2+i*math.pi/5; pts.append((r*math.cos(b),r*math.sin(b)))
    vs=[(x,y,h-.03) for x,y in pts]+[(x*.86,y*.86,h+.004) for x,y in pts]; st=pyd("st",vs,[(i,(i+1)%10,10+(i+1)%10,10+i) for i in range(10)]+[tuple(range(10,20))],mGLD2); st.data.polygons.foreach_set("use_smooth",[False]*11)
    ed=[lathe(f"e{i}",[(0,-h+.03),(.012,-h+.03),(.012,h-.03),(0,h-.03)],mGLD2,loc=(R*math.cos(i*math.pi/18),R*math.sin(i*math.pi/18),0),n=6) for i in range(36)]
    return multi("coin",[a,st]+ed)
def bundle():
    b=cube("b",(1.05,.58,.30),mPAP,bev=.018); top=[cube(f"t{s}",(1.06,.59,.022),mNOTE,loc=(0,0,s*.151),bev=.008) for s in (-1,1)]
    ins=cube("i",(.92,.46,.012),mNOTL,loc=(0,0,.166),bev=.004); ins2=cube("i2",(.86,.40,.012),mNOTE,loc=(0,0,.170),bev=.004); band=cube("bd",(.26,.605,.345),mBAND,bev=.012)
    c1=lathe("c1",[(0,0),(.12,0),(.12,.012),(0,.012)],mNOTL,loc=(.30,0,.172),n=32); c2=lathe("c2",[(0,0),(.12,0),(.12,.012),(0,.012)],mNOTL,loc=(-.30,0,.172),n=32); dot=lathe("d",[(0,0),(.07,0),(.07,.01),(0,.01)],mRED,loc=(0,0,.172),n=32)
    return multi("bundle",[b]+top+[ins,ins2,band,c1,c2,dot])
def note():
    n=10; vs=[]; fs=[]; m=[]
    W_=[(-.5,-.24),(-.43,-.17),(.43,.17),(.5,.24)]
    xs=[-.5,-.44]+[-.44+.88*i/8 for i in range(1,8)]+[.44,.5]; ys=[-.24,-.18,.18,.24]; z=lambda x,y:.09*math.sin(x*4.2)+.05*y
    vs=[(x,y,z(x,y)) for x in xs for y in ys]; k=len(ys)
    for i in range(len(xs)-1):
        for j in range(k-1): fs.append((i*k+j,(i+1)*k+j,(i+1)*k+j+1,i*k+j+1)); m.append(0 if (i in (0,len(xs)-2) or j!=1 or i in (4,5)) else 1)
    me=bpy.data.meshes.new("note"); me.from_pydata(vs,[],fs); me.materials.append(mNOTE); me.materials.append(mNOTL); me.polygons.foreach_set("material_index",m); me.polygons.foreach_set("use_smooth",[True]*len(fs)); return me
def egg():
    p=[]; n=28
    for i in range(n+1): a=math.pi*i/n; z=-math.cos(a); p.append((.36*math.sin(a)*(1-.13*z),.47*z*(1.06 if z>0 else .94)+.442))
    p[0]=(0,p[0][1]); p[-1]=(0,p[-1][1]); return multi("egg",[lathe("eg",p,mEGG,n=48)])
def figure(m):   # doll facing -y, feet at z=0
    b=lathe("bd",[(0,0),(.50,0),(.60,.05),(.62,.16),(.58,.42),(.47,.82),(.34,1.12),(.22,1.27),(0,1.32)],m,n=56); h=sphere("hd",.56,m,None,(0,0,1.72)); ps=[b,h,torus("nk",.27,.055,mCHR if m is mFR else mRED,None,(0,0,1.24),n=48)]
    for s in (-1,1):
        e=sphere("ey",.085,mINK,None,(s*.19,-.505,1.80),24); e.scale=(1,.6,1.35); ps.append(e); w=sphere("ew",.028,mWHT,None,(s*.19+.025,-.565,1.845),10); ps.append(w); a=sphere("ar",.17,m,None,(s*.62,-.12,.80),24); a.scale=(.8,.9,1.35); a.rotation_euler=(0,s*-.35,0); ps.append(a)
    sm=[]
    for i in range(23): a=math.radians(215+110*i/22); x,z=.17*math.cos(a),.17*math.sin(a)+1.70; y=-math.sqrt(max(0,.565**2-x*x-(z-1.72)**2)); sm.append(sphere("sm",.024,mINK,None,(x,y,z),10))
    return multi("fig",ps+sm)
COIN,BUN,NOTE,EGG,FW_,FR_=coin(),bundle(),note(),egg(),figure(mFW),figure(mFR)
# ---------- stage ----------
RS=4.2; STG=empty("stg")
lathe("disc",[(0,-.9),(5.6,-.9),(5.95,-.8),(6.0,-.55),(6.0,-.22),(5.9,-.06),(5.75,0),(0,0)],mSTG,STG,n=128); lathe("dr",[(5.99,-.50),(6.05,-.48),(6.05,-.32),(5.99,-.30)],mRED,STG,n=128); torus("dr2",5.35,.022,mSIL,STG,(0,0,.005),n=128)
lathe("t1",[(2.05,0),(2.12,.03),(2.12,.68),(2.04,.78),(0,.78)],mCHR,STG,n=96); lathe("t1r",[(2.11,.30),(2.16,.32),(2.16,.44),(2.11,.46)],mRED,STG,n=96); lathe("t1t",[(0,.79),(1.95,.79),(1.95,.80),(0,.80)],mWHT,STG,n=96)
lathe("t2",[(.92,.8),(.97,.83),(.97,1.42),(.90,1.5),(0,1.5)],mCHR,STG,n=72); lathe("t2t",[(0,1.505),(.86,1.505),(.86,1.51),(0,1.51)],mWHT,STG,n=72)
TRAY=empty("tray"); lathe("trc",[(0,-6),(.13,-6),(.13,-.2),(.5,-.1),(0,-.1)],mSIL,TRAY,n=48); lathe("trd",[(0,-.12),(1.9,-.12),(2.0,-.08),(2.02,0),(1.96,.05),(0,.05)],mCHR,TRAY,n=96); lathe("trr",[(2.015,-.07),(2.06,-.06),(2.06,.0),(2.015,.01)],mRED,TRAY,n=96); lathe("trt",[(0,.052),(1.86,.052),(1.86,.06),(0,.06)],mWHT,TRAY,n=96)
# ---------- actors ----------
ANG=[math.radians(-90+36*i) for i in range(10)]; FIG=[]
for i in range(10):
    o=inst(f"fig{i}",FR_ if i==0 else FW_); FIG.append(o)
EGP=[Vector((1.42*math.cos(math.radians(-90+360/7*(i+.5))),1.42*math.sin(math.radians(-90+360/7*(i+.5))),.80)) for i in range(7)]+[Vector((.50*math.cos(math.radians(a)),.50*math.sin(math.radians(a)),1.51)) for a in (-90,30,150)]
EGO=[inst(f"egg{i}",EGG) for i in range(10)]
CO=[[inst(f"co{i}_{k}",COIN) for k in range(10)] for i in range(10)]
C2=inst("c_old",COIN)     # the single coin under the "before" egg
rng=random.Random(5)
PL=[]   # money piles: bundle, target, landing time (in loop time tl), jitter
def pile(cx,cy,yaw,n,t0,dt,sc_,fig):
    for k in range(n): PL.append((inst("bu",BUN),Vector((cx+rng.uniform(-.05,.05),cy+rng.uniform(-.04,.04),(.17+.345*k)*sc_)),yaw+rng.uniform(-.16,.16),t0+dt*k,sc_,fig))
pile(-1.13,-4.35,.12,5,.20,.32,1.0,0); pile(1.13,-4.35,-.15,5,.36,.32,1.0,0)
for i in range(1,10):
    a=ANG[i]; d=1 if i<5 else -1
    if i==5: p=Vector((0,2.95,0)); 
    else: b=a+d*math.radians(17); p=Vector((RS*math.cos(b),RS*math.sin(b),0))
    pile(p.x,p.y,a+math.pi/2,4,-3.0+.06*i,.11,.86,i)
RAIN=[(inst(f"nt{i}",NOTE),rng.uniform(-5.6,5.6),rng.uniform(-6.6,4.5),rng.uniform(0,9),rng.uniform(1.6,2.6),[rng.uniform(-3,3) for _ in range(3)],rng.uniform(0,6.28),rng.uniform(.75,1.05)) for i in range(110)]
# ---------- 3D words ----------
W=[]
def fw(name,s,h,m,loc,a,b,rx=0.,**k): e=text(name,s,h,m,None,loc,**k); e.rotation_euler=(rx,0,0); W.append((e,a,b)); return e
fw("mil","1 MILIAR",.40,mSIL,(0,-5.45,.30),1.55,3.35,-.18,depth=.12)
fw("t1k","1 TELUR = 1 KOIN",.31,mSIL,(0,-5.35,.35),10.25,11.55,-.6,depth=.08)
fw("x10","×10",.75,mRED,(-1.15,-5.0,.50),12.85,14.6,-.5,depth=.16)
fw("e10","10 TELUR",.50,mSIL,(0,-4.7,.40),15.45,16.75,-.6,depth=.12)
TZ=3.95; NT_=[17.45+.20*k for k in range(10)]
for k in range(9): fw(f"n{k}",str(k+1),.75,mRED,(1.5,-.3,TZ+1.0),NT_[k]-.02,NT_[k+1]-.02,-.2,depth=.14); W[-1]=W[-1]+(.10,)
fw("n9","10 KOIN",.42,mRED,(0,-2.1,TZ-.55),NT_[9],20.35,-.2,depth=.12)
fw("dul","DULU",.25,mINK,(-1.0,-2.1,TZ-.42),20.55,24.0,-.2,depth=.06); fw("skr","SEKARANG",.25,mRED,(.95,-2.1,TZ-.42),21.15,24.0,-.2,depth=.06)
fw("hrg","HARGA 10x",.40,mRED,(0,-2.1,TZ-1.02),22.85,24.05,-.2,depth=.12)
ARW=empty("arw",(0,-.35,TZ+.2)); lathe("aw",[(0,0),(.11,0),(.11,1.15),(.30,1.15),(0,1.75)],mRED,ARW,n=40)
exec(open(P+"world.py").read())
BG=[(0,"#A01220","#0A0608"),(3.6,"#A01220","#0A0608"),(4.6,"#FFFFFF","#C4C7CF"),(23.9,"#FFFFFF","#C4C7CF"),(24.8,"#A01220","#0A0608"),(T,"#A01220","#0A0608")]
for t,a,b in BG:
    for n,c in ((CA,a),(CB,b)): n.outputs[0].default_value=(*lin(c),1); n.outputs[0].keyframe_insert("default_value",frame=t*FPS)
def light(n,typ,loc,e,size,c=(1,1,1)):
    d=bpy.data.lights.new(n,typ); d.energy=e; d.color=c; d.angle=size; o=bpy.data.objects.new(n,d); col.objects.link(o); o.location=loc; o.rotation_euler=(-Vector(loc)).to_track_quat("-Z","Y").to_euler(); return o
light("key","SUN",(-5,-7,9),1.8,math.radians(6)).data.use_shadow=True; light("rim","SUN",(6,8,5),1.9,.1,(1,.72,.72)).data.use_shadow=False; light("fill","SUN",(7,-6,1),.6,.1).data.use_shadow=False
C0=((1.5,-12.4,3.9),(0,-4.2,1.75),40)
CAM=[(0,*C0),(1.2,(.6,-12.2,3.9),(0,-4.2,1.75),40),(3.4,(-1.0,-13.0,4.8),(0,-4.0,1.7),40),
(4.7,(-2.4,-20.5,14.0),(0,-.2,1.3),40),(7.0,(.6,-19.0,13.4),(0,-.2,1.2),40),(8.8,(1.8,-18.6,12.4),(0,-.4,1.2),40),
(10.3,(.9,-14.6,10.4),(0,-1.5,1.1),40),(11.3,(.3,-14.4,10.3),(0,-1.5,1.1),40),(12.9,(-1.6,-18.2,10.6),(0,-.8,1.7),40),(14.0,(-1.2,-18.0,11.6),(0,-.6,1.7),40),
(15.7,(.2,-13.9,11.0),(0,-1.1,1.3),40),(16.4,(.5,-13.6,10.4),(0,-1.0,1.5),40),(17.6,(1.3,-12.2,6.5),(0,0,TZ+.85),40),(19.8,(-.5,-12.0,6.1),(0,0,TZ+.85),40),
(21.0,(-.7,-13.2,6.3),(0,0,TZ+.62),40),(23.6,(.7,-12.8,6.2),(0,0,TZ+.62),40),(24.9,(1.9,-18.6,11.6),(0,-.3,1.7),40),(26.4,(.4,-16.2,9.8),(0,-.7,1.6),40),(T,*C0)]
exec(open(P+"camk.py").read())
def hop(x): return math.sin(math.pi*x) if 0<x<1 else 0
def arc(a,b,u,h): p=a.lerp(b,ss(u)); p.z+=h*4*u*(1-u); return p
LAND0=[t0 for _,_,_,t0,_,f in PL if f==0]
def rad(t): return RS-1.02*ss((t-13.8)/.8)*(1-ss((t-23.9)/.8))      # everybody rushes in
for f in FR:
    t=f/FPS; tl=t if t<12 else t-T
    c,g_,ln=camk(t); key(cam,"location",c); key(cam,"rotation_quaternion",(g_-c).to_track_quat("-Z","Y"))
    r=rad(t); tray=ss((t-16.65)/.75)*(1-ss((t-23.95)/.6)); tz=.2+(TZ-.2)*tray; key(TRAY,"location",(0,0,tz-.06)); S(TRAY,1 if tray>.01 else 0)
    fp=[]
    for i,o in enumerate(FIG):
        a=ANG[i]; z=0; sq=0; lean=0
        if t<4.6 or t>24:
            for t0 in (LAND0 if i==0 else [-2.6+.06*i]): z+=.16*hop((tl-t0-.03)/.24)
            if i: z+=.22*abs(math.sin(math.pi*(tl*1.7+i*.37)))*(1-ss((t-3.4)/.5) if t<12 else ss((t-24.9)/.4))
        z+=.55*hop((t-5.40-.055*i)/.32); ru=ss((t-13.75)/.2)*(1-ss((t-16.8)/.5)); z+=.30*ru*abs(math.sin(math.pi*(t*3.1+i*.41))); lean=.20*ru+.10*ru*math.sin(t*9+i)
        z+=.35*hop((t-19.55-.02*i)/.4)
        yaw=a-math.pi/2+math.pi*0; # facing the centre: -y axis must point to -(cos a, sin a)
        yaw=math.atan2(-math.sin(a),-math.cos(a))+math.pi/2
        if i==0: yaw=math.pi*(ss((t-3.7)/.8)-ss((t-26.2)/.9)) + .22*math.sin(tl*2.2)*(1 if t<3.7 else 0)
        p=Vector((r*math.cos(a),r*math.sin(a),z)); fp.append(p); key(o,"location",p); up=-.16*(1-ss((t-2.4)/.6)) if i==0 and t<12 else 0
        key(o,"rotation_euler",(lean+up*0,0,yaw)); st=1+.10*(hop((t-5.40-.055*i-.30)/.2)*-1); key(o,"scale",(1.12*(2-st),1.12*(2-st),1.12*st))
    # money piles + rain (hook and ending; loop time)
    for o,p,yaw,t0,s_,fi in PL:
        if t>=12 and t<24.0: on=0
        elif t<12: on=1-ss((t-3.55-.02*fi)/.5)
        else: on=1 if tl>t0-.62 else 0
        u=clamp((tl-t0+.60)/.60); q=p.copy(); q.z+=(4.2 if fi==0 else 8.5)*(1-u*u); 
        if t<12: q.z+=5*ss((t-3.55-.02*fi)/.6)**1.5
        if fi==0 and tl>t0: q.z+=.05*math.exp(-14*(tl-t0))*math.sin(40*(tl-t0))
        key(o,"location",q); key(o,"rotation_euler",(.5*(1-u),.35*(1-u),yaw+1.2*(1-u))); S(o,s_*on if (tl>t0-.60) else 0)
    for o,x,y,ph,sp,rv,w0,s_ in RAIN:
        on=(1-ss((t-3.3)/.6)) if t<12 else ss((t-24.2)/.6); z=9-((tl*sp+ph)%9.); key(o,"location",(x+.45*math.sin(tl*1.9+w0),y+.3*math.cos(tl*1.5+w0),z)); key(o,"rotation_euler",tuple(w0+v*tl for v in rv)); S(o,s_*on*ss(z/.5)*ss((9-z)/.7))
    # eggs
    ne=sum(1 for x in NT_ if t>=x); lift=sum(ss((t-x+.24)/.16) for x in NT_)*.14
    ep=[]
    for i,o in enumerate(EGO):
        p=EGP[i].copy(); pay=ss((t-9.95)/.2)*(1-ss((t-11.55)/.2)); p.z+=.14*pay+.35*hop((t-15.10-.10*i)/.24)+.35*hop((t-25.72-.07*i)/.24)
        wob=.13*math.sin(t*11+i*2)*ss((t-13.9)/.3)*(1-ss((t-14.9)/.3)); s=1.0*back((t-6.38-.05*i)/.32) if t<24 else 1.; s*=1+.0*i
        if t<4: s=1.
        elif t<6.38: s=1-ss((t-4.0)/.4)
        if i==7:
            sx=.95*ss((t-20.35)/.5); k=ss((t-16.95)/.5)*(1-ss((t-24.0)/.6)); top=Vector((sx,0,tz+.0+lift)); p=p.lerp(top,k); p.z+=1.2*hop(k)*.6; s*=1+.42*k
        if i==8:
            k=ss((t-20.30)/.5)*(1-ss((t-24.0)/.6)); p=p.lerp(Vector((-1.0,0,tz+.14)),k); p.z+=1.6*hop(k)*.6; p.y-=.0; s*=1+.42*k
        key(o,"location",p); key(o,"rotation_euler",(wob,wob*.7,i*.9)); S(o,s); ep.append(p)
    k=ss((t-20.45)/.4)*(1-ss((t-23.95)/.3)); key(C2,"location",(-1.0,0,tz+.07)); key(C2,"rotation_euler",(0,0,1)); S(C2,1.25*k)
    # coins
    for i in range(10):
        a=ANG[i]; home=lambda n:Vector(((r-1.02)*math.cos(a+ (0 if i else .0)),(r-1.02)*math.sin(a),.07+.14*n)) if i else Vector((.0,-(r-1.02),.07+.14*n))
        if i==0: hm=lambda n:Vector((1.02,-r-.15,.07+.14*n))
        else:
            b_=a+math.radians(15.5)*(1 if i<=5 else -1)*(r and RS/r); hm=lambda n,b_=b_:Vector((r*math.cos(b_),r*math.sin(b_),.07+.14*n))
        for n,o in enumerate(CO[i]):
            h=hm(n); s=1.; rot=n*.7+i
            if n==0:
                t0=8.40+.05*i; u=clamp((t-t0+.3)/.3); h=h.copy(); h.z+=4*(1-u*u); s=1. if t>t0-.3 else 0
                e=EGP[i]+Vector((0,0,.07)); u=clamp((t-9.35-.03*i)/.6); w=clamp((t-11.45-.02*i)/.5)
                if t>9.3 and t<12.2: h=arc(hm(0),e,u,1.6) if w<=0 else arc(e,hm(0),w,1.4)
            else:
                t0=12.14+.115*n+.012*i; u=clamp((t-t0+.22)/.22); h=h.copy(); h.z+=2.6*(1-u*u); s=1. if t>t0-.22 else 0
            if i==0:       # the red doll pays all ten coins, one by one, under the egg
                j=9-n; t1=NT_[j]; u=clamp((t-t1+.50)/.50); dst=Vector((.95*ss((t-20.35)/.5),0,tz+.07+.14*(9-0)-.14*(9-0)))
                if t>t1-.5: 
                    q=Vector((.95*ss((t-20.35)/.5),0,tz+.07+lift-.14*(sum(1 for x in NT_[j+1:] if t>=x-.05))-.14 if u>=1 else tz+.07)); sd_=Vector((q.x+1.25,-.9,tz+.10)); h=arc(hm(n),Vector((2.35,-1.5,tz+.5)),u/.55,.7) if u<.55 else (Vector((2.35,-1.5,tz+.5)).lerp(q,ss((u-.55)/.45)) if u<1 else q); s=1+.25*u
            s*=1-ss((t-23.95)/.3) if t>23.9 else 1
            key(o,"location",h); key(o,"rotation_euler",(0,0,rot)); S(o,s)
    for o,a,b,*d in W: S(o,pop(t,a,b,*d) if not d else back((t-a)/.10)*(t<b))
    s=pop(t,22.55,24.05); key(ARW,"scale",(max(s,1e-4),max(s,1e-4),max(1e-4,s*(.9+.12*math.sin(t*9)))))
flush()
for a in bpy.data.actions:
    for fc in a.fcurves:
        if a.name.startswith(("w","W","Sh")): 
            for k in fc.keyframe_points: k.interpolation="LINEAR"
for o in list(sc.objects):   # children follow their parent's visibility
    if o.name in [e.name for e,*_ in W]+["tray"]:
        ac=o.animation_data.action; src=ac.fcurves.find("hide_render")
        for q in o.children_recursive:
            q.animation_data_create(); q.animation_data.action=bpy.data.actions.new(q.name); fc=q.animation_data.action.fcurves.new("hide_render"); n=len(src.keyframe_points); A=np.empty(n*2,np.float32); src.keyframe_points.foreach_get("co",A); fc.keyframe_points.add(n); fc.keyframe_points.foreach_set("co",A)
e=sc.eevee; sc.render.engine="BLENDER_EEVEE"; sc.render.resolution_x,sc.render.resolution_y=1080,1920; sc.render.fps=FPS; sc.frame_start,sc.frame_end=0,NF-1
e.taa_render_samples=11; e.use_gtao=True; e.gtao_distance=.6; e.use_soft_shadows=True; e.shadow_cascade_size="2048"; e.use_motion_blur=True; e.motion_blur_shutter=.5; e.motion_blur_steps=1; e.motion_blur_max=40; e.use_bloom=True; e.bloom_intensity=.045; e.bloom_threshold=.95; e.bloom_radius=5.5
sc.view_settings.view_transform="Standard"; sc.render.image_settings.file_format="JPEG"; sc.render.image_settings.quality=96; sc.render.use_persistent_data=True
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=P+"film.blend"); print("SAVED",len(bpy.data.objects))
