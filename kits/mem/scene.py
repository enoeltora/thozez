import sys; sys.path.insert(0,"/home/claude/mem")
from model import *
import json
from bpy_extras.object_utils import world_to_camera_view as w2c
A=sys.argv[sys.argv.index("--")+1:]; MODE=A[0]; D_="/home/claude/mem/"; FPS=24; TOTAL=28.25
WORDS=json.load(open(D_+"narration_words.json"))
def w_(k,i=0): return [w[1] for w in WORDS if w[0].lower().strip(".,?:'")==k][i]
WAIT=w_("it's")-.25; SO=w_("so")-.20; STK=w_("stack")-.15; THO=w_("thousands")-.20; NEX=w_("and",1)-.15; LAN=w_("a",3)-.25; BIG=w_("this")-.05; END=w_("so",2)-.15
TT=np.arange(0,TOTAL+.3,1/240)
busy=lambda t: E((t-END-.2)/1.3)+ (1-E((t-.1)/1.2))*0
RATE=np.cumsum([.7+1.5*E((t-BIG)/.8) for t in TT])/240; tl=lambda t: float(np.interp(max(0,t),TT,RATE))
def pose(t):
    b=busy(t); CPU.node_tree.nodes["T"].outputs[0].default_value=t*(2.2+0*b)+b*1.0; n=CPU.node_tree.nodes["B"].inputs; n[1].default_value=.64-.28*b; n[2].default_value=.76-.22*b; CPU.node_tree.nodes["S"].inputs[1].default_value=1.7+.5*b; CG.data.energy=22*b+2
    for k,(l,sd,tp,bp) in enumerate(HL):
        up=E((t-SO-.06*(NL-1-k))/1.15)*(1-E((t-STK-.10*k)/.62)); l.location.z=BH+GP+k*(TH+GP)+up*(.10+.235*k)
    g=.97*E((t-THO)/.7)*(1-E((t-END)/.9)); [gset(m,g) for m in(MEMT,MEMS,BASET)]; VI.hide_render=g<.03
    for o in [HE]+[c for c in HE.children if c.name.startswith("base")]+[x for L_ in HL for x in(L_[1],L_[2])]: o.visible_shadow=g<.5
    T=-tl(t); k1=E((t-.1)/.6); hi=E((t-LAN)/.5); al=E((t-BIG-.25)/.9)
    bset2(LANE,T*1.5,(1.6+1.2*hi)*k1); bset2(LANE2,T*1.5,3.0*al); bset2(TSV,T*1.3,3.0*E((t-w_("wires")+.2)/.7)*(1-.45*E((t-NEX)/1)))
W0=V((-.55,-.55,-.05))
SHOTS=[(0,V((-5.6,-9.6,7.0)),V((-4.9,-8.6,5.9)),V((-.50,-.35,.35)),V((-.7,-.55,.25)),50,5.,V((-1.1,-1.2,.2))),
 (WAIT,V((-4.7,-5.6,2.7)),V((-4.5,-5.3,2.3)),V((-1.75,-1.1,.20)),V((-1.8,-1.15,.24)),50,4.,V((-1.9,-1.5,.2))),
 (SO-.05,V((-5.3,-6.3,2.0)),V((-4.9,-6.0,1.6)),V((-2.25,-1.3,1.12)),V((-2.25,-1.3,.90)),50,4.5,V((-2.4,-1.6,1.0))),
 (THO-.25,V((-3.9,-3.9,1.15)),V((-3.5,-3.75,.85)),V((-2.28,-1.3,.33)),V((-2.25,-1.3,.33)),50,5.6,V((-2.3,-1.45,.35))),
 (NEX,V((-2.7,-4.6,1.25)),V((-2.3,-4.5,1.0)),V((-1.62,-1.3,.20)),V((-1.52,-1.3,.18)),50,5.,V((-1.55,-1.5,.1))),
 (LAN,V((-2.0,-3.0,1.95)),V((-1.8,-2.8,2.15)),V((-1.50,-1.28,.06)),V((-1.50,-1.28,.04)),50,4.,V((-1.5,-1.3,0))),
 (END,V((-4.3,-8.0,5.4)),V((-5.4,-9.4,6.8)),V((-.55,-.45,.25)),V((-.50,-.35,.35)),50,5.,V((-.9,-1.1,.2)))]
TR=[0,1.5,1.5,1.4,1.5,1.4,1.7]
def pa(i,t): s=SHOTS[i]; t1=SHOTS[i+1][0] if i+1<len(SHOTS) else TOTAL; u=min(1,max(0,(t-s[0])/(t1-s[0]))); u=.7*u+.3*u*u*(3-2*u); return s[1].lerp(s[2],u),s[3].lerp(s[4],u),s[5],s[6],s[7]
def shot(t):
    i=max(k for k in range(len(SHOTS)) if SHOTS[k][0]<=t); c,g,l,f,fo=pa(i,t); T=TR[i]
    if T and t<SHOTS[i][0]+T: w=E((t-SHOTS[i][0])/T); q=pa(i-1,SHOTS[i][0]-1e-3); c=q[0].lerp(c,w); g=q[1].lerp(g,w); l=q[2]+(l-q[2])*w; f=q[3]+(f-q[3])*w; fo=q[4].lerp(fo,w)
    return c,g,l,f,fo
def cam(t): c,g,l,f,fo=shot(t); camera(c,g,l,f,fo)
MOV=[h[0] for h in HL]
def key(fr):
    for o in MOV+[sc.camera]: o.keyframe_insert("location",frame=fr); o.keyframe_insert("rotation_euler",frame=fr)
    sc.camera.data.dof.keyframe_insert("focus_distance",frame=fr)
r=sc.render; r.use_motion_blur=True; r.motion_blur_shutter=.45; bpy.context.preferences.edit.keyframe_new_interpolation_type="LINEAR"
def anchors(t):
    pose(t); cam(t); bpy.context.view_layer.update()
    def Q_(v): q=w2c(sc,sc.camera,V(v)); return [round(q.x*1080,1),round((1-q.y)*1920,1)]
    return {"mem":Q_((-2.1,-1.66,.55)),"thin":Q_((-2.0,-1.66,HL[6][0].location.z+ZI+.05)),"via":Q_((-2.38,-1.35,.50)),"cpu":Q_((-1.10,-1.44,.14)),"lane":Q_((-1.42,-1.45,0))}
def rend(t,p,n):
    for o in MOV+[sc.camera]: o.animation_data_clear()
    sc.camera.data.animation_data_clear(); h=.5/FPS
    for fr,x in((9,max(0,t-h)),(11,min(TOTAL,t+h))): pose(x); cam(x); key(fr)
    pose(t); sc.frame_set(10); sc.cycles.seed=n; sc.render.filepath=p; bpy.ops.render.render(write_still=True)
if MODE=="test":
    for a in A[1:]: t=float(a); t0=time.time(); f=int(t*FPS); rend(t,f"{D_}test/t_{t:05.2f}.png",f); json.dump({"v":(0,0),"p":anchors(t)},open(f"{D_}anch/a_{f:05d}.json","w")); print("T",t,round(time.time()-t0,1),flush=True)
elif MODE=="mask":
    w=bpy.data.materials.new("w"); w.use_nodes=True; n=w.node_tree; n.nodes.clear(); e=n.nodes.new("ShaderNodeEmission"); o=n.nodes.new("ShaderNodeOutputMaterial"); n.links.new(e.outputs[0],o.inputs[0]); nm=lambda o: o.name.split(".")[0]
    bpy.data.objects.remove([o for o in sc.objects if nm(o)=="mb"][0]); BD=[o for o in sc.objects if nm(o)=="bdp"]; [bpy.data.objects.remove(o) for o in BD]
    SM=[o for o in sc.objects if o.type in("MESH","CURVE") and nm(o) not in("die","dtop","la","lb") and o not in kids(HE) and not any(o in kids(tw[0]) for tw in TW)]
    for l in [o for o in sc.objects if o.type=="LIGHT"]: l.data.energy=0
    bpy.context.view_layer.material_override=w; sc.render.film_transparent=True; sc.render.resolution_x,sc.render.resolution_y=270,480; sc.cycles.samples=4; sc.cycles.use_denoising=False; sc.cycles.max_bounces=0; sc.render.use_motion_blur=False; sc.render.image_settings.color_mode="RGBA"; os.makedirs(D_+"mask",exist_ok=True)
    for fi in range(int(A[1]),int(A[2]),int(A[3]) if len(A)>3 else 1):
        p=f"{D_}mask/m_{fi:05d}.png"
        if os.path.exists(p): continue
        t=fi/FPS
        pose(t); cam(t); sc.view_settings.exposure=0; [setattr(o,"hide_render",LAN+.15<t<END+.05) for o in SM]
        sc.render.filepath=p; bpy.ops.render.render(write_still=True)
else:
    for fi in range(int(A[1]),int(A[2])):
        p=f"{D_}frames/f_{fi:05d}.png"
        if os.path.exists(p): continue
        t=fi/FPS; rend(t,p,fi); json.dump({"v":(0,0),"p":anchors(t)},open(f"{D_}anch/a_{fi:05d}.json","w"))
