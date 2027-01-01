import numpy as np
T=27.9; ss=lambda x:(lambda u:u*u*(3-2*u))(np.clip(x,0,1)); mj=lambda x:(lambda u:u**3*(10-15*u+6*u*u))(np.clip(x,0,1)); R_=np.random.default_rng(5)
d2=np.pi/180; LT,LH,LS,LU,LF=44.,43.,41.,28.,25.; YH,YS=9.,19.; HX=46.2
REST=dict(T=45.,H=180.,S=225.,U=220.,F=183.)
def q(t): return float(mj((t-10.25)/1.55)*(1-mj((t-19.0)/1.45)))
def ang(k): return dict(T=92-92*k,H=180+4*k,S=270-87*k,U=256-72*k,F=193-9*k)
u_=lambda a:np.array([np.cos(a*d2),np.sin(a*d2)])
def joints(A,hip): t=u_(A["T"]); f=np.array([-t[1],t[0]]); hip=np.array(hip,float); k=hip+LH*u_(A["H"]); an=k+LS*u_(A["S"]); sh=hip+LT*t-1.*f; el=sh+LU*u_(A["U"]); wr=el+LF*u_(A["F"]); return dict(hip=hip,knee=k,ank=an,sh=sh,el=el,wr=wr,t=t,f=f)
J0=joints(REST,(0,0))
FP=np.array([[4.9,-5.5],[4.3,-8.],[-17,-8.]])     # heel back, heel corner, toes relative to the ankle
def pose(k):
    A=ang(k); dS=(A["S"]-270)*d2; c,s=np.cos(dS),np.sin(dS); low=(FP[:,0]*s+FP[:,1]*c).min()
    zh=max(-low-LH*np.sin(A["H"]*d2)-LS*np.sin(A["S"]*d2),11.2); hx=HX-2*k; return A,joints(A,(hx,zh))
ORG=dict(T="hip",H="hip",S="knee",U="sh",F="el"); BN="THSUF"
def mats(k):      # per bone: rotation angle, rest origin, pose origin
    A,J=pose(k); return [((A[b]-REST[b])*d2,J0[ORG[b]],J[ORG[b]]) for b in BN],J,A
def lbs(v,W,k):
    M,_,_=mats(k); o=np.zeros_like(v); o[:,1]=v[:,1]
    for i,(a,r,p) in enumerate(M): c,s=np.cos(a),np.sin(a); x=v[:,0]-r[0]; z=v[:,2]-r[1]; o[:,0]+=W[:,i]*(x*c-z*s+p[0]); o[:,2]+=W[:,i]*(x*s+z*c+p[1])
    return o
def footT(k): A,J=pose(k); return (A["S"]-270)*d2,J["ank"]
def footpt(p,k,y0=0.):    # local foot point (ankle at 3.2,0,8) -> world
    a,an=footT(k); c,s=np.cos(a),np.sin(a); x=p[...,0]-3.2; z=p[...,2]-8.; return np.stack([x*c-z*s+an[0],p[...,1]+y0,x*s+z*c+an[1]],-1)
def headT(k): A,J=pose(k); return (A["T"]-90)*d2,J["hip"]+66*J["t"]+.0*J["f"]
def tap(t): return float(1-mj(t/.36)) if t<14 else float(mj((t-27.45)/.45))      # toes up at frame 0, slap at .36 s
# scent
N=2200; U=R_.random((N,7)); D=R_.normal(size=(N,3)); b0=U[:,0]*3.3
def scent(t):
    a=(t-b0)%3.3; s=a*(5.5+5*U[:,1]); w=.5+.14*s; src=np.stack([-15+10*U[:,2],-12.3+5.6*U[:,3],1.0+1.9*U[:,4]],1)
    p=src+np.stack([-.55*s+1.6*np.sin(s*.33+t*.8),-.15*s+1.3*np.cos(s*.29+t*.6),.72*s+.5*np.sin(s*.5-t)],1)+D*w[:,None]*.42
    on=ss((t-2.5-.9*U[:,5])/.5)*(1-ss((t-9.9)/.5)); r=(.045+.075*U[:,6]**2)*(1+.045*s)
    if t>22:
        on=ss((t-22.6)/.5)*(1-ss((t-26.4)/.6)); g=mj((t-23.9)/.7); r=r*1.9; x=p*1.; blow=g*(6+13*a)*(.55+.45*np.exp(-((p[:,2]-22)/18)**2)); x[:,0]=p[:,0]+blow*2.1; x[:,2]=p[:,2]*1.25+.05*blow*np.sin(U[:,5]*6.28); p=x
    return p,r*on*ss(a/.25)*(1-ss((a-2.5)/.8))
# mosquitoes: 12 malaria ones. 0-4 live at the foot, all join the body shots
NM=12; PHM=R_.random(NM)*6.28; SPD=R_.uniform(.8,1.25,NM); RM=R_.uniform(.75,1.2,NM)
LANDP=np.array([[-12.6,-10.6,3.2],[-3.5,-9.6,7.6],[-8.5,-8.2,5.0],[-10.,-11.3,3.9],[-6.3,-7.0,5.5]])
import os
if os.path.exists(os.path.dirname(os.path.abspath(__file__))+'/landp.npy'): LANDP=np.load(os.path.dirname(os.path.abspath(__file__))+'/landp.npy')
def orb(i,t,c,r,h): a=PHM[i]+t*1.5*SPD[i]*(1 if i%2 else -1); return np.array([c[0]+r[0]*RM[i]*np.cos(a),c[1]+r[1]*RM[i]*np.sin(a),c[2]+h*np.sin(a*1.7+i)+.35*h*np.sin(t*4.1*SPD[i]+i)])
def mland(i,t):    # 0..1 sitting
    if i>4: return 0.
    k=ss((t-(1.15+.17*i))/.3)*(1-ss((t-(5.5+.05*i))/.3)); z=ss((t-(27.1+.0*i))/.3) if i==0 else 0.; return float(max(k,z,(1-ss((t-.30)/.06)) if i in (0,1) else 0))
def mpos(i,t):
    near=orb(i,t,(-10,-13,11),(9,7,0),3.0); bu=np.exp(-((t-.62)/.26)**2); near=near+bu*np.array([-5+2*i,-3,5.+i]); sit=orb(i,t,(-3,-4,11),(27,30,0),6.); ly=orb(i,t,(40,-6,8.5),(92,40,0),4.5); cx=20+36*ss((t-14.6)/3.8); lw=mj((t-13.6-.05*i)/1.2); ly=ly*(1-lw)+orb(i,t,(cx,-27,8.0),(24,9,0),4.)*lw; tz=orb(i,t,(-12,-8,24),(14,9,0),9.)
    g=mj((t-24.05-.06*i)/1.0)*(1-ss((t-26.5)/.1)); tz=tz+g*np.array([55+6*i,(i%5-2)*7,10+5*np.sin(i*2.)])
    a=mj((t-5.6-.05*i)/1.1); b=mj((t-10.7-.04*i)/1.2); c=mj((t-21.4)/1.0); e=mj((t-26.35)/1.0); p=near*(1-a)+sit*a; p=p*(1-b)+ly*b; p=p*(1-c)+tz*c; p=p*(1-e)+near*e; k=mland(i,t)
    if k>0: p=p*(1-k)+(LANDP[i]+np.array([0,0,.9])+(tap(t)*np.array([1.,0,.36*(3-LANDP[i][0])]) ))*k
    return p
def msc(i,t): return float(np.interp(t,[0,5.6,6.9,10,11.5,18.8,21.5,22.6,26.3,27.5],[1.15,1.15,3.0,3.0,3.2,2.5,2.5,2.6,2.6,1.15]))*(1. if i<5 or 5.2<t<26.9 else 0.001)
def aland(t): return float(ss((t-21.55)/.35)*(1-ss((t-23.0)/.3)))
def apos(t,sit): 
    K=np.array([[18.2,-70,-70,150],[19.6,-20,-62,150],[20.5,8,-48,134],[21.1,26,-38,120],[21.6,*sit],[23.0,*sit],[23.6,10,-60,150],[24.6,-60,-90,190]]); p=np.array([np.interp(t,K[:,0],K[:,j]) for j in (1,2,3)]); return p+np.array([1.2*np.sin(t*5),.9*np.sin(t*4.1+1),1.1*np.sin(t*6.3+2)])*(1-aland(t))
def bitesit(t): return lambda d:ss((t-7.85-1.9*d)/.22)*(1-ss((t-10.15)/.3))
def bitely(t): return lambda d:ss((t-12.0-1.9*d)/.22)*(1-ss((t-18.8)/.35))
def bitehd(t): return lambda d:ss((t-21.15-1.3*d)/.22)*(1-ss((t-23.4)/.3))
