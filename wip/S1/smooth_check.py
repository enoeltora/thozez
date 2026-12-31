"""smoothness test: blender -b scene.blend -P smooth_check.py -- <object names>. PASS: camera amax under 15 and jerk under 300; parts jerk under 1500; camera aim jerk under 4000."""
import bpy, numpy as np, sys
from mathutils import Vector
sc=bpy.context.scene; F=range(sc.frame_start,sc.frame_end+1); c=sc.camera; names=["cam"]+sys.argv[sys.argv.index("--")+1:]; P={n:[] for n in names}; D=[]
for f in F:
    sc.frame_set(f); D.append(c.matrix_world.to_quaternion() @ Vector((0,0,-1)))
    for n in names: P[n].append(tuple(bpy.data.objects[n].matrix_world.translation))
def rep(n,x,unit):
    v=np.linalg.norm(np.diff(x,axis=0),axis=1)*30; a=np.linalg.norm(np.diff(x,2,axis=0),axis=1)*900; j=np.linalg.norm(np.diff(x,3,axis=0),axis=1)*27000
    k=np.argsort(-j)[:4]; print("MO",n,"vmax",v.max().round(2),"amax",a.max().round(1),"jerk max",j.max().round(0),"at s",(k/30).round(2).tolist(),unit)
for n in names: rep(n,np.array(P[n]),"m")
rep("camaim",np.array([tuple(d) for d in D])*57.3,"deg")
