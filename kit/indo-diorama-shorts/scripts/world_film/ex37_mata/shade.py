# floaters: strand points (relative to the nodal point), their motion in the gel, and their projected shadows
import numpy as np
NP=np.array([0,0,.80]); RR=1.322; NS=4; K=64; T=28.4; FPS=30
C=np.array([[-.30,.27,-.98],[-.40,-.30,-1.20],[-.50,.10,-1.60],[-.24,-.05,-.58]]); SZ=[.26,.235,.18,.13]
SH=[(1.75,1.15,.3,.5),(2.2,.95,1.6,-.6),(1.5,1.5,2.4,1.1),(2.5,.8,0.,2.2)]
def curl(k):    # meandering thread, max half size 1, in the (y,z) plane
    A,f,p,q=SH[k]; u=np.linspace(0,1,K); th=A*np.sin(2*np.pi*f*u+p)+q; c=np.cumsum(np.stack([np.cos(th),np.sin(th)],1),0); c-=(c.max(0)+c.min(0))/2; return c/np.abs(c).max()
def strand(k):
    c=curl(k); u=np.linspace(0,1,K); return C[k]+SZ[k]*np.stack([.16*np.sin(5*u+k),c[:,0],c[:,1]],1)
S=[strand(k) for k in range(NS)]
def mj(u): u=np.clip(u,0,1); return u*u*u*(10-15*u+6*u*u)
TILT=-24.
def pitch(t):   # eye angle in the section (deg): follows the "chase" at 14.9-18.2
    return TILT*(mj((t-4.0)/1.4)-mj((t-24.1)/1.2))+ (-17*mj((t-14.95)/.55)+34*mj((t-16.35)/.6)-17*mj((t-18.3)/1.1))
F=np.arange(-2,int(T*FPS)+4); th=pitch(F/FPS); g=np.zeros(len(F)); v=0.
for i in range(1,len(F)):   # gel: a soft, damped follower that swings past
    for _ in range(4): v+=(-(2*np.pi*.62)**2*(g[i-1]-th[i])-2*.22*(2*np.pi*.62)*v)/120; g[i-1]+=v/120
    g[i]=g[i-1]
LAG=np.clip(g-th,-15,15)
def rot(t):
    i=int(round(t*FPS))+2; d=np.radians(LAG[min(i,len(F)-1)]+3.0*np.sin(.9*t+.4)); w=np.radians(2.2*np.sin(.7*t)); return d,w
def R(t):
    d,w=rot(t); cx,sx=np.cos(d),np.sin(d); cy,sy=np.cos(w),np.sin(w); return np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])
def proj(t,sub=None):
    M=R(t); out=[]
    for k in range(NS):
        p=S[k]@M.T; d=p/np.linalg.norm(p,axis=1)[:,None]; b=d@NP; s=-b+np.sqrt(b*b-NP@NP+RR*RR); q=NP+d*s[:,None]; tg=np.gradient(q,axis=0); n=np.cross(q,tg); n/=np.linalg.norm(n,axis=1)[:,None]+1e-9; w=(.026+.016*np.abs(np.sin(np.arange(K)*.37+k)))*np.minimum(1,np.minimum(np.arange(K)+.5,K-.5-np.arange(K))/5); out.append((p+NP,q,n,w*(SZ[k]/.3)**.5))
    return out
