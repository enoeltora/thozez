# smooth-union capsule hand -> marching cubes; saves verts, faces, index-finger pull weight
import numpy as np
from skimage.measure import marching_cubes
V=lambda *a:np.array(a,float)
def chain(m,ang,L,curl,rad):
    """m = MCP, ang = fan angle (deg, + = towards thumb), curl per joint (deg, away from the camera +y)"""
    a=np.radians(ang); p=[m]; c=0
    for l,cu in zip(L,curl):
        c+=np.radians(cu); d=V(np.sin(a)*np.cos(c),np.sin(c),np.cos(a)*np.cos(c)); p.append(p[-1]+d*l)
    return p,rad
F={"idx":chain(V(1.25,0,4.2),3,(2.0,1.25,.85),(0,2,3),(.66,.52,.46,.40)),
"mid":chain(V(.32,-.06,4.4),0,(2.15,1.35,.85),(34,52,38),(.66,.55,.47,.41)),
"rng":chain(V(-.58,-.02,4.12),-3,(2.0,1.3,.85),(42,56,40),(.62,.52,.45,.39)),
"pky":chain(V(-1.4,.06,3.6),-8,(1.55,.95,.75),(38,50,36),(.55,.45,.39,.34)),
"thb":([V(.75,.1,.9),V(2.0,-.05,2.2),V(2.72,-.05,3.35),V(3.0,-.02,4.2)],(.85,.6,.5,.42))}
W0=V(0,0,.2)
CARP={"idx":V(.55,0,1.0),"mid":V(.15,0,1.05),"rng":V(-.25,0,1.0),"pky":V(-.6,0,.9)}
if __name__=="__main__":
    h=.055; X=np.arange(-3.1,4.0,h); Y=np.arange(-1.6,3.9,h); Z=np.arange(-3.2,9.6,h)
    G=np.stack(np.meshgrid(X,Y,Z,indexing="ij"),-1).astype(np.float32)
    def cap(a,b,ra,rb):
        ab=(b-a).astype(np.float32); u=np.clip(((G-a.astype(np.float32))@ab)/(ab@ab),0,1); d=G-(a+u[...,None]*ab).astype(np.float32); return np.sqrt((d*d).sum(-1))-(ra+(rb-ra)*u)
    def smin(a,b,k): q=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-q)+a*q-k*q*(1-q)
    fd={}
    for n,(p,r) in F.items():
        f=None
        for i in range(3):
            a,b=p[i],p[i+1]; m=(a+b)/2; w=r[i]*.42+r[i+1]*.42      # slight waist between the joints
            for q0,q1,r0,r1 in ((a,m,r[i],w),(m,b,w,r[i+1])):
                c=cap(q0,q1,r0,r1); f=c if f is None else smin(f,c,.12)
        fd[n]=f
    palm=cap(V(0,.1,-3.4),W0,.98,.92)
    for n in CARP:
        palm=smin(palm,cap(W0+V(.25*np.sign(CARP[n][0]),.05,.5),F[n][0][0]+V(0,.12,-.1),.92,.60),.45)
    palm=smin(palm,cap(V(-.6,.35,1.2),V(-1.1,.25,3.0),.8,.6),.4)
    d=palm
    for n in ("idx","mid","rng","pky"): d=smin(d,fd[n],.22)
    d=smin(d,fd["thb"],.5); d=smin(d,cap(V(1.2,.2,2.6),V(1.9,0,2.6),.3,.3),.6)
    v,f,_,_=marching_cubes(d,0,spacing=(h,h,h)); v+=np.array([X[0],Y[0],Z[0]])
    ij=[np.clip(((v[:,i]-c[0])/h).round().astype(int),0,len(c)-1) for i,c in enumerate((X,Y,Z))]
    di=fd["idx"][ij[0],ij[1],ij[2]]; do=np.minimum(np.minimum(fd["mid"],fd["thb"]),palm)[ij[0],ij[1],ij[2]]
    s=lambda x:(lambda u:u*u*(3-2*u))(np.clip(x,0,1))
    w=s((v[:,2]-3.85)/1.0)*s((do-di+.12)/.35); w=np.maximum(w,(v[:,2]>5.3)*(di<.2)*1.0)
    np.savez("hand.npz",v=v,f=f,w=w); print(v.shape,f.shape,v.min(0),v.max(0))
