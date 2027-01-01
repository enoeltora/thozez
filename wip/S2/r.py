import bpy,sys,os,time,numpy as np
sys.path.insert(0,"/home/claude/gunung"); import dyn
a=sys.argv[sys.argv.index("--")+1:]; sc=bpy.context.scene; sc.render.resolution_percentage=int(a[1]); t=a[0]=="t"; os.makedirs("test",exist_ok=True); os.makedirs("frames",exist_ok=True); sc.eevee.taa_render_samples=8; sc.camera.data.dof.use_dof=False
D=lambda n:bpy.data.objects[n].data; M=np.load("mag.npz"); SZ=np.load("soda.npz")["Z"]; FAR=np.array([[-60,-60,-60],[60,60,60.]])
def put(n,v,e=None):
    m=D(n)
    if e is not None: v=np.concatenate([v,FAR]); m.attributes["e"].data.foreach_set("value",np.concatenate([e,[0,0]]).astype(np.float32))
    m.vertices.foreach_set("co",v.astype(np.float32).ravel()); m.update()
# condensation looks like bubbles, so it stays invisible until the cap is off
_m=bpy.data.materials["dewm"].node_tree; _o=next(n for n in _m.nodes if n.type=="OUTPUT_MATERIAL"); _s=_o.inputs[0].links[0].from_socket; _x=_m.nodes.new("ShaderNodeMixShader"); _t=_m.nodes.new("ShaderNodeBsdfTransparent"); _m.links.new(_t.outputs[0],_x.inputs[1]); _m.links.new(_s,_x.inputs[2]); _m.links.new(_x.outputs[0],_o.inputs[0]); DEW=_x.inputs[0]
A=np.linspace(0,2*np.pi,97)[:-1]
def tube(x,lv,dm):
    z=np.linspace(.12,1,90)*lv; r=np.full(90,dyn.RT); q=np.linspace(1,0,16)[1:]; z=np.concatenate([z,lv+dm*(1-q*q)]); r=np.concatenate([r,q*dyn.RT]); return np.stack([(r[None]*np.cos(A)[:,None]).ravel(),(r[None]*np.sin(A)[:,None]).ravel(),np.tile(z,96)],1)
def upd(x):
    DEW.default_value=dyn.mj((x-6.6)/.55)
    if 2.1<=x<26.3: v,e=dyn.bub(x); put("bub",v-[[0,30,0]],e)
    if x<3.5 or x>=dyn.TB-.05: put("ash",*dyn.ash(x)); put("emb",*dyn.emb(x))
    if dyn.TJ-.05<x<12.7: put("foam",*dyn.foam(x)); put("drops",*dyn.drops(x))
    if x<13.1:
        z=np.minimum(SZ,dyn.sodalev(x)); r=np.where(SZ>dyn.sodalev(x)+.08,0,dyn.rin(z)); aa=np.repeat(A,110); put("sodao",np.stack([r*np.cos(aa),r*np.sin(aa),z],1))
    if 10<x<26.5:
        z=np.minimum(M["MZ"],dyn.level(x)); w=dyn.W(z); put("magv",np.stack([(w[:,None]*M["MU"]).ravel(),np.full(len(z)*21,.03),np.repeat(z,21)],1))
    if 12.9<x<23.1: put("magL",tube(0,dyn.levL(x),.02)); put("magR",tube(0,dyn.levR(x),dyn.dome(x)))
for f in ([int(round(float(x)*30)) for x in a[2:]] if t else range(int(a[2]),sc.frame_end+1,int(a[3]))):
    p=os.path.abspath(f"test/t_{f:04d}.jpg" if t else f"frames/f_{f:04d}.jpg")
    if not t and os.path.exists(p): continue
    t0=time.time(); upd(f/30); sc.frame_set(f); sc.render.filepath=p; bpy.ops.render.render(write_still=True); print("FR",f,round(time.time()-t0,1),flush=True)
