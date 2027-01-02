# wkit: Cycles product look (Blender 5). Dark studio, anisotropic metals, flat parts from 2D outlines with polished edges.
import sys; sys.path.insert(0,__import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from kit5 import *
from shapely.geometry import Point, Polygon, LineString, MultiPolygon, box as sbox
from shapely.ops import unary_union
from shapely import affinity
def P(m): return m.node_tree.nodes["Principled BSDF"]
def metal(n,col,rough,aniso=0.,mode=None,scr=.06,bump=None,tint=None,z=1.):
    """metal with polish that varies: long fine scratches in the roughness, optional radial or straight brushing"""
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; N=t.nodes.new; L=t.links.new; b=P(m); I=b.inputs; I["Base Color"].default_value=(*col,1); I["Metallic"].default_value=1; I["Roughness"].default_value=rough
    if tint: I["Specular Tint"].default_value=(*tint,1)
    tc=N("ShaderNodeTexCoord"); mp=N("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(3,42,3); mp.inputs["Rotation"].default_value=(.2,.3,.6); L(tc.outputs["Object"],mp.inputs[0]); a=N("ShaderNodeTexNoise"); a.inputs["Scale"].default_value=3; a.inputs["Detail"].default_value=5; L(mp.outputs[0],a.inputs[0]); c=N("ShaderNodeTexNoise"); c.inputs["Scale"].default_value=1.7; c.inputs["Detail"].default_value=3; L(tc.outputs["Object"],c.inputs[0]); mx=N("ShaderNodeMath"); mx.operation="MULTIPLY"; L(a.outputs[0],mx.inputs[0]); L(c.outputs[0],mx.inputs[1]); mr=N("ShaderNodeMapRange"); mr.inputs[1].default_value=.12; mr.inputs[2].default_value=.42; mr.inputs[3].default_value=max(.03,rough-scr*.6); mr.inputs[4].default_value=rough+scr; L(mx.outputs[0],mr.inputs[0]); L(mr.outputs[0],I["Roughness"])
    if aniso: I["Anisotropic"].default_value=aniso; tg=N("ShaderNodeTangent"); tg.direction_type="RADIAL"; tg.axis="Z"; L(tg.outputs[0],I["Tangent"])
    h=None
    if mode=="stripes": # Geneva waves
        w=N("ShaderNodeTexWave"); w.wave_type="BANDS"; w.bands_direction="X"; w.wave_profile="SAW"; w.inputs["Scale"].default_value=1.15*z; w.inputs["Distortion"].default_value=0; L(tc.outputs["Object"],w.inputs[0]); h=(w.outputs[1],.9,.16)
    if mode=="lathe": mp2=N("ShaderNodeVectorMath"); mp2.operation="LENGTH"; sx=N("ShaderNodeVectorMath"); sx.operation="MULTIPLY"; sx.inputs[1].default_value=(1,1,0); L(tc.outputs["Object"],sx.inputs[0]); L(sx.outputs[0],mp2.inputs[0]); s=N("ShaderNodeTexNoise"); s.noise_dimensions="1D"; s.inputs["Scale"].default_value=60*z; L(mp2.outputs["Value"],s.inputs["W"]); h=(s.outputs[0],.16,.01)
    if mode=="perl": # pearl dots, one height picture
        im=perlage(); tx=N("ShaderNodeTexImage"); tx.image=im; mp3=N("ShaderNodeMapping"); mp3.inputs["Scale"].default_value=(.42*z,.42*z,1); L(tc.outputs["Object"],mp3.inputs[0]); L(mp3.outputs[0],tx.inputs[0]); h=(tx.outputs[0],.30,.02)
    if mode=="cast": s=N("ShaderNodeTexNoise"); s.inputs["Scale"].default_value=70*z; s.inputs["Detail"].default_value=4; L(tc.outputs["Object"],s.inputs[0]); h=(s.outputs[0],.25,.01)
    if h: bp=N("ShaderNodeBump"); bp.inputs["Strength"].default_value=h[1]; bp.inputs["Distance"].default_value=h[2]; L(h[0],bp.inputs["Height"]); L(bp.outputs[0],I["Normal"])
    return m
_pl=None
def perlage(S=768,n=9):
    global _pl
    if _pl: return _pl
    H=np.zeros((S,S),np.float32); yy,xx=np.mgrid[0:S,0:S]; d=S/n; r=d*.78
    for j in range(n):
        for i in range(n):
            cx,cy=(i+.5*(j%2))*d+d/2,j*d+d/2; dx=(xx-cx+S/2)%S-S/2; dy=(yy-cy+S/2)%S-S/2; q=np.hypot(dx,dy); k=q<r; H[k]=(.55+.35*np.sin(q*1.9)*.35+.45*(q/r))[k]
    im=bpy.data.images.new("perl",S,S,float_buffer=True); im.colorspace_settings.name="Non-Color"; a=np.ones((S,S,4),np.float32); a[...,:3]=H[...,None]; im.pixels.foreach_set(a.ravel()); im.pack(); _pl=im; return im
def ruby(n="ruby",e=.0): m=bpy.data.materials.new(n); m.use_nodes=True; I=P(m).inputs; I["Base Color"].default_value=(.86,.010,.030,1); I["Roughness"].default_value=.03; I["IOR"].default_value=1.76; I["Transmission Weight"].default_value=.72; I["Coat Weight"].default_value=.5; I["Emission Color"].default_value=(1,.02,.03,1); I["Emission Strength"].default_value=e; return m
def plain(n,col,rough,coat=0.,metallic=0.): m=bpy.data.materials.new(n); m.use_nodes=True; I=P(m).inputs; I["Base Color"].default_value=(*col,1); I["Roughness"].default_value=rough; I["Coat Weight"].default_value=coat; I["Metallic"].default_value=metallic; return m
def flat(n,g,z,th,mat,par=None,b=.012,res=3):
    """solid plate from a shapely shape (holes kept), polished chamfer all round"""
    cu=bpy.data.curves.new(n,"CURVE"); cu.dimensions="2D"; cu.fill_mode="BOTH"; g2=g.buffer(-b) if b else g; gs=g2.geoms if isinstance(g2,MultiPolygon) else [g2]
    for q in gs:
        for rg in [q.exterior,*q.interiors]:
            c=np.array(rg.coords)[:-1]; s=cu.splines.new("POLY"); s.points.add(len(c)-1); s.points.foreach_set("co",np.c_[c,np.zeros(len(c)),np.ones(len(c))].astype(np.float32).ravel()); s.use_cyclic_u=True
    cu.extrude=max(1e-4,th/2-b); cu.bevel_depth=b; cu.bevel_resolution=res; o=bpy.data.objects.new(n,cu); sc.collection.objects.link(o); dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); o=bpy.data.objects.new(n,me); sc.collection.objects.link(o); me.materials.clear(); me.materials.append(mat); me.polygons.foreach_set("use_smooth",[True]*len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(38)); o.location.z=z; o.parent=par; return o
def pl(r,a): a=math.radians(a); return (r*math.cos(a),r*math.sin(a))
def gear(R,nt,rin,ns=5,hub=.16,sw=.085,add=None,rim=None):
    """toothed wheel with curved spokes: R pitch radius"""
    p=2*math.pi*R/nt; ad=add or p*.32; q=[]
    for k in range(nt):
        for da,r in((-.27,R-ad*1.15),(-.21,R-ad*.1),(-.09,R+ad),(.09,R+ad),(.21,R-ad*.1),(.27,R-ad*1.15)): q.append(pl(r,360*(k+da)/nt))
    g=Polygon(q).difference(Point(0,0).buffer(rin,96)); sp=[LineString([pl(hub*.5,360*k/ns),pl((hub+rin)/2,360*k/ns+7),pl(rin+.03,360*k/ns+3)]).buffer(sw/2,16) for k in range(ns)]; g=unary_union([g,Point(0,0).buffer(hub,64),*sp]).buffer(.035,8).buffer(-.035,8) if False else unary_union([g,Point(0,0).buffer(hub,64),*sp]); return g
def screw(x,y,z,r,mat,par,a=20,h=.07): g=Point(0,0).buffer(r,48).difference(affinity.rotate(sbox(-r*1.2,-r*.13,r*1.2,r*.13),a,origin=(0,0))); o=flat("sc",g,z+h/2,h,mat,par,r*.10); o.location.x=x; o.location.y=y; lathe("scb",[(0,z),(r*.93,z),(r*.93,z+h*.45),(0,z+h*.45)],mat,par,48,.002).location=(x,y,0); return o
def jewel(x,y,z,r,rb,mt,par,cup=True): o=lathe("jw",[(r*.24,z-.05),(r,z-.05),(r,z+.035),(r*.82,z+.05),(r*.52,z+.045),(r*.30,z+.005),(r*.24,z-.02)],rb,par,72,r*.05); o.location=(x,y,0); c=lathe("ch",[(r*1.0,z-.05),(r*1.45,z-.05),(r*1.45,z+.045),(r*1.32,z+.07),(r*1.06,z+.052),(r*1.0,z+.03)],mt,par,72,r*.06); c.location=(x,y,0); return o
