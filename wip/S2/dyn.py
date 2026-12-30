# video 42: motorbike engine. phase p in units of pi (one full cycle = 4): 0-1 intake, 1-2 compression, 2-3 power, 3-4 exhaust
import numpy as np, math
class PchipInterpolator:                           # monotone cubic (Blender's python has no scipy)
    def __init__(s,x,y):
        s.x=np.array(x,float); y=np.array(y,float); s.one=y.ndim==1; s.y=y=y[:,None] if s.one else y; h=np.diff(s.x)[:,None]; d=np.diff(y,axis=0)/h; m=np.zeros_like(y); m[0]=d[0]; m[-1]=d[-1]; w1=2*h[1:]+h[:-1]; w2=h[1:]+2*h[:-1]; ok=d[:-1]*d[1:]>0
        with np.errstate(all="ignore"): v=(w1+w2)/(w1/d[:-1]+w2/d[1:])
        m[1:-1]=np.where(ok,v,0); s.m=m
    def __call__(s,q):
        q=np.asarray(q,float); i=np.clip(np.searchsorted(s.x,q,side="right")-1,0,len(s.x)-2); h=s.x[i+1]-s.x[i]; u=((q-s.x[i])/h)[...,None]; h=h[...,None]; r=(2*u**3-3*u*u+1)*s.y[i]+(u**3-2*u*u+u)*h*s.m[i]+(3*u*u-2*u**3)*s.y[i+1]+(u**3-u*u)*h*s.m[i+1]; return r[...,0] if s.one else r
T=28.9; CR,RL=.62,2.40; pi=math.pi
def mj(u): u=min(1.,max(0.,u)); return u*u*u*(10-15*u+6*u*u)
def nmj(u): u=np.clip(u,0,1); return u**3*(10-15*u+6*u*u)
K=[(-.4,.10),(0,2.18),(1.3,8.55),(2.6,15.0),(3.5,18.6),(4.2,19.6),(4.95,20.0),(7.6,21.0),(8.0,21.05),(11.0,21.93),(12.3,21.97),(12.72,22.0),(13.15,22.10),(13.95,22.24),(15.3,22.62),(16.9,23.02),(17.7,23.12),(19.3,23.70),(20.3,24.0),(21.0,24.5),(22.0,28.0),(23.3,34.4),(28.5,60.10),(T,62.18),(T+.4,64.26)]
_p=PchipInterpolator(*zip(*K)); ph=lambda t: float(_p(t))
def crown(p): a=(p%2)*pi; return CR*math.cos(a)+math.sqrt(RL*RL-(CR*math.sin(a))**2)+.52
ZT,ZB=crown(0),crown(1); ROOF=lambda r: 3.655+.31*np.sqrt(np.clip(1-((np.maximum(r,.13)-.13)/.67)**2,0,1))
def lift(p,kind):                                  # valve lift 0-1
    p=p%4; c,w={"in":(.52,1.24),"ex":(3.47,1.24)}[kind]; d=(p-c+2)%4-2; u=abs(d)/(w/2); return 0. if u>=1 else (1-mj(u))
# paths (x, z) from the valve seat outwards
def smooth(P,n=26,sp=.06):
    P=np.array(P,float); d=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]); f=PchipInterpolator(d,P); q=f(np.linspace(0,d[-1],1200)); k=np.hanning(61); k/=k.sum(); q=np.stack([np.convolve(np.pad(q[:,i],30,"reflect",reflect_type="odd"),k,"valid") for i in (0,1)],1); d=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]); m=int(d[-1]/sp)+1; s=np.linspace(0,d[-1],m); return np.stack([np.interp(s,d,q[:,i]) for i in (0,1)],1),s
PORT=[(.40,3.86),(.45,4.02),(.60,4.15),(1.0,4.19),(1.45,4.19)]
IN,SI=smooth([(-x,z) for x,z in PORT]+[(-2.1,4.30),(-3.0,4.62),(-3.5,4.80)])
EX,SE=smooth(PORT+[(1.85,4.14),(2.25,3.85),(2.45,3.3),(2.5,2.4),(2.48,1.0),(2.35,-.4),(1.95,-1.45),(1.1,-1.92),(0,-2.0),(-2.0,-2.0),(-4.9,-2.0)])
LI,LE=SI[-1],SE[-1]
def along(P,S,s,over):                             # point and in-plane normal at distance s (extrapolates past the end)
    d=np.gradient(P,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; q=np.clip(s,0,S[-1]); x=np.stack([np.interp(q,S,P[:,i]) for i in (0,1)],-1); g=np.stack([np.interp(q,S,d[:,i]) for i in (0,1)],-1); x=x+g*np.maximum(0,s-S[-1])[:,None]*over; return x,np.stack([-g[:,1],g[:,0]],-1)
_r=np.random.default_rng(4); N=760; G=3
U=_r.random((G,N)); RA=.75*np.sqrt(_r.random((G,N))); AN=_r.random((G,N))*2*pi; ZN=_r.random((G,N)); RO=np.sqrt(_r.random((G,N))); PA=_r.random((G,N))*2*pi; FUEL=_r.random((G,N))<.22; SZ=_r.uniform(.011,.021,(G,N)); HOT=_r.uniform(.3,1,(G,N)); W_=_r.random((G,N))
def cyl(g,p):                                      # position inside the cylinder at phase p
    a=AN[g]+.10*p*(1+.5*np.sin(7*U[g])); r=RA[g]; c=crown(p); x,y=r*np.cos(a),r*np.sin(a); return np.stack([x,y,c+.035+ZN[g]*(ROOF(r)-c-.06)],1)
def gas(t,ico):
    p=ph(t); V=[];E=[];R=[]
    for g in range(G):
        c=math.floor((p+4)/4); c-= (c-g)%G; f=p-4*c                        # this group's own phase, -4 .. 8
        vf=(ZT-crown(min(max(f,0),1)))/(ZT-ZB) if f<1 else 1.; m=vf+.25*mj((f-1)/.35); u=U[g]; C=cyl(g,min(max(f,.0),4.))
        s=(u-m)*LI*1.02; q,n=along(IN,SI,np.maximum(s,0),1); rr=.135*RO[g]; pin=np.stack([q[:,0]+n[:,0]*rr*np.cos(PA[g]),rr*np.sin(PA[g]),q[:,1]+n[:,1]*rr*np.cos(PA[g])],1)
        e=np.clip((m-u)/.24,0,1); k=nmj(e*.5+.0)*2; k=np.clip(k,0,1)[:,None]; side=np.where(np.cos(PA[g])>0,1,-1); mid=np.stack([-.42+.33*side,.30*np.sin(PA[g]),np.full(N,3.80)],1); mid[:,2]=np.minimum(mid[:,2],np.maximum(crown(f if f>0 else 0)+.12,3.62)+.1)
        P=(1-k)**2*pin+2*k*(1-k)*mid+k*k*C
        x=1.32*(.35*mj((f-2.93)/.22)+.65*(mj((f-2.95)/1.05))) if f<6 else 1.32+1.32*(.35*mj((f-6.93)/.22)+.65*mj((f-6.95)/1.05))
        w=np.clip(.75*(np.hypot(C[:,0]-.42,C[:,2]-3.9)/1.9)+.25*W_[g],0,1); o=np.clip((x-w)/.22,0,1); so=np.maximum(0,(x-w-.22))*LE*1.02
        q,n=along(EX,SE,so,1); wide=1+1.9*nmj((so-LE)/3.); big=1+1.6*nmj((so-(LE-3.2))/.4)*(so<LE-.35); rr=.150*RO[g]*wide*big; pex=np.stack([q[:,0]+n[:,0]*rr*np.cos(PA[g]),rr*np.sin(PA[g]),q[:,1]+n[:,1]*rr*np.cos(PA[g])],1); k=nmj(o)[:,None]; side=np.where(np.sin(5*u)>0,1,-1); mid=np.stack([.42+.30*side,.25*np.sin(PA[g]),np.full(N,3.78)],1); mid[:,2]=np.maximum(mid[:,2],crown(min(max(f,0),4))+.06)
        P=np.where((o>0)[:,None],(1-k)**2*C+2*k*(1-k)*mid+k*k*pex,P)
        d=np.linalg.norm(P-np.array([0,0,3.88]),axis=1); fr=(f-2.0)*9. if f<3 else 9.; b=np.clip((fr-d)/.12,0,1) if f>2 else np.zeros(N); cool=mj((f-2.1)/.9)
        cold=.42+.5*mj((f-1.1)/.9)
        e_=cold*(1-b)*(1+.5*FUEL[g])+b*(3.4-2.1*cool)*(.5+.6*HOT[g]); r_=np.where(FUEL[g],.40,.0)*(1-b)+b*(.50+.28*cool+.12*HOT[g])
        pipe=np.clip(so/LE,0,1.4); e_=e_*(1-.45*np.clip(pipe,0,1)); r_=np.minimum(1,r_+.2*pipe); fade=1-nmj((so-LE)/3.4)
        dead=(f<-3.9) | (so>LE+3.4); sz=SZ[g]*(1+.5*np.clip(b,0,1))*fade*(1-dead)*(1-nmj((s-LI+.5)/.5))+1e-5
        V.append((P[:,None]+ico[None]*sz[:,None,None]).reshape(-1,3)); E.append(np.repeat(e_*fade,len(ico))); R.append(np.repeat(r_,len(ico)))
    return np.concatenate(V),np.concatenate(E),np.concatenate(R)
def flame(t):
    f=ph(t)%4; return (mj((f-2.0)/.10)*math.exp(-max(0,f-2.10)*1.9) if 2<f<3.3 else 0.)
def fires(): return [t/300 for t in range(0,int(T*300)) if ph(t/300)%4>=2 and ph((t-1)/300)%4<2]
def puffs(): return [t/300 for t in range(0,int(T*300)) if ph(t/300)%4>=3.12 and ph((t-1)/300)%4<3.12]
# chain around two sprockets (viewed from the front, turning clockwise)
A=np.array([0.,0.]); B=np.array([-6.1,-.25]); R1,R2=.72,1.45; YC=1.16
def belt():
    d=B-A; L=np.linalg.norm(d); al=math.atan2(d[1],d[0]); be=math.acos((R1-R2)/L); arc=lambda c,r,a0,a1:[c+r*np.array([math.cos(a),math.sin(a)]) for a in np.linspace(a0,a1,60)]
    P=arc(A,R1,al-be+2*pi if False else al-be,al+be-2*pi)+arc(B,R2,al+be,al-be); P=np.array(P+[P[0]]); return P,np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))])
BP,BS=belt(); NL=int(round(BS[-1]/.17)); PT_=BS[-1]/NL
def chain(t):
    s0=np.arange(NL)*PT_+ph(t)*pi*R1; a=s0%BS[-1]; b=(s0+PT_)%BS[-1]; g=lambda s: np.stack([np.interp(s,BS,BP[:,i]) for i in (0,1)],1); a,b=g(a),g(b); c=(a+b)/2; d=b-a; d/=np.linalg.norm(d,axis=1)[:,None]; n=np.stack([-d[:,1],d[:,0]],1)
    o=[]; an=np.arange(10)*2*pi/10; X=np.where(np.cos(an)>0,.085,-.085)+.062*np.cos(an); Z=.062*np.sin(an); X[[2,3,7,8]]*=1.
    alt=np.where(np.arange(NL)%2==0,.075,.052)
    for sg in (-1,1):
        for th in (0,.018):
            q=c[:,None]+d[:,None]*X[None,:,None]+n[:,None]*Z[None,:,None]; o.append(np.stack([q[...,0],np.broadcast_to((YC+sg*(alt+th))[:,None],q.shape[:2]),q[...,1]],-1))
    for y in (-.05,.05): q=a[:,None]+.05*np.stack([np.cos(an),np.sin(an)],1)[None]; o.append(np.stack([q[...,0],np.full(q.shape[:2],YC+y),q[...,1]],-1))
    return np.stack(o,1).reshape(-1,3)              # link, loop(6), 10
def cfaces():
    F=[]
    for l in range(NL):
        for h in (0,2,4):
            a=(l*6+h)*10; b=a+10; F+=[tuple(range(a,a+10)),tuple(range(b+9,b-1,-1))]+[(a+i,b+i,b+(i+1)%10,a+(i+1)%10) for i in range(10)]
    return F
if __name__=="__main__": print("fires",[round(x,2) for x in fires()]); print("puffs",[round(x,2) for x in puffs()]); print(LI,LE,NL,ZT,ZB)
