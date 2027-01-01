import numpy as np, dyn as D
from skimage.measure import marching_cubes
from scipy.ndimage import gaussian_filter
h=.75; X,Yy,Z=[np.arange(a,b,h,dtype=np.float32) for a,b in ((-85,62),(-34,34),(-42,62))]; G=np.stack(np.meshgrid(X,Yy,Z,indexing="ij"),-1); G[...,1]=np.abs(G[...,1]); J=D.J0
def smin(a,b,k): q=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-q)+a*q-k*q*(1-q)
def cap(a,b,ra,rb): a,b=np.array(a,np.float32),np.array(b,np.float32); ab=b-a; u=np.clip(((G-a)@ab)/(ab@ab),0,1); d=G-(a+u[...,None]*ab); return np.sqrt((d*d).sum(-1))-(ra+(rb-ra)*u)
t,f=J["t"],J["f"]
def TL(p): q=J["hip"]+p[2]*t+p[0]*f; return (q[0],p[1],q[1])
LF_=(G[...,0]-J["hip"][0])*f[0]+(G[...,2]-J["hip"][1])*f[1]; LU_=(G[...,0]-J["hip"][0])*t[0]+(G[...,2]-J["hip"][1])*t[1]
def ell(c,r): q=np.stack([(LF_-c[0])/r[0],(G[...,1]-c[1])/r[1],(LU_-c[2])/r[2]],-1); n=np.sqrt((q*q).sum(-1))+1e-6; return (n-1)*n/(np.sqrt(((q/np.array(r,np.float32))**2).sum(-1))+1e-6)
tor=ell((-.3,0,3),(10.2,15.5,11)); tor=smin(tor,ell((-.3,0,18),(9.4,13.6,15)),6); tor=smin(tor,ell((-.2,0,34),(10.8,15.8,15)),6); tor=smin(tor,cap(TL((-1,5,47)),TL((-1,17.5,43.5)),6.2,6.0),5); tor=smin(tor,cap(TL((-2,0,44)),TL((-2.5,0,50)),8.5,6.9),4); tor=smin(tor,ell((-3.5,7,-1),(8.,8.5,9)),4)
k2=lambda p,y:(p[0],y,p[1])
th=cap(k2(J["hip"],D.YH),k2(J["knee"],D.YH),8.6,5.9); S=J["ank"]-J["knee"]; L=D.LS; sh=smin(cap(k2(J["knee"]+[0,.3],D.YH),k2(J["knee"]+S*.9,D.YH),5.5,3.55),cap(k2(J["knee"]+S*.17+np.array([.75,-.75])*1.5,D.YH),k2(J["knee"]+S*.48+np.array([.75,-.75])*1.2,D.YH),4.6,3.7),3)
kn=cap(k2(J["knee"]+[-1.2,1.6],D.YH),k2(J["knee"]+[-2.2,-.6],D.YH),4.3,3.9); sh=smin(sh,kn,2.5)
U_=J["el"]-J["sh"]; F_=J["wr"]-J["el"]; ye,yw=D.YS+3.5,D.YS-1.5
up=smin(cap(k2(J["sh"],D.YS),k2(J["el"],ye),5.3,3.9),cap(k2(J["sh"]+U_*.35+np.array([-.6,.6]),D.YS+1.2),k2(J["sh"]+U_*.7+np.array([-.6,.6]),D.YS+2.4),4.7,4.0),2); fo=cap(k2(J["el"],ye),k2(J["wr"],yw),4.1,2.6)
fd=F_/D.LF; W_=J["wr"]; nn=np.array([fd[1],-fd[0]]); nn=nn if nn[1]<0 else -nn     # palm side = down
def hp(s,y,n): q=W_+fd*s+nn*n; return (q[0],yw+y,q[1])
ha=smin(cap(hp(1.5,-.9,0),hp(7.5,-2.3,.3),1.9,1.7),cap(hp(1.5,.9,0),hp(7.5,2.0,.3),1.9,1.6),1.6)
for y,l in ((-3.0,15.6),(-1.0,16.8),(1.0,16.2),(2.8,14.4)): m=(7.5+l)/2+.5; ha=smin(ha,np.minimum(cap(hp(7,y*.85,.2),hp(m,y,.5),1.0,.9),cap(hp(m,y,.5),hp(l,y*1.03,1.9),.9,.72)),.7)
ha=smin(ha,cap(hp(2.,-2.2,.6),hp(6.5,-5.2,1.6),1.25,.95),1.2)
# cloth: tee on torso and half the upper arm, shorts to 60% of the thigh
ua=((G[...,0]-J["sh"][0])*U_[0]+(G[...,2]-J["sh"][1])*U_[1])/D.LU; ta=-(G[...,0]-J["hip"][0])
st=lambda x:np.clip(x/.9+.5,0,1)
fold=.28*np.sin(LU_*.42+LF_*.5+1.7*np.sin(G[...,1]*.27))+.2*np.sin(LU_*.9-G[...,1]*.35)
arm=smin(smin(up-.9*st(15-ua),fo,2.0),ha,1.4); leg=smin(th-(1.3+.03*ta+.2*np.sin(G[...,1]*1.1+ta*.25))*st(27-ta),sh,2.2); tr=tor-.5-fold*.8
body=smin(tr,leg,2.5); d=smin(body,arm,1.0); nearsh=ua<9; d=np.where(nearsh,smin(body,arm,3.5),d)
Gt=(LU_>50.5); d=np.maximum(d,LU_-51.2)
d=gaussian_filter(d,.7); v,fc,_,_=marching_cubes(d,0,spacing=(h,)*3); ix=np.round(v/h).astype(int); ix=np.minimum(ix,np.array(d.shape)-1); s=lambda a:a[ix[:,0],ix[:,1],ix[:,2]]
v=v+np.array([X[0],Yy[0],Z[0]])
Da,Db=s(arm),s(body); isarm=Da<Db; dT,dH,dS,dU,dF=s(tor),s(th),s(sh),s(up),s(np.minimum(fo,ha)); K=3.2; e=lambda x:np.exp(-np.maximum(x,0)/K)
w=np.stack([e(dT),e(dH),e(dS),e(dU),e(dF)],1); au=s(ua); w[isarm,1]=0; w[isarm,2]=0; w[:,0]*=np.where(isarm,1-D.ss((au-2)/7),1); w[~isarm,4]=0; w[~isarm,3]*=(1-D.ss((au[~isarm]-2)/7))*(s(dU*0+0 if 0 else up)[~isarm]<4)
w/=w.sum(1)[:,None]+1e-9; E=np.concatenate([fc[:,[0,1]],fc[:,[1,2]],fc[:,[2,0]]]); c=np.bincount(E[:,0],minlength=len(v))[:,None]
for _ in range(10): w=.5*w+.5*np.stack([np.bincount(E[:,0],weights=w[E[:,1],i],minlength=len(v)) for i in range(5)],1)/np.maximum(c,1)
w/=w.sum(1)[:,None]; tee=np.where(isarm,au<16.3,True)&(s(LU_)>-1+0*au)&~((~isarm)&(s(ta)>6)&(s(LU_)<12)); sho=(~isarm)&(~tee)&(s(ta)<27)
u=s(LU_); cl=np.where(tee&(isarm|(u>3)),1.,np.where((~isarm)&(s(ta)<28.5),2.,0.)); 
fcl=np.median(cl[fc],1); hx0=J["hip"]
inc=lambda c:np.isin(np.arange(len(v)),fc[fcl==c].ravel()); i0,i1,i2=inc(0),inc(1),inc(2)
m=i2&i0&(s(ta)>20); v[m,0]=hx0[0]-28.5
m=i1&i0&isarm; U1=U_/np.linalg.norm(U_); al=(v[m][:,[0,2]]-J["sh"])@U1; dl=(16.3-al)[:,None]*U1; v[m,0]+=dl[:,0]; v[m,2]+=dl[:,1]
m=i1&i2; al=(v[m][:,[0,2]]-hx0)@t; dl=(3.0-al)[:,None]*t; v[m,0]+=dl[:,0]; v[m,2]+=dl[:,1]
np.savez("body.npz",v=v.astype(np.float32),f=fc,w=w.astype(np.float32),cl=cl.astype(np.float32)); print("body",v.shape,v.min(0),v.max(0))
for k in (0,.5,1): A,Jp=D.pose(k); print(k,{a:np.round(b,1).tolist() for a,b in Jp.items()}, D.lbs(v,w,k).min(0).round(1),D.lbs(v,w,k).max(0).round(1))
