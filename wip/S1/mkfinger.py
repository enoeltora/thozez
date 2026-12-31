import bpy
exec(open("/home/claude/ngiung/base.py").read())
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
if "empty" not in globals():
    pass
exec(open("/home/claude/ngiung/finger.py").read())
o,K,W=finger("P",3,None,nt=240,L=16.)
o.name="FINGER"; print("KIDS",[c.name for c in o.children]); bpy.ops.wm.save_as_mainfile(filepath="/home/claude/ngiung/finger.blend")
