import numpy as np
r=np.random.default_rng(3); T=28.7; ss=lambda x:(lambda u:u*u*(3-2*u))(np.clip(x,0,1)); mj=lambda x:(lambda u:u**3*(10-15*u+6*u*u))(np.clip(x,0,1))
FZ=-110.
# breath: puffs leave the nose, drift to the left and rise a little
N=2400; PER=3.4; PH=np.array([.62]); k=np.arange(N)%3; b0=k*PER+PH[0]+1.75*r.random(N)**.9; U=r.random((N,6)); D=r.normal(size=(N,3)); sg=np.where(np.arange(N)%2==0,1,-1)
def breath(t):
    a=(t-b0)%(3*PER); s=31*(1-np.exp(-a/2.3))*(.72+.5*U[:,0]); w=.16+.115*s*(.55+.45*np.sin(U[:,1]*6.28+a*.5)**2)
    p=np.array([-11.2,0,-3.3])+s[:,None]*np.array([-.93,-.16,-.27])+np.stack([0*a,sg*.6*np.exp(-s/4),.22*a**1.7],1)+D*w[:,None]*np.array([.7,.8,.8])
    p+=(.10*s)[:,None]*np.stack([np.sin(s*.33+t*.7+U[:,2]),.8*np.cos(s*.41+t*.6),np.sin(s*.45-t*.9+U[:,3]*1.5)],1)
    R=(.045+.075*U[:,4]**2)*(1+.03*s)*ss(a/.12)*(1-ss((a-5.6-1.6*U[:,5])/1.4)); return p,R
class Path:      # monotone-free Catmull path through (t, x,y,z), eased by local speed
    def __init__(s,K): K=np.array(K,float); s.t=K[:,0]; s.p=K[:,1:]; d=np.diff(s.p,axis=0)/np.diff(s.t)[:,None]; m=np.zeros_like(s.p); h=np.diff(s.t)[:,None]; m[1:-1]=(d[:-1]*h[1:]+d[1:]*h[:-1])/(h[1:]+h[:-1]); s.m=m
    def __call__(s,t):
        t=np.clip(t,s.t[0],s.t[-1]); i=min(np.searchsorted(s.t,t,"right")-1,len(s.t)-2); h=s.t[i+1]-s.t[i]; u=(t-s.t[i])/h; return s.p[i]*(2*u**3-3*u*u+1)+s.m[i]*h*(u**3-2*u*u+u)+s.p[i+1]*(3*u*u-2*u**3)+s.m[i+1]*h*(u**3-u*u)
EAR0=(-3.3,-12.2,2.3)
A=Path([(-.1,*EAR0),(.45,-2.5,-10.1,.9),(1.0,-2.2,-9.9,.5),(1.45,-2.7,-10.3,1.0),(2.15,-9,-15,5.5),(3.1,-30,-22,9),(4.6,-46,-12,-6),(5.9,-39,-8,-2.5),(6.7,-33.5,-9.5,-5.2),(7.5,-28.5,-6,-.8),(8.3,-23.5,-8.5,-4.6),(9.1,-19,-6,-.6),(10.0,-16.3,-8,2.4),(10.9,-16,-9.2,5),(12.7,-16.2,-9.4,5.2),(14.0,-26,-11,7.5),(14.6,-25.5,-11,7.2),(15.6,-3.0,-10.6,1.2),(16.2,-2.3,-10.0,.6),(17.0,-2.6,-10.3,1.0),(18.0,4,-13,8.5),(18.9,-6,-13,14.5),(19.8,-17,-9,5),(20.6,-8,-13,-1),(21.4,-1.5,-13,3),(22.3,6,-16,10),(26.6,-8,-16,9),(27.9,-7,-17,6),(T,*EAR0)])
B=Path([(20.8,-14,-12,16),(21.7,-9,-9,12.5),(22.5,2,-10,9),(23.2,-3,-9,14),(24.0,-13,-8,9),(24.8,-9,-7,10),(25.9,-4.6,-2.2,8.2),(T,-4.6,-2.2,8.2)])
wob=lambda t:np.array([.16*np.sin(t*5.1),.12*np.sin(t*4.3+1),.20*np.sin(t*6.1+2)])
def sA(t): return float(np.interp(t,[0,1.6,3.2,4.6,9,10.4,11.2,12.7,13.8,14.6,15.6,17,18,21.4,26.5,28.2],[.85,.70,1.1,1.35,1.35,1.3,.95,.95,1.6,1.6,.66,.66,1.45,1.45,1.2,.85]))
def pa(t): return A(t)+wob(t)*(.45+.5*sA(t))
def land(t): return float(ss((t-25.5)/.4)) if t<27.9 else 1.
def pb(t): return B(t)+wob(t)*(1-land(t))*1.0+np.array([0,0,FZ])
