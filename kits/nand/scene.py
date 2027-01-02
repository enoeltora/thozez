import sys; sys.path.insert(0,"/home/claude/nand")
from model import *
import json
from bpy_extras.object_utils import world_to_camera_view as w2c
A=sys.argv[sys.argv.index("--")+1:]; MODE=A[0]; D_="/home/claude/nand/"; FPS=24; TOTAL=28.5
WORDS=json.load(open(D_+"narration_words.json"))
def w_(k,i=0): return [w[1] for w in WORDS if w[0].lower().strip(".,?:'")==k][i]
BEC=w_("because")-.25; IN=w_("tiny")-.20; SAV=w_("to")-.30; PUL=w_("pulls")-.15; SLP=w_("slip")-.20; OFF=w_("off")-.10; BUT=w_("but")-.15; AGN=w_("save",1)-.10; SO=w_("so")-.15
DK=.42
def tower(t): return IN<=t<SO
def expo(t): return -.30-11*max(0,1-min(abs(t-IN),abs(t-SO))/DK)**1.6
CK=kids(CARD)+kids(HST); TK=kids(TWR); WSS={o.name for o,_ in WS}
def cross(i,r,t): return E((t-SLP-.10-.95*r)/.75)-E((t-BUT-.15-.3*r)/.5)+E((t-AGN-.5*r)/.6)
def pose(t):
    tw=tower(t); [setattr(o,"hide_render",tw) for o in CK]; [setattr(o,"hide_render",not tw) for o in TK]
    for L,on in((LG,not tw),(LG2,tw)): [setattr(l,"hide_render",not on) for l in L]
    CELL.hide_render=ELO.hide_render=not tw; sc.view_settings.exposure=expo(t)
    # card
    o=E((t-.10)/1.5) if t<IN else 1; CARD.location=(0,0,-.56+1.0*o+.03*math.sin(t*1.7)*o); CARD.rotation_euler=(0,0,(.30*math.sin((t-.4)*.5) if t<IN else .16*math.sin((t-SO)*.7))*E((t-.9)/1.2))
    lit=1-E((t-.55)/.25) if t<IN else 0; estr(LED,.15+6*lit); g=.97*E((t-BEC-.1)/.8) if t<IN else .97*(1-E((t-SO-.5)/1.0)); gset(SHL,g); [setattr(d,"hide_render",tw or g>.35) for d in DEC]; estr(DOT,4.2*g); DT.hide_render=tw or g<.05
    # cell
    pw=E((t-PUL)/.5)*(1-E((t-OFF)/.35))+E((t-AGN+.1)/.35)*(1-E((t-AGN-1.1)/.5)); estr(GSEL,2.0*pw*(.9+.1*math.sin(t*16))); P(WAL_).inputs["Emission Strength"].default_value=.10*pw
    near=E((t-SAV-.3)/1.2); dim=1-.72*E((t-OFF)/.5)*(1-E((t-BUT)/.6)); CELL.data.energy=7.5*near*dim
    for l,e in zip(LG2,(1250,900,500,330)): l.data.energy=e*(1-.45*near)*dim
    ga=E((t-PUL+.1)/1.0)*(1-E((t-BUT-.1)/.4))+E((t-AGN+.25)/.4)*(t>AGN-.25); n=0
    for i,(o,s,xc,zf,xt,zt,r,p) in enumerate(EL):
        c=cross(i,r,t); j=.0035*(1-c)+.0012; x=s*(xc+(xt-xc)*c)+j*math.sin(t*9+p); z=zf*(1-ga)+(zt*1.5)*ga*(1-c)+zt*c if ga<1 or c<1 else zt; o.location=(x,-.008*c+(.020+.016*math.sin(p))*(1-c)-.008*math.sin(math.pi*c),SZ+z+j*math.cos(t*11+p*2)); o.hide_render=not tw or near<.05
    estr(ELM,2.2+4.5*near); ELL.energy=(.5+.8*E((t-SLP)/1))*near*(1 if t<OFF else 1.25)
    w=.12*E((t-SLP-.6)/1)+.88*E((t-AGN-.1)/1.3)
    for o,f in WS: o.hide_render=not tw or t<BUT or f>w
V2=lambda x,y,z: V((OX+x,y,z))
SHOTS=[(0,V((-3.7,-8.6,2.5)),V((-3.2,-8.2,2.2)),V((0,0,1.25)),V((0,0,1.55)),50,5.,V((-.2,-.15,1.3))),
 (BEC,V((-2.6,-7.2,2.3)),V((-1.3,-5.6,2.1)),V((0,0,1.85)),V((0,0,1.95)),50,5.,V((0,-.1,1.8))),
 (IN-.02,V2(11.2,-16.6,11.0),V2(8.8,-16.2,9.0),V2(1.75,.4,4.7),V2(1.55,.4,4.8),50,7.,V2(1.,0,4.2)),
 (SAV,V2(.55,-1.75,SZ+.42),V2(.30,-1.45,SZ+.26),V2(.02,0,SZ+.01),V2(0,0,SZ+.01),50,9.,V2(0,-.01,SZ)),
 (SLP-.5,V2(.24,-1.12,SZ+.18),V2(.16,-1.0,SZ+.12),V2(0,0,SZ+.005),V2(0,0,SZ),50,11.,V2(0,-.01,SZ)),
 (OFF-.1,V2(-.10,-1.15,SZ+.15),V2(-.22,-1.25,SZ+.18),V2(0,0,SZ),V2(0,0,SZ),50,11.,V2(0,-.01,SZ)),
 (BUT,V2(-.06,-.90,SZ+.10),V2(.0,-.78,SZ+.07),V2(.03,0,SZ),V2(.05,0,SZ),50,13.,V2(0.03,-.01,SZ)),
 (SO-.02,V((-2.4,-6.4,2.2)),V((-3.4,-8.5,2.4)),V((0,0,1.85)),V((0,0,1.5)),50,5.,V((-.1,-.12,1.6)))]
TR=[0,1.4,0,1.9,1.5,1.5,1.3,0]
def pa(i,t): s=SHOTS[i]; t1=SHOTS[i+1][0] if i+1<len(SHOTS) else TOTAL; u=min(1,max(0,(t-s[0])/(t1-s[0]))); u=.7*u+.3*u*u*(3-2*u); return s[1].lerp(s[2],u),s[3].lerp(s[4],u),s[5],s[6],s[7]
def shot(t):
    i=max(k for k in range(len(SHOTS)) if SHOTS[k][0]<=t); c,g,l,f,fo=pa(i,t); T=TR[i]
    if T and t<SHOTS[i][0]+T: w=E((t-SHOTS[i][0])/T); q=pa(i-1,SHOTS[i][0]-1e-3); c=q[0].lerp(c,w); g=q[1].lerp(g,w); l=q[2]+(l-q[2])*w; f=q[3]+(f-q[3])*w; fo=q[4].lerp(fo,w)
    # push in before the dark moment, arrive with a push after it
    a=E((t-IN+.9)/.9) if t<IN-.02 else 0; c=c.lerp(V((0,-.3,1.5+.2)),.55*a) if a>0 else c; g=g.lerp(V((0,0,1.9)),a) if a>0 else g
    if IN-.02<=t<IN+1.0: b=1-E((t-IN+.3)/1.3); c=c.lerp(g,-.35*b)
    b=E((t-SO+.7)/.7) if SO-.7<t<SO-.02 else 0; c=c.lerp(g,-.9*b)
    return c,g,l,f,fo
def cam(t): c,g,l,f,fo=shot(t); camera(c,g,l,f,fo); sc.camera.data.clip_start=.01; sc.camera.data.clip_end=400
MOV=[CARD]+[e[0] for e in EL]
def key(fr):
    for o in MOV+[sc.camera]: o.keyframe_insert("location",frame=fr); o.keyframe_insert("rotation_euler",frame=fr)
    sc.camera.data.dof.keyframe_insert("focus_distance",frame=fr)
r=sc.render; r.use_motion_blur=True; r.motion_blur_shutter=.45; bpy.context.preferences.edit.keyframe_new_interpolation_type="LINEAR"
def anchors(t):
    pose(t); cam(t); bpy.context.view_layer.update()
    def Q_(v): q=w2c(sc,sc.camera,V(v)); return [round(q.x*1080,1),round((1-q.y)*1920,1)]
    return {"chip":Q_(CARD.matrix_world@V((.45,-.06,1.9))),"cell":Q_(V2(1.2,0,6.1)),"gate":Q_(V2(.185,0,SZ)),"wall":Q_(V2(-.093,0,SZ+.10)),"trap":Q_(V2(.1225,0,SZ+.02)),"worn":Q_(V2(.098,0,SZ+.03))}
def rend(t,p,n):
    for o in MOV+[sc.camera]: o.animation_data_clear()
    sc.camera.data.animation_data_clear(); h=.5/FPS; a,b=max(0,t-h),min(TOTAL,t+h)
    if tower(a)!=tower(t): a=t
    if tower(b)!=tower(t) or abs(b-(IN-.02))<2*h or abs(b-(SO-.02))<2*h: a=b=t
    for fr,x in((9,a),(11,b)): pose(x); cam(x); key(fr)
    pose(t); sc.frame_set(10); sc.cycles.seed=n; sc.render.filepath=p; bpy.ops.render.render(write_still=True)
if MODE=="test":
    for a in A[1:]: t=float(a); t0=time.time(); f=int(t*FPS); rend(t,f"{D_}test/t_{t:05.2f}.png",f); json.dump({"v":(0,0),"p":anchors(t)},open(f"{D_}anch/a_{f:05d}.json","w")); print("T",t,round(time.time()-t0,1),flush=True)
elif MODE=="mask":
    w=bpy.data.materials.new("w"); w.use_nodes=True; n=w.node_tree; n.nodes.clear(); e=n.nodes.new("ShaderNodeEmission"); o=n.nodes.new("ShaderNodeOutputMaterial"); n.links.new(e.outputs[0],o.inputs[0]); nm=lambda o: o.name.split(".")[0]
    HID=[o for o in sc.objects if nm(o) in("bdp","flr","fl2")]
    for l in [o for o in sc.objects if o.type=="LIGHT"]: l.data.energy=0
    bpy.context.view_layer.material_override=w; sc.render.film_transparent=True; sc.render.resolution_x,sc.render.resolution_y=270,480; sc.cycles.samples=4; sc.cycles.use_denoising=False; sc.cycles.max_bounces=0; sc.render.use_motion_blur=False; sc.render.image_settings.color_mode="RGBA"; os.makedirs(D_+"mask",exist_ok=True)
    for fi in range(int(A[1]),int(A[2]),int(A[3]) if len(A)>3 else 1):
        p=f"{D_}mask/m_{fi:05d}.png"
        if os.path.exists(p): continue
        t=fi/FPS
        pose(t); cam(t); sc.view_settings.exposure=0; [setattr(o,'hide_render',True) for o in HID]; cell=SAV+.2<t<SO+.0
        if cell:
            im=bpy.data.images.new("bm",270,480,alpha=True); q=np.zeros((480,270,4),np.float32); q[480-325:480-160]=1; im.pixels.foreach_set(q.ravel()); im.filepath_raw=p; im.file_format="PNG"; im.save(); bpy.data.images.remove(im); continue
        sc.render.filepath=p; bpy.ops.render.render(write_still=True)
else:
    for fi in range(int(A[1]),int(A[2])):
        p=f"{D_}frames/f_{fi:05d}.png"
        if os.path.exists(p): continue
        t=fi/FPS; rend(t,p,fi); json.dump({"v":(0,0),"p":anchors(t)},open(f"{D_}anch/a_{fi:05d}.json","w"))
