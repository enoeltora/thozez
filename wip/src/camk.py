def camk(t):
    t=clamp(t,0,TOTAL); i=max(j for j in range(len(CAM)-1) if CAM[j][0]<=t); a,b=CAM[i],CAM[i+1]; h=b[0]-a[0]; u=(t-a[0])/h; out=[]
    def vec(j,c): return Vector(CAM[j][c]) if c<3 else Vector((CAM[j][3],0,0))
    def tan(j,c):
        if j==0 or j==len(CAM)-1: return (vec(1,c)-vec(0,c))/CAM[1][0]*.6 
        d0=(vec(j,c)-vec(j-1,c))/(CAM[j][0]-CAM[j-1][0]); d1=(vec(j+1,c)-vec(j,c))/(CAM[j+1][0]-CAM[j][0]); return Vector([0 if x*y<=0 else 2*x*y/(x+y) for x,y in zip(d0,d1)])
    for c in (1,2,3): out.append(vec(i,c)*(2*u**3-3*u*u+1)+tan(i,c)*h*(u**3-2*u*u+u)+vec(i+1,c)*(-2*u**3+3*u*u)+tan(i+1,c)*h*(u**3-u*u))
    return out
cd=bpy.data.cameras.new("cam"); cam=bpy.data.objects.new("cam",cd); col.objects.link(cam); sc.camera=cam; cd.clip_end=300; cd.clip_start=.05; cam.rotation_mode="QUATERNION"
