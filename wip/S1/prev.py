import bpy,sys,math,numpy as np
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; c=sc.collection
def add(n,loc=(0,0,0)):
    z=np.load(n); me=bpy.data.meshes.new(n); me.from_pydata(z["v"].tolist(),[],z["f"][:,::-1].tolist()); me.polygons.foreach_set("use_smooth",[True]*len(z["f"])); o=bpy.data.objects.new(n,me); o.location=loc; c.objects.link(o); m=bpy.data.materials.new("m"); m.use_nodes=True; b=m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value=(.45,.22,.14,1); b.inputs["Roughness"].default_value=.45; me.materials.append(m)
add("head.npz"); add("ear.npz",(0,-6.55,0)); add("foot.npz",(0,0,-80))
for r,e,s in (((-5,-6,6),3,1),((6,3,5),2.5,.7),((3,-8,-2),.6,1)): d=bpy.data.lights.new("s","SUN"); d.energy=e; o=bpy.data.objects.new("s",d); o.rotation_euler=(-Vector(r)).to_track_quat("-Z","Y").to_euler(); c.objects.link(o)
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.02,.02,.03,1)
cd=bpy.data.cameras.new("c"); cam=bpy.data.objects.new("c",cd); c.objects.link(cam); sc.camera=cam; sc.render.engine="BLENDER_EEVEE"; sc.eevee.taa_render_samples=8; sc.eevee.use_gtao=True; sc.render.resolution_x=600; sc.render.resolution_y=700; cd.lens=50
for i,(p,q) in enumerate((((0,-60,-3),(0,0,-3)),((-38,-46,2),(-2,0,-3)),((-1,-23,1),(0.3,-7,0)),((-7,-19,2),(0,-7,0)),((-28,-42,-62),(-4,0,-74)))):
    cam.location=p; cam.rotation_euler=(Vector(q)-Vector(p)).to_track_quat("-Z","Y").to_euler(); sc.render.filepath=f"/home/claude/ngiung/test/p{i}.png"; bpy.ops.render.render(write_still=True)
