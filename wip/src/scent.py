# scent cloud: same dots, new shapes. pos(t) -> (N,3) positions and (N,) radii
import numpy as np
N=2600; R=np.random.default_rng(5); U=R.random((N,8)); Gs=R.normal(size=(N,3))
s=lambda x:(lambda u:u*u*(3-2*u))(np.clip(x,0,1))
BX,CX,DX=-20.,0.,-20.
def swirl(t,a=.12,k=1.): 
    p=U[:,:3]*6.28; return a*np.stack([np.sin(t*1.3*k+p[:,0]),np.sin(t*1.1*k+p[:,1]),np.sin(t*1.5*k+p[:,2])],1)
def hands(t,gx=2.4):   # rises from both palms and curls in between
    v=(U[:,0]+t*(.16+.10*U[:,1]))%1.; side=np.where(U[:,2]<.5,-1,1); x=side*(gx*(1-.75*s(v*1.3)))+.45*np.sin(v*7+U[:,3]*6.28)*v; y=-.6+Gs[:,1]*.45*(.4+v)-.8*v; z=1.2+6.8*U[:,4]*(1-.45*v)+3.6*v+.3*np.sin(v*9+U[:,5]*6)
    r=np.sin(np.pi*np.clip(v,0,1))**.6; return np.stack([x,y,z],1),r
def jar(t):
    k=U[:,0]<.28; v=(U[:,1]+t*.42)%1.
    inl=np.stack([.16*Gs[:,0]*(.6+1.6*v),.16*Gs[:,1]*(.6+1.6*v),9.6-5.0*v],1)
    a=U[:,2]*6.28+t*(.5+.6*U[:,3]); rr=1.75*np.sqrt(U[:,4]); f=np.stack([rr*np.cos(a),rr*np.sin(a),1.7+4.3*U[:,5]+.25*np.sin(t*1.4+U[:,6]*6.28)],1)
    p=np.where(k[:,None],inl,f); p[:,0]+=BX; return p,np.where(k,np.minimum(1,8*(1-v))*1.,.8)
def yarm(t):
    v=(U[:,0]+t*(.13+.05*U[:,1]))%1.; L=6.6*(1-v)-.3; d=np.array([-.5505,0,.8349]); n=np.array([.8349,0,.5505]); a=U[:,2]*6.28+t*.8+v*5; r=.86*np.sqrt(U[:,3])*(1-.35*v)
    p=L[:,None]*d+(r*np.cos(a))[:,None]*n+(r*np.sin(a))[:,None]*np.array([0,1.,0]); p[:,2]+=5.0; p[:,0]+=CX; return p,np.sin(np.pi*np.clip(v*.97+.03,0,1))**.5
def bez(P,u):
    a,b,c,d=[np.array(q,float) for q in P]; u=u[:,None]; return (1-u)**3*a+3*(1-u)**2*u*b+3*(1-u)*u*u*c+u**3*d
CLA=np.array([-.95,-.35,5.05])
def brain(t):
    k=U[:,0]<.55; v=(U[:,1]+t*(.22+.1*U[:,2]))%1.; q=bez([(-5.6,-3.4,9.6),(-3.6,-2.6,8.6),(-2.2,-2.0,6.2),CLA],v)+Gs*(.55*(1-v)+.05)[:,None]
    a=Gs/np.linalg.norm(Gs,axis=1)[:,None]*(U[:,3]**.5)[:,None]*np.array([.62,.5,.62]); c=CLA+a+swirl(t,.03,2)
    p=np.where(k[:,None],q,c); p=p.copy(); p[:,0]+=DX; return p,np.where(k,np.sin(np.pi*np.clip(v,0,1))**.5,.75)
def warn(t):   # the smell becomes a warning sign
    A=np.array([[0,7.3],[2.35,3.2],[-2.35,3.2]]); k=(U[:,0]*3).astype(int); u=U[:,1]; e=A[k]+(A[(k+1)%3]-A[k])*u[:,None]; p=np.stack([e[:,0]+.13*Gs[:,0],-2.0+.13*Gs[:,1],e[:,1]+.13*Gs[:,2]],1)
    m=U[:,2]<.36; bar=U[:,3]<.78; zz=np.where(bar,4.75+1.25*U[:,4],3.98+.16*Gs[:,2]); xx=np.where(bar,(.17+.10*(zz-4.7))*Gs[:,0]*.8,.16*Gs[:,0]); i=np.stack([xx,-2.0+.12*Gs[:,1],zz],1)
    return np.where(m[:,None],i,p)+swirl(t,.03,2),np.full(N,.95)
def mix(a,b,u,t,curl=1.2):
    d=np.clip(u*1.5-U[:,7]*.5,0,1); e=s(d)[:,None]; p=a[0]*(1-e)+b[0]*e; k=np.sin(np.pi*d)[:,None]*curl; return p+k*np.stack([np.sin(U[:,3]*6.28+t*3),np.cos(U[:,3]*6.28+t*3)*.5,np.sin(U[:,5]*6.28+t*2.5)],1),a[1]*(1-e[:,0])+b[1]*e[:,0]
def pos(t):
    if t<3.45: return hands(t,2.4)
    if t<4.65: return mix(hands(t),jar(t),(t-3.45)/1.2,t)
    if t<10.95: return jar(t)
    if t<12.1: return mix(jar(t),yarm(t),(t-10.95)/1.15,t)
    if t<20.0: return yarm(t)
    if t<21.1: return mix(yarm(t),brain(t),(t-20.0)/1.1,t)
    if t<24.6: return brain(t)
    if t<25.7: return mix(brain(t),hands(t-32),(t-24.6)/1.1,t)
    if t<28.75: return hands(t-32)
    if t<29.75: return mix(hands(t-32),warn(t),(t-28.75)/1.0,t,.8)
    if t<30.75: return warn(t)
    return mix(warn(t),hands(t-32),(t-30.75)/1.2,t,.8)
