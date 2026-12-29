import bpy,sys
sys.argv=["x","--","n","60","99999","1"]; exec(open("/home/claude/gatal/rend.py").read()); put(69); sc.frame_set(69); sc.eevee.use_motion_blur=False
b=bpy.data.materials["cut"].node_tree.nodes["Principled BSDF"]; nt=bpy.data.materials["cut"].node_tree
def r(i): sc.render.filepath=P+f"test/d{i}.jpg"; bpy.ops.render.render(write_still=True)
def ob(n): bpy.data.objects[n].hide_render=True
r(0); b.inputs["Coat Weight"].default_value=0; r(1); nt.links.remove(b.inputs["Normal"].links[0]); r(2); ob("col"); r(3)
