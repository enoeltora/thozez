# giant fingertip: tip at z=0, axis +z, pulp towards -y. shape keys: "wr" = water wrinkles. material value "W" darkens the folds
def gaussian_filter(a,s,mode="wrap"):
    a=np.asarray(a,float); s=(s,)*a.ndim if not hasattr(s,"__len__") else s
    for ax,q in enumerate(s):
        if q<=0: continue
        r=int(q*4+1); k=np.exp(-.5*(np.arange(-r,r+1)/q)**2); k/=k.sum(); p=[(0,0)]*a.ndim; p[ax]=(r,r); b=np.pad(a,p,mode="wrap" if mode=="wrap" else "edge"); a=np.apply_along_axis(lambda x:np.convolve(x,k,"valid"),ax,b)
    return a
def map_coordinates(a,c,order=1,mode="wrap"):
    i=[np.floor(x).astype(int) for x in c]; f=[x-j for x,j in zip(c,i)]; o=0
    for d in range(8):
        w=1; ix=[]
        for k in range(3): b=d>>k&1; w=w*(f[k] if b else 1-f[k]); ix.append((i[k]+b)%a.shape[k])
        o=o+w*a[tuple(ix)]
    return o
def fprof(z): # half width, pulp depth, back depth
    g=lambda c,w:np.exp(-((z-c)/w)**2)
    return 1.50+.06*g(2.0,1.2)-.10*g(4.4,.8)+.10*g(8.6,1.6),1.32+.24*g(1.9,1.35)-.10*g(4.4,.6)+.10*g(6.6,1.3),1.15-.05*g(1.5,1.2)+.12*g(4.4,.9)
def noise3(seed):
    r=np.random.default_rng(seed); n=gaussian_filter(r.normal(size=(72,72,180)),(1.95,1.95,9),mode="wrap"); return n/n.std()
def fgrid(seed=1,L=10.,nt=256):
    hc=1.55; z=np.concatenate([hc*(1-np.cos(np.linspace(0.02,np.pi/2,64))),np.linspace(hc,L,230)[1:]]); r=np.concatenate([np.sin(np.linspace(.02,np.pi/2,64)),np.ones(229)])
    th=2*np.pi*np.arange(nt)/nt; a,bf,bb=fprof(z); c,s=np.cos(th),np.sin(th)      # th=0: pulp
    dep=np.where(c[None]>0,bf[:,None],bb[:,None]); X=r[:,None]*a[:,None]*s[None]; Y=-r[:,None]*dep*c[None]; Zz=np.repeat(z[:,None],nt,1); p=np.stack([X,Y,Zz],-1)
    du=np.roll(p,-1,1)-np.roll(p,1,1); dv=np.gradient(p,axis=0); n=np.cross(du,dv); n/=np.linalg.norm(n,axis=-1,keepdims=True)+1e-9
    if (n[100,:,1]*c).mean()>0: n=-n
    q=(p+np.array([2.2,2.2,.3]))/.0625; nn=map_coordinates(noise3(seed),[q[...,0]%71,q[...,1]%71,q[...,2]%179],order=1,mode="wrap")
    g=np.exp(-(nn/.30)**2); sm=lambda x,a_,b_:(lambda u:u*u*(3-2*u))(np.clip((x-a_)/(b_-a_),0,1))
    m=sm(c[None]+.35*(1-r[:,None]),-.35,.25)*(1-.93*sm(z,3.1,4.7))[:,None]
    cr=sum(k*np.exp(-((z[:,None]-zz-.12*s[None]**2)/.05)**2) for zz,k in ((4.32,1),(4.62,.6),(8.5,1),(8.9,.7),(8.2,.5)))*sm(c,.05,.5)[None]
    p0=p-n*(.075*cr)[...,None]; p1=p0-n*(((.165*g+.05))*m)[...,None]; return p0,p1,np.clip(g*m,0,1),np.clip(cr,0,1),z,th,n
def gfaces(N,nt,cap=True):
    i=np.arange(N-1)[:,None]*nt; j=np.arange(nt)[None]; k=(j+1)%nt; f=np.stack([i+j,i+k,i+nt+k,i+nt+j],-1).reshape(-1,4).tolist()
    return f+([tuple(range(nt))[::-1]] if cap else [])
def fmat(name,c="#C98A66",dk="#5C2A1E"):
    M=mat(name,c,.36,0,.55); t=NT(M.node_tree); b=M.node_tree.nodes["Principled BSDF"]; W=t.n("ShaderNodeValue",name="W"); W.outputs[0].default_value=0.
    A=t.n("ShaderNodeAttribute",attribute_name="cav"); C=t.n("ShaderNodeAttribute",attribute_name="crs"); tc=t.n("ShaderNodeTexCoord"); sp=t.n("ShaderNodeSeparateXYZ"); t.l.new(tc.outputs["Object"],sp.inputs[0])
    pulp=t.math("MULTIPLY",t.srange(sp.outputs[1],.3,-1.2),t.srange(sp.outputs[2],4.6,2.6)); base=t.mix(t.math("MULTIPLY",pulp,.6),lin(c),lin("#E3A184")); f=t.math("ADD",t.math("MULTIPLY",t.math("MULTIPLY",A.outputs["Fac"],W.outputs[0]),.55),t.math("MULTIPLY",C.outputs["Fac"],.45)); t.l.new(t.mix(f,base,lin(dk)),b.inputs["Base Color"])
    nz=t.n("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=.9; t.l.new(tc.outputs["Object"],nz.inputs["Vector"])
    dx=t.math("MULTIPLY",sp.outputs[0],1.15); dz=t.math("MULTIPLY",t.math("SUBTRACT",sp.outputs[2],1.9),.8); d=t.math("ADD",t.math("SQRT",t.math("ADD",t.math("MULTIPLY",dx,dx),t.math("MULTIPLY",dz,dz))),t.math("MULTIPLY",nz.outputs["Fac"],1.1))
    bp=t.n("ShaderNodeBump"); bp.inputs["Distance"].default_value=.03; t.l.new(t.math("MULTIPLY",pulp,.12),bp.inputs["Strength"]); t.l.new(t.math("SINE",t.math("MULTIPLY",d,30.)),bp.inputs["Height"]); t.l.new(bp.outputs[0],b.inputs["Normal"]); return M,W
mNAIL=mat("nail","#F3C9BC",.12,0,1,.05)
def finger(name,seed=1,parent=None,loc=(0,0,0),nt=256,L=10.,cz=0.):
    p0,p1,g,cr,z,th,n=fgrid(seed,L,nt=nt); N=len(z); M,W=fmat("mf"+name); o=pyd("fg"+name,p0.reshape(-1,3).tolist(),gfaces(N,nt),M,parent,loc)
    for k,v in (("cav",g),("crs",cr)): o.data.attributes.new(k,"FLOAT","POINT").data.foreach_set("value",v.astype(np.float32).ravel())
    o.shape_key_add(name="Basis"); K=o.shape_key_add(name="wr"); K.data.foreach_set("co",p1.astype(np.float32).ravel())
    # nail on the back
    zi=[i for i in range(N) if .22<z[i]<2.75]; tj=[j for j in range(nt) if abs(th[j]-math.pi)<.82]; vs=[]
    for i in zi:
        for j in tj:
            u=(z[i]-.22)/2.53; v=(th[j]-math.pi)/.82; e_=min(1,(1-abs(v)**6)*(1-abs(2*u-1)**10)*3); vs.append(p0[i,j]+n[i,j]*(-.04+.12*max(0,e_)))
    w=len(tj); pyd("nl"+name,vs,[(a*w+b,a*w+b+1,(a+1)*w+b+1,(a+1)*w+b) for a in range(len(zi)-1) for b in range(w-1) if abs((b+.5)/(w-1)*2-1)**5+abs(((a+.5)/(len(zi)-1)*2-1))**3.2<1.02],mNAIL,o)
    lathe("cf"+name,[(1.4,6.9),(1.86,6.85),(1.92,6.95),(1.92,7.5),(1.86,7.6),(1.4,7.6)],mSIL,o,(0,0,cz),n=96); lathe("cr"+name,[(1.93,7.1),(1.97,7.12),(1.97,7.32),(1.93,7.34)],mRED,o,(0,0,cz),n=96)
    return o,K,W
def setw(F,w,f): o,K,W=F; K.value=w; K.keyframe_insert("value",frame=f); W.outputs[0].default_value=w; W.outputs[0].keyframe_insert("default_value",frame=f)
