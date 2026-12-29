# kit3: product-render helpers (studio reflections, layered paint, brushed metal, detailed part shapes)
import bpy, math, sys, random, os
import numpy as np
from mathutils import Vector, Matrix
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def studio_env(boxes, base=(0.02,0.018,0.018), W=1024):
    """equirect softbox map: glossy parts reflect real-looking light panels. box=(azimuth, elevation, half w, half h, strength, colour, soft) degrees; azimuth 0 = +y"""
    H=W//2; az=(np.arange(W)+.5)/W*360-180; el=(np.arange(H)+.5)/H*180-90; AZ,EL=np.meshgrid(az,el); im=np.ones((H,W,4),np.float32); up=np.clip(EL/90,-1,1)[...,None]
    im[...,:3]=np.array(base)*(1+0.8*up)
    for a,e,hw,hh,s,c,so in boxes:
        d=(AZ-a+180)%360-180; f=np.clip((hw-abs(d))/so+.5,0,1)*np.clip((hh-abs(EL-e))/so+.5,0,1); f=f*f*(3-2*f)*(0.75+0.25*np.clip((EL-e)/hh,-1,1)); im[...,:3]+=(f*s)[...,None]*np.array(c)
    I=bpy.data.images.new("env",W,H,float_buffer=True); I.colorspace_settings.name="Linear Rec.709"; I.pixels.foreach_set(im.ravel()); I.pack()
    w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; n=w.node_tree; n.nodes.clear(); tx=n.nodes.new("ShaderNodeTexEnvironment"); tx.image=I; b=n.nodes.new("ShaderNodeBackground"); o=n.nodes.new("ShaderNodeOutputWorld"); n.links.new(tx.outputs[0],b.inputs[0]); n.links.new(b.outputs[0],o.inputs[0]); return b
def M(n,col,rough=.5,metal=0.,coat=0.,trans=0.,sss=0.,emit=0.,bump=None,smudge=0.,flake=0.,brushed=0.,edge=0.,alpha=None):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; N=t.nodes.new; L=t.links.new; b=t.nodes["Principled BSDF"]; I=b.inputs
    I["Base Color"].default_value=(*col,1); I["Roughness"].default_value=rough; I["Metallic"].default_value=metal; I["Coat Weight"].default_value=coat; I["Coat Roughness"].default_value=.03
    tc=N("ShaderNodeTexCoord")
    if emit: I["Emission Color"].default_value=(*col,1); I["Emission Strength"].default_value=emit
    if sss: I["Subsurface Weight"].default_value=sss; I["Subsurface Radius"].default_value=(.2,.08,.05); I["Subsurface Scale"].default_value=.2
    if trans: I["Transmission Weight"].default_value=trans; I["IOR"].default_value=1.3
    if alpha is not None: # thin clear shell: strong at the rim, clear in the middle
        lw=N("ShaderNodeLayerWeight"); lw.inputs[0].default_value=.35; mr=N("ShaderNodeMapRange"); mr.inputs[3].default_value=alpha; mr.inputs[4].default_value=.55; L(lw.outputs["Facing"],mr.inputs[0]); L(mr.outputs[0],I["Alpha"]); pass
    if smudge: # uneven polish, breaks the perfect CG look
        no=N("ShaderNodeTexNoise"); no.inputs["Scale"].default_value=6; no.inputs["Detail"].default_value=6; mr=N("ShaderNodeMapRange"); mr.inputs[1].default_value=.35; mr.inputs[2].default_value=.7; mr.inputs[3].default_value=max(.02,rough-smudge); mr.inputs[4].default_value=rough+smudge; L(tc.outputs["Object"],no.inputs[0]); L(no.outputs[0],mr.inputs[0]); L(mr.outputs[0],I["Roughness"])
    if edge: # rim darkening: deep colour at the sides like real lacquer
        lw=N("ShaderNodeLayerWeight"); lw.inputs[0].default_value=.4; mx=N("ShaderNodeMix"); mx.data_type="RGBA"; mx.inputs[6].default_value=(*col,1); mx.inputs[7].default_value=(*[c*edge for c in col],1); L(lw.outputs["Facing"],mx.inputs[0]); L(mx.outputs[2],I["Base Color"])
    h=None
    if flake: vo=N("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value=420; h=(vo.outputs["Color"],flake,tc.outputs["Object"],vo)
    if bump: no=N("ShaderNodeTexNoise"); no.inputs["Scale"].default_value=bump[0]; no.inputs["Detail"].default_value=8; h=(no.outputs[0],bump[1],tc.outputs["Object"],no)
    if brushed: # rings from the lathe
        mp=N("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(1,1,160); L(tc.outputs["Object"],mp.inputs[0]); no=N("ShaderNodeTexNoise"); no.inputs["Scale"].default_value=2; h=(no.outputs[0],brushed,mp.outputs[0],no)
    if h: bp=N("ShaderNodeBump"); bp.inputs["Strength"].default_value=h[1]; bp.inputs["Distance"].default_value=.01; L(h[2],h[3].inputs[0]); L(h[0],bp.inputs["Height"]); L(bp.outputs[0],I["Normal"])
    return m
def obj(n,vs,fs,mat,ang=35,par=None):
    me=bpy.data.meshes.new(n); me.from_pydata([tuple(v) for v in vs],[],fs); me.validate(); me.update(); o=bpy.data.objects.new(n,me); sc.collection.objects.link(o); me.materials.append(mat); me.polygons.foreach_set("use_smooth",[True]*len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(ang)); o.parent=par; return o
def bev(o,w,s=3): m=o.modifiers.new("b","BEVEL"); m.width=w; m.segments=s; m.limit_method="ANGLE"; m.angle_limit=math.radians(35); m.harden_normals=True; return o
def fillet(pr,e=.006,k=4):
    """round every corner of a lathe profile: real parts never have razor edges"""
    out=[pr[0]]
    for a,b,c in zip(pr,pr[1:],pr[2:]):
        A,B,C=map(lambda q:np.array(q,float),(a,b,c)); u,v=A-B,C-B; lu,lv=np.linalg.norm(u),np.linalg.norm(v)
        if lu<1e-6 or lv<1e-6 or abs(u@v/(lu*lv))>.985: out.append(b); continue
        r=min(e,lu*.45,lv*.45); p,q=B+u/lu*r,B+v/lv*r
        for i in range(k+1): s=i/k; out.append(tuple((1-s)**2*p+2*s*(1-s)*B+s*s*q))
    return out+[pr[-1]]
def lathe(n,pr,mat,par=None,N=96,e=.006,ang=50):
    pr=fillet(pr,e); vs=[(r*math.cos(2*math.pi*j/N),r*math.sin(2*math.pi*j/N),z) for r,z in pr for j in range(N)]
    return obj(n,vs,[(i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j) for i in range(len(pr)-1) for j in range(N)],mat,ang,par)
def ring(n,r0,r1,zb,zt,mat,par=None,a0=0.,a1=360.,N=180,b=.005):
    """tube wall from a0 to a1 with free lower/upper edge zb(a), zt(a): teeth, cams, fins, cutaways"""
    full=abs(a1-a0)>=359.9; K=N if full else N+1; zb=zb if callable(zb) else (lambda a,z=zb:z); zt=zt if callable(zt) else (lambda a,z=zt:z); vs=[]
    for j in range(K):
        d=a0+(a1-a0)*j/N; a=math.radians(d); c,s=math.cos(a),math.sin(a); vs+=[(r0*c,r0*s,zb(d)),(r1*c,r1*s,zb(d)),(r1*c,r1*s,zt(d)),(r0*c,r0*s,zt(d))]
    fs=[(j*4+k,((j+1)%K)*4+k,((j+1)%K)*4+(k+1)%4,j*4+(k+1)%4) for j in range(N) for k in range(4)]
    if not full: fs+=[(0,1,2,3),(N*4+3,N*4+2,N*4+1,N*4)]
    o=obj(n,vs,fs,mat,35,par); return bev(o,b) if b else o
def curve(n,pts,r,mat,par=None,res=6): cu=bpy.data.curves.new(n,"CURVE"); cu.dimensions="3D"; cu.bevel_depth=r; cu.bevel_resolution=res; cu.use_fill_caps=True; s=cu.splines.new("POLY"); s.points.add(len(pts)-1); [setattr(s.points[i],"co",(*p,1)) for i,p in enumerate(pts)]; s.use_smooth=True; o=bpy.data.objects.new(n,cu); sc.collection.objects.link(o); cu.materials.append(mat); o.parent=par; return o
def box(n,s,loc,mat,rot=(0,0,0),b=.01,par=None):
    x,y,z=(q/2 for q in s); o=obj(n,[(a*x,c*y,d*z) for a in(-1,1) for c in(-1,1) for d in(-1,1)],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],mat,35,par); o.location=loc; o.rotation_euler=rot; return bev(o,b,4)
def area(loc,tgt,size,en,col,sy=None):
    d=bpy.data.lights.new("a","AREA"); d.size=size; d.energy=en; d.color=col; pass
    if sy: d.shape="RECTANGLE"; d.size_y=sy
    o=bpy.data.objects.new("a",d); sc.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat("-Z","Y").to_euler(); return o
def empty(n,par=None): o=bpy.data.objects.new(n,None); sc.collection.objects.link(o); o.parent=par; return o
def E(x): x=min(1.,max(0.,x)); return x**3*(x*(6*x-15)+10)
def camera(loc,tgt,lens,f,foc=None):
    c=sc.camera
    if not c: d=bpy.data.cameras.new("c"); c=bpy.data.objects.new("c",d); sc.collection.objects.link(c); sc.camera=c; d.dof.use_dof=True
    c.location=loc; c.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat("-Z","Y").to_euler(); c.data.lens=lens; c.data.dof.aperture_fstop=f; c.data.dof.focus_distance=(Vector(foc or tgt)-Vector(loc)).length
def setup(w=720,h=1280,smp=24):
    r=sc.render; r.resolution_x,r.resolution_y=w,h; r.fps=30; r.use_persistent_data=True; r.engine="CYCLES"; v=sc.view_settings; v.view_transform="Filmic"
    try: v.look="High Contrast"
    except Exception: v.look="Filmic - High Contrast"
    c=sc.cycles; c.device="CPU"; c.samples=smp; c.use_adaptive_sampling=True; c.adaptive_threshold=.06; c.adaptive_min_samples=8; c.use_denoising=True; c.denoiser="OPENIMAGEDENOISE"; c.denoising_input_passes="RGB_ALBEDO_NORMAL"; c.denoising_prefilter="FAST"
    try: c.denoising_quality=os.environ.get("DQ","BALANCED")
    except Exception as e: print(e)
    c.max_bounces=6; c.diffuse_bounces=2; c.glossy_bounces=4; c.transmission_bounces=6; c.transparent_max_bounces=12; c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=4; c.use_light_tree=True; r.threads_mode="AUTO"
