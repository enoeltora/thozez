# ---------- world: screen-space glow for the camera, studio softboxes for reflections ----------
wd=bpy.data.worlds.new("w"); sc.world=wd; wd.use_nodes=True; w=NT(wd.node_tree); wd.node_tree.nodes.clear(); wo=w.n("ShaderNodeOutputWorld"); b1=w.n("ShaderNodeBackground"); b2=w.n("ShaderNodeBackground"); lp=w.n("ShaderNodeLightPath"); mx=w.n("ShaderNodeMixShader")
wc=w.n("ShaderNodeTexCoord"); sp=w.n("ShaderNodeSeparateXYZ"); w.l.new(wc.outputs["Window"],sp.inputs[0]); CA=w.n("ShaderNodeRGB",name="A"); CB=w.n("ShaderNodeRGB",name="B")
dx=w.math("MULTIPLY",w.math("SUBTRACT",sp.outputs[0],.5),.85); dy=w.math("SUBTRACT",sp.outputs[1],.47); dd=w.math("SQRT",w.math("ADD",w.math("MULTIPLY",dx,dx),w.math("MULTIPLY",dy,dy)))
w.l.new(w.mix(w.srange(dd,.0,.52),CA.outputs[0],CB.outputs[0]),b1.inputs[0])
g=w.n("ShaderNodeSeparateXYZ"); w.l.new(wc.outputs["Generated"],g.inputs[0]); X,Y,Zz=g.outputs
def box(u,cu,wu,v,cv,wv):
    a=w.math("SUBTRACT",1.,w.srange(w.math("ABSOLUTE",w.math("SUBTRACT",u,cu)),wu*.8,wu)); b=w.math("SUBTRACT",1.,w.srange(w.math("ABSOLUTE",w.math("SUBTRACT",v,cv)),wv*.8,wv)); return w.math("MULTIPLY",a,b)
en=w.mix(w.srange(Zz,-.5,.7),(.10,.09,.10),(.42,.43,.47)); en=w.mix(box(X,-.62,.24,Zz,.25,.6),en,(2.6,2.6,2.7)); en=w.mix(box(X,.75,.12,Zz,.1,.7),en,(2.0,1.9,1.9)); en=w.mix(w.srange(Zz,.82,.95),en,(2.2,2.2,2.3)); en=w.mix(box(X,.2,.12,Zz,-.55,.2),en,(1.2,.05,.08))
w.l.new(en,b2.inputs[0]); w.l.new(lp.outputs["Is Camera Ray"],mx.inputs[0]); w.l.new(b2.outputs[0],mx.inputs[1]); w.l.new(b1.outputs[0],mx.inputs[2]); w.l.new(mx.outputs[0],wo.inputs[0])
