import sys; sys.path.insert(0,"/home/claude/pen")
from parts import *
import json,time,subprocess
from bpy_extras.object_utils import world_to_camera_view as w2c
A=sys.argv[sys.argv.index("--")+1:]; MODE=A[0]; D_="/home/claude/pen/"; FPS=30; TOTAL=21.2
WORDS=json.load(open(D_+"narration_words.json"))
def w_(k,i=0): return [w[1] for w in WORDS if w[0].lower().strip(".,?:")==k][i]
sc.render.film_transparent=False
# ---- backdrops live on the camera: soft glow, light or dark
camera((0,-5,1),(0,0,1),50,2); CAM=sc.camera
def bdrop(n,edge,mid):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N=t.nodes.new; e=N("ShaderNodeEmission"); o=N("ShaderNodeOutputMaterial"); tc=N("ShaderNodeTexCoord"); g=N("ShaderNodeTexGradient"); g.gradient_type="SPHERICAL"; mp=N("ShaderNodeMapping"); mp.vector_type="TEXTURE"; mp.inputs["Scale"].default_value=(4.6,7.0,1); c=N("ShaderNodeValToRGB"); c.color_ramp.interpolation="EASE"; q=c.color_ramp.elements; q[0].color=(*edge,1); q[1].color=(*mid,1)
    for a,b in ((tc.outputs["Object"],mp.inputs[0]),(mp.outputs[0],g.inputs[0]),(g.outputs[0],c.inputs[0]),(c.outputs[0],e.inputs[0]),(e.outputs[0],o.inputs[0])): t.links.new(a,b)
    m.shadow_method="NONE"; q=obj(n,[(-9,-12,0),(9,-12,0),(9,12,0),(-9,12,0)],[(0,1,2,3)],m,par=CAM); q.location=(0,0,-9); return q
BL=bdrop("bl",(.30,.285,.32),(1.0,.97,1.02)); BD=bdrop("bd",(.0022,.002,.0032),(.046,.038,.046)); 
def fit(o,l): k=50/l; o.scale=(k,k,1)
ROOMO=list(SET.children)+[o for o in bpy.data.objects if o.name.startswith("gb")]+[SO]
# ---- pen pose and the true click cycle
BASE=Matrix.Translation((-.12,-.55,TOPZ+.052))@Matrix.Rotation(math.radians(-25),4,'Z')@Matrix.Rotation(math.radians(24),4,'Y'); Q=BASE.to_quaternion()
def ax(z): return BASE@Vector((0,0,z))
CDIR=Vector((-.24,-.96,.16)).normalized(); lc=Q.inverted()@CDIR; FACE=math.degrees(math.atan2(lc.y,lc.x))
DN=-.215; TU=-.176; EXT=-.12
# click = press start, press end, turned, release start, landed, (home)
CL=[(.42,.56,.60,.68,.78),(1.55,1.69,1.73,1.82,1.90,2.02),(w_("push")-.02,w_("teeth")+.1,w_("twist")+.25,w_("go")-.05,w_("catches")+.35),(w_("push",1),w_("again")+.25,w_("more")+.05,w_("finds")-.05,w_("gap")+.25,w_("throws")+.28),(w_("click",1)-.05,w_("click",1)+.09,w_("click",1)+.13,w_("click",1)+.21,w_("click",1)+.31),(w_("little",1)-.05,w_("little",1)+.09,w_("little",1)+.13,w_("little",1)+.21,w_("little",1)+.29,w_("little",1)+.41)]
def slide(th): # height of the turning part while it rides on the ledges (th inside one 90 degree cell)
    a=th+9
    if a<=54: return -.17+SLP*(a-12)
    if a<=78: return -.17+SLP*2.083*.84*(a-54)
    return -.17+SLP*2.083*.84*24+SLP*(a-78)
def mech(t):
    th,z=0.,0.; base=0
    for i,c in enumerate(CL):
        if t<c[0]: break
        s0=0. if i%2==0 else 45.; z0=0. if i%2==0 else EXT; end=45. if i%2==0 else 90.; th,z=s0,z0
        if t<c[1]: z=z0+(DN-z0)*E((t-c[0])/(c[1]-c[0]))
        elif t<c[2]: u=E((t-c[1])/(c[2]-c[1])); th=s0+16*u; z=DN+(TU-DN)*u
        elif t<c[3]: th=s0+16; z=TU
        elif t<c[4]:
            u=(t-c[3])/(c[4]-c[3]); u=u*u*(1.6-.6*u) if i in(2,3) else u; th=s0+16+(end-s0-16)*u; k=min(1,u/.12); z=TU+(slide(th)-TU)*k
        else:
            th=end; z=EXT if i%2==0 else 0.
            if i%2: v=(t-c[4])/(c[5]-c[4]); z=slide(90)*(1-min(1,max(0,v))**1.7)
        base=90*(i//2)
    d=(th-16)%45; sep=SAWH*(d/22.5 if d<22.5 else (45-d)/22.5)
    return base+th,z,z+.0+sep-.0028+.003
def seg(t,a,b,c,d): return E((t-a)/(b-a))*(1-E((t-c)/(d-c)))
T1=2.62; T2=w_("push")-.12; T3=w_("gone")+.18      # world changes
GRIP=bpy.data.objects['grip']; GM=M('gm',(.9,.87,.9),.05,coat=1,alpha=.02)
def world(t): return "room" if t<T1 or t>=T3 else("light" if t<T2 else"dark")
XF=.22
def pose(t):
    th,zr,zp=mech(t); x=seg(t,T1-.05,T1+1.0,T2-.75,T2+.12); up=E((t-T1+.05)/1.05)*(1-E((t-T3+.45)/.75)); roll=-45*E((t-w_("tip")-.05)/.75)*(1-E((t-w_("tip",1)-.1)/.7)); R0=FACE-26
    PEN.matrix_world=BASE@Matrix.Rotation(math.radians(roll),4,'Z')
    spin=90*E((t-w_("part")+.15)/.75) if t<T2+.1 else 0
    for n in("sleeve","plunger","cam"): PART[n].rotation_euler.z=math.radians(R0)
    PART["cam"].rotation_euler.z+=math.radians(th+spin)
    PART["cam"].location.z=zr; PART["refill"].location.z=zr-.55*x; PART["plunger"].location.z=zp+1.15*x; PART["sleeve"].location.z=.68*x; PART["upper"].location.z=3.1*up; PART["lower"].location.z=-1.35*x; PART["nose"].location.z=-1.75*x; PART["spring"].location.z=-1.0*x
    PART["upper"].rotation_euler.z=math.radians(-roll)
    P=spring(.45,.833+zr); [setattr(q,"co",(*v,1)) for q,v in zip(SPR.data.splines[0].points,P)]
    return zr,zp
def setw(w):
    room=w=="room"
    for o in ROOMO: o.hide_render=not room
    BL.hide_render=w!="light"; BD.hide_render=w!="dark"; L[0].data.energy=26 if room else 90; bg.inputs[1].default_value={"room":.40,"light":.75,"dark":.62}[w]
    GRIP.data.materials[0]=GM if w=='dark' else BLK
    CLR.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(.10,.09,.11,1) if w=="light" else (.9,.87,.9,1)
    sc.view_settings.exposure={"room":0.,"light":.1,"dark":-.55}[w]
# ---- camera: rides along the pen axis; (time, z0, z1, off0, off1, lens, fstop)
def off(x,y,z): return Vector((x,y,z))
H0=(1.40,off(-1.55,-5.9,.95)); 
SHOTS=[(0,1.52,1.50,off(-1.45,-5.9,.98),off(-1.0,-5.3,.80),62,1.8),
 (T1-.35,2.35,2.18,off(-.5,-4.4,.55),off(-.1,-2.9,.36),62,2.4),
 (T2-.55,2.08,2.04,off(-.62,-1.98,.34),off(-.42,-1.80,.26),66,3.2),
 (w_("go"),2.03,2.03,off(-.36,-1.62,.20),off(-.42,-1.55,.24),66,3.2),
 (w_("tip")-.30,.05,.07,off(-.55,-1.9,.30),off(-.35,-1.75,.22),66,3.0),
 (w_("push",1)-.45,2.05,2.03,off(-.52,-1.80,.32),off(-.40,-1.58,.22),66,3.2),
 (w_("throws")-.55,.60,.56,off(-.45,-2.3,.32),off(-.40,-2.15,.28),62,3.0),
 (w_("tip",1)-.15,.08,.11,off(-.45,-1.8,.25),off(-.55,-1.9,.30),66,3.0),
 (w_("gone")+.0,1.50,1.52,off(-1.0,-5.7,.8),off(-1.45,-5.9,.98),62,1.8)]
TR=.85
def pa(i,t):
    s=SHOTS[i]; t1=SHOTS[i+1][0] if i+1<len(SHOTS) else TOTAL; u=min(1,max(0,(t-s[0])/(t1-s[0]))); u=.5*u+.5*u*u*(3-2*u); return s[1]+(s[2]-s[1])*u,s[3].lerp(s[4],u),s[5],s[6]
def shot(t):
    i=max(k for k in range(len(SHOTS)) if SHOTS[k][0]<=t); z,o,l,f=pa(i,t); T=1.25 if i==len(SHOTS)-1 else TR
    if i and t<SHOTS[i][0]+T: w=E((t-SHOTS[i][0])/T); z0,o0,l0,f0=pa(i-1,SHOTS[i][0]-1e-3); z=z0+(z-z0)*w; o=o0.lerp(o,w); l=l0+(l-l0)*w; f=f0+(f-f0)*w
    far=min(1,max(0,(-o.y-2.2)/3)); g=ax(z)+Vector((.02*far,0,-.10*far)); return ax(z)+o,g,l,f,ax(z)
def blur_vec(t):
    if t<.05 or t+1/FPS>=TOTAL: return(0,0)
    a=shot(t); b=shot(t+1/FPS); q=(b[1]-b[0]).to_track_quat("-Z","Y").to_matrix().transposed(); p=q@(a[4]-b[0]); p2=q@(a[4]-a[0]) ; q0=(a[1]-a[0]).to_track_quat("-Z","Y").to_matrix().transposed(); p2=q0@(a[4]-a[0]); f=b[2]/36*1920
    return (round(f*(p.x/-p.z-p2.x/-p2.z),1),round(-f*(p.y/-p.z-p2.y/-p2.z),1))
def anchors(t):
    c,s=math.cos,math.sin; f=math.radians(FACE)
    def P(n,z,r,a): v=PART[n].matrix_world@Vector((r*c(a),r*s(a),z)); q=w2c(sc,CAM,v); return [round(q.x*1080,1),round((1-q.y)*1920,1)]
    bpy.context.view_layer.update(); R=math.radians(FACE-26); L2=lambda n,z,r,d:P(n,z,r,math.radians(d))
    q=PART["cam"].matrix_world@Vector((0,0,2.16)); q=w2c(sc,CAM,q); z=PART["spring"].matrix_world@Vector((0,0,.62)); z=w2c(sc,CAM,z); pl=w2c(sc,CAM,PART["plunger"].matrix_world@Vector((0,0,2.75)))
    return {"cam":[q.x*1080,(1-q.y)*1920],"spring":[z.x*1080,(1-z.y)*1920],"button":[pl.x*1080,(1-pl.y)*1920],"ledge":L2("sleeve",2.165,.088,54),"gap":L2("sleeve",2.30,.088,90)}
setup(smp=int(os.environ.get("SMP","6")))
def rend(t,p):
    pose(t); c,g,l,f,fo=shot(t); camera(c,g,l,f,fo+(c-fo).normalized()*.08); fit(BL,l); fit(BD,l)
    w=world(t); near=[(T,a,b) for T,a,b in((T1,"room","light"),(T2,"light","dark"),(T3,"dark","room")) if abs(t-T)<XF]
    if near:
        T,a,b=near[0]; k=E((t-T+XF)/(2*XF)); ims=[]
        for i,x in enumerate((a,b)): setw(x); q=p[:-4]+f"_{i}_.png"; sc.render.filepath=q; bpy.ops.render.render(write_still=True); ims.append(q)
        subprocess.run(['python3',D_+'mixim.py',*ims,str(k),p],check=True); [os.remove(q) for q in ims]
    else: setw(w); sc.render.filepath=p; bpy.ops.render.render(write_still=True)
if MODE=="test":
    for a in A[1:]: t=float(a); t0=time.time(); rend(t,f"{D_}test/t_{t:05.2f}.png"); json.dump({"v":(0,0),"p":anchors(t)},open(f"{D_}anch/a_{int(round(t*30)):05d}.json","w")); print("T",t,round(time.time()-t0,1))
else:
    for fi in range(int(A[1]),int(A[2])):
        p=f"{D_}frames/f_{fi:05d}.png"
        if os.path.exists(p): continue
        t=fi/FPS; rend(t,p); json.dump({"v":blur_vec(t),"p":anchors(t)},open(f"{D_}anch/a_{fi:05d}.json","w"))
