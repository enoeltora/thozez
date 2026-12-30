import bpy, bmesh, math, random, sys, numpy as np
from mathutils import Vector, Matrix, Euler, Quaternion
P="/home/claude/bintang/"; sys.path.insert(0,P); FPS=30; TOTAL=32.0; NF=round(TOTAL*FPS); random.seed(4)
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; col=sc.collection
FONT=bpy.data.fonts.load("/usr/share/fonts/truetype/google-fonts/ofl/archivoblack/ArchivoBlack-Regular.ttf")
def lin(h,k=1.):
    h=h.lstrip("#"); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]; return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4)*k for x in c)
RED="#E01A2A"; clamp=lambda x,a=0.,b=1.:max(a,min(b,x))
ss=lambda x:(lambda u:u*u*(3-2*u))(clamp(x))
def back(x): x=clamp(x); return 0 if x<=0 else 1+2.4*(x-1)**3+1.4*(x-1)**2
def pop(t,a,b,d=.38): return back((t-a)/d)*(1-ss((t-b)/.22))
# ---------- materials ----------
class NT:
    def __init__(s,t): s.t=t; s.l=t.links
    def n(s,k,**kw):
        x=s.t.nodes.new(k)
        for a,v in kw.items(): setattr(x,a,v)
        return x
    def math(s,op,a,b=None):
        x=s.n("ShaderNodeMath",operation=op)
        for i,v in enumerate((a,b)):
            if v is None: continue
            if isinstance(v,(int,float)): x.inputs[i].default_value=v
            else: s.l.new(v,x.inputs[i])
        return x.outputs[0]
    def mix(s,f,a,b):
        x=s.n("ShaderNodeMix",data_type="RGBA")
        for i,v in ((0,f),(6,a),(7,b)):
            if isinstance(v,(int,float)): x.inputs[i].default_value=v
            elif isinstance(v,tuple): x.inputs[i].default_value=(*v,1)
            else: s.l.new(v,x.inputs[i])
        return x.outputs[2]
    def srange(s,v,a,b,c=0.,d=1.):
        x=s.n("ShaderNodeMapRange",interpolation_type="SMOOTHSTEP"); s.l.new(v,x.inputs[0])
        for i,k in enumerate((a,b,c,d)): x.inputs[i+1].default_value=k
        return x.outputs[0]
def front(o,dy,Q=None):  # move the origin towards the camera: transparent objects sort by their origin
    if Q: d=Q.inverted()@Vector((0,dy,0)); o.data.transform(Matrix.Translation(-d),shape_keys=True); o.location=o.location+d; return o
    q=o.matrix_basis.to_3x3().inverted()@Vector((0,dy,0)) if o.rotation_mode=="XYZ" else Vector((0,dy,0)); T=Matrix.Translation(-q)
    o.data.transform(T,shape_keys=True); o.location=o.location+Vector((0,dy,0)); return o
def mat(name,c,r=.35,m=0.,coat=.35,e=0.):
    M=bpy.data.materials.new(name); M.use_nodes=True; b=M.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value=(*lin(c),1); b.inputs["Roughness"].default_value=r; b.inputs["Metallic"].default_value=m; b.inputs["Coat Weight"].default_value=coat; b.inputs["Coat Roughness"].default_value=.06
    if e: b.inputs["Emission Color"].default_value=(*lin(c),1); b.inputs["Emission Strength"].default_value=e
    return M
def glass(name,face,rim,a0,a1,p=2.2,rough=.08,em=.35,val=False):
    """clear body, coloured bright rim: alpha and colour follow the viewing angle"""
    M=mat(name,face,rough,0,.6); t=NT(M.node_tree); b=M.node_tree.nodes["Principled BSDF"]; lw=t.n("ShaderNodeLayerWeight"); lw.inputs[0].default_value=.5
    f=t.math("POWER",lw.outputs["Facing"],p); c=t.mix(f,lin(face),lin(rim)); t.l.new(c,b.inputs["Base Color"]); t.l.new(c,b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value=em
    al=t.math("ADD",a0,t.math("MULTIPLY",f,a1-a0))
    k=t.n("ShaderNodeValue",name="K"); k.outputs[0].default_value=1.; t.l.new(t.math("MULTIPLY",al,k.outputs[0]),b.inputs["Alpha"]); t.l.new(t.math("MULTIPLY",k.outputs[0],.5),b.inputs["Specular IOR Level"]); t.l.new(t.math("MULTIPLY",k.outputs[0],.6),b.inputs["Coat Weight"])
    M.blend_method="BLEND"; M.shadow_method="NONE"; M.show_transparent_back=False; return M
mWHT=mat("wht","#FBFAF8",.28,e=.12); mBONE=mat("bone","#DCD0C2",.34,e=.03); mBON2=mat("bone2","#DCD0C2",.34,e=.03); mCART=mat("cart","#AEBBC9",.10,coat=1,e=.05); mRED=mat("red",RED,.22,coat=.8,e=.22); mINK=mat("ink","#17131A",.2,coat=.8); mSIL=mat("sil","#D5D8DF",.16,1.,0,e=.30); mCHR=mat("chr","#EDEFF4",.06,1.,0)
mSK=glass("skin","#B23A3E","#FF8A84",.20,.95,1.7,.22,.30); mSK2=glass("skin2","#8F8A92","#FFFFFF",.18,.92,1.7,.22,.30)
mCAP=glass("capsule","#D9DDE6","#FFFFFF",.07,.75,2.4,.05,.45); mFL=glass("fluid","#7FB7E6","#D8F0FF",.38,.85,1.6,.04,.35); mBUB=glass("bubble","#1A1D24","#FFFFFF",.50,1.,1.25,.03,1.0); mWAT=glass("water","#4E9BE0","#8CC6F5",.48,.85,1.8,.05,.25); mGL=glass("glass","#C9D2DC","#59606E",.06,.62,2.6,.03,.05)
mGLOW=mat("glow","#FF3040",.4,e=3.5); mWG=mat("wglow","#FFFFFF",.4,e=2.5); mPT=mat("pt","#EAF6FF",.3,e=1.0); mDST=mat("dst","#FFB0AC",.5,e=.7); mDSTs=mat("dstr","#FF2C3C",.5,e=1.2); mGRY=mat("gry","#8E8A92",.3)
# ---------- mesh helpers ----------
def obj(name,data,m=None,parent=None,loc=(0,0,0),rot=(0,0,0)):
    o=bpy.data.objects.new(name,data); col.objects.link(o); o.location=loc; o.rotation_euler=rot
    if m: data.materials.clear(); data.materials.append(m)
    if parent: o.parent=parent
    return o
def empty(n,loc=(0,0,0),parent=None,rot=(0,0,0)): return obj(n,None,None,parent,loc,rot)
def smooth(o): o.data.polygons.foreach_set("use_smooth",[True]*len(o.data.polygons)); return o
def pyd(name,vs,fs,m,parent=None,loc=(0,0,0),rot=(0,0,0)): me=bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in vs],[],[tuple(f) for f in fs]); me.update(); return smooth(obj(name,me,m,parent,loc,rot))
def lvs(prof,n): return [(r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n),z) for i in range(n) for r,z in prof]
def lathe(name,prof,m,parent=None,loc=(0,0,0),rot=(0,0,0),n=64):
    k=len(prof); fs=[(i*k+j,((i+1)%n)*k+j,((i+1)%n)*k+j+1,i*k+j+1) for i in range(n) for j in range(k-1)]; return pyd(name,lvs(prof,n),fs,m,parent,loc,rot)
def shapes(o,profs,n=64):
    o.shape_key_add(name="Basis"); out=[]
    for i,p in enumerate(profs):
        k=o.shape_key_add(name=f"k{i}"); k.data.foreach_set("co",np.array(lvs(p,n),np.float32).ravel()); out.append(k)
    return out
def sphere(name,r,m,parent=None,loc=(0,0,0),seg=48): bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=seg,v_segments=seg//2,radius=r); me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); return smooth(obj(name,me,m,parent,loc))
def cube(name,s,m,parent=None,loc=(0,0,0),bev=.05,rot=(0,0,0)):
    x,y,z=[v/2 for v in s]; o=pyd(name,[(a*x,b*y,c*z) for a in (-1,1) for b in (-1,1) for c in (-1,1)],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m,parent,loc,rot)
    if bev: d=o.modifiers.new("b","BEVEL"); d.width=bev; d.segments=4; o.data.use_auto_smooth=True
    return o
def torus(name,R,r,m,parent=None,loc=(0,0,0),rot=(0,0,0),n=96): return lathe(name,[(R+r*math.cos(a),r*math.sin(a)) for a in [2*math.pi*i/16 for i in range(17)]],m,parent,loc,rot,n)
_c=bpy.data.curves.new("cal","FONT"); _c.body="H"; _c.font=FONT; _c.size=1; _o=bpy.data.objects.new("cal",_c); col.objects.link(_o); bpy.context.view_layer.update(); CAPK=max(v[1] for v in _o.bound_box); bpy.data.objects.remove(_o)
def text(name,s,h,m,parent=None,loc=(0,0,0),depth=.12,bev=.035,sp=.96,align="CENTER"):
    c=bpy.data.curves.new(name,"FONT"); c.body=s; c.font=FONT; c.size=h/CAPK; c.extrude=depth; c.bevel_depth=bev*h; c.bevel_resolution=2; c.offset=-bev*h*.55; c.align_x=align; c.space_character=sp; c.resolution_u=6
    e=empty("E"+name,loc,parent); o=obj(name,c,m,e,(0,0,-h/2),(math.pi/2,0,0)); return e
