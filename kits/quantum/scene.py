import sys; sys.path.insert(0,"/home/claude/quant")
from model import *
import json
from bpy_extras.object_utils import world_to_camera_view as w2c
A=sys.argv[sys.argv.index("--")+1:]; MODE=A[0]; D_="/home/claude/quant/"; FPS=24; TOTAL=25.25; V=Vector
WORDS=json.load(open(D_+"narration_words.json"))
def w_(k,i=0): return [w[1] for w in WORDS if w[0].lower().strip(".,?:")==k][i]
OPN=w_("all",1)-.05; CLS=w_("so")+.0; HEAT=w_("heat",1)-.45
TOPR,BOT=.75,-7.0
def pose(t):
    SH.location.z=-7.5*E((t-OPN)/1.5)**1.15*(1-E((t-CLS)/1.5))
    a=E((t-5.2)/1.2)*(1-E((t-12.6)/1.0))
    for k,o in enumerate(UPR): z=-8.2+((t*1.55+k*1.5)%9.0); o.location.z=z; o.scale=(1,1,max(.001,E((z+8.2)/.5)*E((.8-z)/.5))); o.hide_render=z>.72 or z<-8.1
    for k,o in enumerate(DNR): z=.75-((t*1.25+k*1.6)%8.0); o.location.z=z; o.hide_render=z>.70 or z<-6.4
    for i,o in enumerate(QB): # the tiny parts lose their calm when heat arrives
        d=(t-HEAT-.07*((i*5)%13)); f=2.2*(1+.12*math.sin(t*3+i))
        if d>0 and t<CLS+1.2: f*=max(.03,1-1.2*E(d/.35))+ (1.4*max(0,math.sin(t*31+i*2.3))**3*math.exp(-d*1.6))
        P(o.data.materials[0]).inputs["Emission Strength"].default_value=f
def hel(z,a,r,up): a=math.radians(a); return V((r*math.sin(a),-r*math.cos(a),z+up))
def ax(x,z,y=0): return V((x,y,z))
SHOTS=[(0,hel(-3.6,-20,31,2.8),hel(-3.7,-14,28.5,2.5),ax(0,-2.1),ax(0,-2.5),50,3.6,ax(0,-4,-1.8)),
 (2.95,hel(-.9,-38,8.4,1.6),hel(-4.3,4,7.4,1.1),ax(0,-1.0),ax(0,-4.6),50,2.6,ax(0,-2.8,-1.6)),
 (w_("helium")-.45,hel(-4.7,16,6.6,.9),hel(-3.9,30,6.0,.7),ax(.1,-4.6),ax(.25,-4.0),50,2.4,ax(.6,-4.2,-.8)),
 (w_("at")-.35,hel(-7.6,8,7.2,1.2),hel(-10.2,-18,6.4,.8),ax(0,-7.9),ax(0,-10.0),50,2.6,ax(0,-9.6,-1.0)),
 (w_("for")-.25,hel(-10.4,-24,4.1,.55),hel(-10.45,-16,2.75,.30),ax(0,-10.45),ax(0,-10.50),58,2.3,ax(0,-10.45,-.36)),
 (w_("because")-.35,hel(-10.45,10,2.25,.22),hel(-10.45,19,2.05,.30),ax(0,-10.47),ax(.0,-10.47),62,2.2,ax(0,-10.45,-.36)),
 (CLS+.35,hel(-4.0,-24,26,2.2),hel(-3.6,-20,31,2.8),ax(0,-2.9),ax(0,-2.1),50,3.6,ax(0,-4,-1.8))]
TR=[0,1.7,1.25,1.5,1.3,1.2,1.9]
def pa(i,t): s=SHOTS[i]; t1=SHOTS[i+1][0] if i+1<len(SHOTS) else TOTAL; u=min(1,max(0,(t-s[0])/(t1-s[0]))); u=.7*u+.3*u*u*(3-2*u); return s[1].lerp(s[2],u),s[3].lerp(s[4],u),s[5],s[6],s[7]
def shot(t):
    i=max(k for k in range(len(SHOTS)) if SHOTS[k][0]<=t); c,g,l,f,fo=pa(i,t); T=TR[i]
    if i and t<SHOTS[i][0]+T: w=E((t-SHOTS[i][0])/T); q=pa(i-1,SHOTS[i][0]-1e-3); c=q[0].lerp(c,w); g=q[1].lerp(g,w); l=q[2]+(l-q[2])*w; f=q[3]+(f-q[3])*w; fo=q[4].lerp(fo,w)
    return c,g,l,f,fo
def cam(t): c,g,l,f,fo=shot(t); camera(c,g,l,f,fo)
MOV=[SH,*UPR,*DNR]
def key(fr):
    for o in MOV+[sc.camera]: o.keyframe_insert("location",frame=fr); o.keyframe_insert("rotation_euler",frame=fr)
    sc.camera.data.dof.keyframe_insert("focus_distance",frame=fr)
r=sc.render; r.use_motion_blur=True; r.motion_blur_shutter=.45; bpy.context.preferences.edit.keyframe_new_interpolation_type="LINEAR"
KZ=np.array([-10.4,-9.3,-7.4,-5.5,-3.0,0.,1.0]); KT=np.log(np.array([.015,.015,.1,.8,4,50,293]))
def temp(t): return math.exp(float(np.interp(shot(t)[1].z,KZ,KT)))-273.15
def anchors(t):
    pose(t); cam(t); bpy.context.view_layer.update()
    def Q_(v): q=w2c(sc,sc.camera,V(v)); return [round(q.x*1080,1),round((1-q.y)*1920,1)]
    return {"plate":Q_((-1.5,-2.2,-3.0)),"up":Q_((CEN[1][0]+.02,-.15,shot(t)[1].z+.35)),"down":Q_((CEN[0][0],-.18,shot(t)[1].z+.2)),"chip":Q_((.20,-.36,-10.30)),"temp":[round(temp(t),2),0]}
def rend(t,p,n):
    for o in MOV+[sc.camera]: o.animation_data_clear()
    sc.camera.data.animation_data_clear(); h=.5/FPS
    for fr,x in((9,t-h),(11,t+h)): x=max(0,min(TOTAL,x)); pose(x); cam(x); key(fr)
    pose(t); sc.frame_set(10); sc.cycles.seed=n; sc.render.filepath=p; bpy.ops.render.render(write_still=True)
if MODE=="test":
    for a in A[1:]: t=float(a); t0=time.time(); f=int(t*FPS); rend(t,f"{D_}test/t_{t:05.2f}.png",f); json.dump({"v":(0,0),"p":anchors(t)},open(f"{D_}anch/a_{f:05d}.json","w")); print("T",t,round(time.time()-t0,1),flush=True)
else:
    for fi in range(int(A[1]),int(A[2])):
        p=f"{D_}frames/f_{fi:05d}.png"
        if os.path.exists(p): continue
        t=fi/FPS; rend(t,p,fi); json.dump({"v":(0,0),"p":anchors(t)},open(f"{D_}anch/a_{fi:05d}.json","w"))
