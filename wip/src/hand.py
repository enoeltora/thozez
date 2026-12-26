import numpy as np
from skimage.measure import marching_cubes
V=lambda *a:np.array(a,float)
def chain(m,ang,L,curl,rad):
    a=np.radians(ang); p=[m]; c=0
    for l,cu in zip(L,curl):
        c+=np.radians(cu); d=V(np.sin(a)*np.cos(c),np.sin(c),np.cos(a)*np.cos(c)); p.append(p[-1]+d*l)
    return p,rad
F={"idx":chain(V(1.22,0,4.2),7,(1.95,1.2,.85),(2,7,6),(.62,.53,.47,.41)),
"mid":chain(V(.32,-.06,4.4),1.5,(2.15,1.35,.9),(1,7,6),(.63,.55,.48,.42)),
"rng":chain(V(-.58,-.02,4.12),-4,(2.0,1.3,.88),(3,8,6),(.60,.52,.46,.40)),
"pky":chain(V(-1.42,.06,3.6),-11,(1.55,.95,.78),(5,8,6),(.53,.45,.40,.35)),
"thb":([V(.75,.15,.9),V(2.1,.25,2.1),V(2.95,.35,3.2),V(3.35,.42,4.15)],(.9,.64,.54,.44))}
W0=V(0,0,.2); h=.06; X=np.arange(-3.2,4.4,h); Y=np.arange(-1.7,2.6,h); Z=np.arange(-3.6,9.6,h)
G=np.stack(np.meshgrid(X,Y,Z,indexing="ij"),-1).astype(np.float32)
def cap(a,b,ra,rb):
    ab=(b-a).astype(np.float32); u=np.clip(((G-a.astype(np.float32))@ab)/(ab@ab),0,1); d=G-(a+u[...,None]*ab).astype(np.float32); return np.sqrt((d*d).sum(-1))-(ra+(rb-ra)*u)
def smin(a,b,k): q=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-q)+a*q-k*q*(1-q)
fd={}
for n,(p,r) in F.items():
    f=None
    for i in range(3):
        a,b=p[i],p[i+1]; m=(a+b)/2; w=r[i]*.44+r[i+1]*.44+.03
        for q0,q1,r0,r1 in ((a,m,r[i],w),(m,b,w,r[i+1])): c=cap(q0,q1,r0,r1); f=c if f is None else smin(f,c,.14)
    fd[n]=f
palm=cap(V(0,.1,-3.9),W0,.95,.92)
for nx,n in ((.55,"idx"),(.15,"mid"),(-.25,"rng"),(-.6,"pky")): palm=smin(palm,cap(W0+V(.25*np.sign(nx),.05,.5),F[n][0][0]+V(0,.1,-.1),.90,.60),.45)
palm=smin(palm,cap(V(-.6,.45,1.2),V(-1.1,.35,3.0),.8,.6),.4); palm=smin(palm,cap(V(.7,.5,1.1),V(1.6,.4,2.0),.75,.6),.4)
d=palm
for n in ("idx","mid","rng","pky"): d=smin(d,fd[n],.20)
d=smin(d,fd["thb"],.5); d=smin(d,cap(V(1.2,.2,2.6),V(1.9,.1,2.6),.3,.3),.6)
# palm creases: shallow grooves on the palm side
for a,b in ((V(1.5,1.0,3.3),V(-.3,1.25,3.0)),(V(.9,1.2,2.4),V(-1.5,1.0,2.9)),(V(.9,1.3,2.5),V(.1,1.35,.7))): d=np.maximum(d,-cap(a,b,.10,.07)) if 0 else -smin(-d,cap(a,b,.12,.06),.12)
from scipy.ndimage import gaussian_filter; d=gaussian_filter(d,1.9)
v,f,_,_=marching_cubes(d,0,spacing=(h,h,h)); v+=np.array([X[0],Y[0],Z[0]]); np.savez("hand.npz",v=v.astype(np.float32),f=f); print(v.shape,v.min(0),v.max(0))
# glass Y tube, xz plane
h=.07; X=np.arange(-4.6,4.6,h); Y=np.arange(-1.4,1.4,h); Z=np.arange(-5.6,6.0,h); G=np.stack(np.meshgrid(X,Y,Z,indexing="ij"),-1).astype(np.float32)
J=V(0,0,0); R=1.08; d=cap(V(0,0,-7),J,R,R)
for s in (-1,1): d=smin(d,cap(J,V(s*4.35,0,6.6),R,R),.5)
v,f,_,_=marching_cubes(d,0,spacing=(h,h,h)); v+=np.array([X[0],Y[0],Z[0]])
z=V(2.9*1,0,4.4); L=np.linalg.norm(z); u=(np.abs(v[:,0])*z[0]+v[:,2]*z[2])/L
keep=(v[:,2]>-4.4)&((u<L)|(v[:,2]<0)); f=f[keep[f].all(1)]; ix=np.unique(f); mp=-np.ones(len(v),int); mp[ix]=np.arange(len(ix)); np.savez("ytube.npz",v=v[ix].astype(np.float32),f=mp[f]); print(len(ix))
