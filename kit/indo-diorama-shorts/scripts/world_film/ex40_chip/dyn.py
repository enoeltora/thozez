# video 40: every moving thing as a plain function of time. Q = blast point, F2 = far focus of the collector ellipse
import numpy as np, math
T=27.5; Q=np.array([0.,0.,1.2]); D=2.6; R0=.42; CC=4.; AA=6.2; BB=math.sqrt(AA*AA-CC*CC); F2=Q+np.array([2*CC,0,0])
def mj(u): u=min(1.,max(0.,u)); return u*u*u*(10-15*u+6*u*u)
def nmj(u): u=np.clip(u,0,1); return u**3*(10-15*u+6*u*u)
EV=[(.03,.95)]+[(h-.16,h) for h in (2.95,3.4,3.85,4.3)]+[(6.75,8.95)]+[(13.+.45*i-.16,13.+.45*i) for i in range(22)]; EV.append((T+.03,T+.95)); NE=len(EV); SLOW=5
KT=[-.6,0.]; KS=[-.75,-.45]
for k,(a,b) in enumerate(EV):
    if k==SLOW: KT+=[5.6,a]; KS+=[k*D-.80,k*D-.26]
    if k==NE-1: KT+=[T-.6,T]; KS+=[k*D-.75,k*D-.45]
    KT.append(b); KS.append(k*D)
KT=np.array(KT); KS=np.array(KS); _d=np.diff(KS)/np.diff(KT); _m=np.zeros(len(KT)); _m[0]=_d[0]; _m[-1]=_d[-1]
for i in range(1,len(KT)-1): _m[i]=0 if _d[i-1]*_d[i]<=0 else 2*_d[i-1]*_d[i]/(_d[i-1]+_d[i])
def fall(t):                                       # how far the stream of drops has fallen
    i=min(len(KT)-2,max(0,int(np.searchsorted(KT,t,side="right"))-1)); h=KT[i+1]-KT[i]; u=(t-KT[i])/h; return (2*u**3-3*u*u+1)*KS[i]+(u**3-2*u*u+u)*h*_m[i]+(-2*u**3+3*u*u)*KS[i+1]+(u**3-u*u)*h*_m[i+1]
def alive(t): return next((k for k,(a,b) in enumerate(EV) if t<b+.14),NE-1)
def last(t): return max([k for k,(a,b) in enumerate(EV) if t>=b] or [-1])
def g(k,u): return 0. if u<=0 else mj(u/(.14 if k!=SLOW else .30))*math.exp(-max(0,u-.14)*(.55 if k==SLOW else 1.7 if k==0 else 2.0))
def blast(t): return max([g(k,t-b) for k,(a,b) in enumerate(EV)]+[0.])
def grid(nu=64,nv=36):
    V=[(math.cos(math.pi*j/nv),math.sin(math.pi*j/nv)*math.cos(2*math.pi*i/nu),math.sin(math.pi*j/nv)*math.sin(2*math.pi*i/nu)) for j in range(nv+1) for i in range(nu)]
    F=[(j*nu+i,j*nu+(i+1)%nu,(j+1)*nu+(i+1)%nu,(j+1)*nu+i) for j in range(nv) for i in range(nu)]; return np.array(V),F
GV,GF=grid()
def drop(t):                                       # hero drop: ball -> pancake -> gone; returns vertices, e, r
    k=alive(t); a,b=EV[k]; z=k*D-fall(t); slow=k in (0,SLOW,NE-1); d=(.55 if slow else .10); u=t-a; p=mj(u/d)
    if u>0 and slow: p+=.10*math.exp(-2.6*u)*math.sin(8.5*u)*mj(u/.3)
    x,y,zz=GV.T; rad=np.sqrt(y*y+zz*zz); ph=np.arctan2(zz,y); gr=1.95+(.10*max(0,u-.4) if slow else 0)
    X=x*R0*(1+(.15-1)*p)*(1+p*1.5*rad**7); sp=(1+(gr-1)*p)*(1+p*rad**3*(.035*np.sin(7*ph+.6)+.022*np.sin(12*ph-1.1*u)+.015*np.sin(19*ph)))
    X+=p*.018*np.sin(rad*17-max(0,u)*7)*math.exp(-max(0,u)*.35)*np.sign(x); X+=p*.10*(1-rad**2)                       # the pulse pushes the middle forward
    w=1+.035*math.sin(6.5*t)*(1-min(1,abs(p))); k2=1-mj((t-b)/.12); V=np.stack([X*k2,y*R0*sp*k2/w,zz*R0*sp*k2*w+z],1)
    heat=(math.exp(-(max(0,u)/.5))*mj(u/.08) if u>0 else 0); e=.004+1.6*heat*np.clip(-x+.25,0,1)*np.exp(-(rad/.6)**2)+.25*mj((t-b+.12)/.12)+.05*max(0,p)*np.exp(-(rad/.5)**2); return V+Q,e*np.ones(len(x)),np.ones(len(x))*.9
def others(t):                                     # heights of the drops still above
    k=alive(t); return [Q[2]+(k+i)*D-fall(t) for i in (1,2)]
def beam(t):                                       # laser: length 0-1, strength
    L=S=0.
    for k,(a,b) in enumerate(EV):
        sl=k in (0,SLOW,NE-1)
        for h,s,w in ((a,.55,.42 if sl else .07),(b,1.,.34 if sl else .12)):
            u=t-h; pre=.16 if sl else .06
            if -pre<=u<w: q=s*(1-mj((u-.35*w)/(.65*w))); L,S=max(L,mj((u+pre)/pre)),max(S,q)
    return L,S
_r=np.random.default_rng(5); NP=900; _z=_r.uniform(-1,1,NP); _a=_r.uniform(0,2*np.pi,NP); DIR=np.stack([_z,np.sqrt(1-_z*_z)*np.cos(_a),np.sqrt(1-_z*_z)*np.sin(_a)],1); SPD=_r.uniform(.35,1.,NP)**.7*2.9; SZ=_r.uniform(.006,.019,NP)*(1+1.0*(_r.random(NP)>.93)); GRP=np.arange(NP)%2; HOT=_r.uniform(.25,1,NP)
def sparks(t,ico):
    V=np.zeros((NP,len(ico),3)); E=np.zeros(NP)
    for gp in (0,1):
        k=max([j for j,(a,b) in enumerate(EV) if t>=b and j%2==gp] or [-1])
        if k<0: V[GRP==gp]=Q; continue
        u=t-EV[k][1]; sl=k==SLOW; life=3.6 if sl else 1.0; q=(1-np.exp(-u*(1.1 if sl else 3.)))/1.; m=GRP==gp; f=max(0,1-u/life)
        P=DIR[m]*(SPD[m]*q)[:,None]; P[:,2]-=.10*u*u*(.3 if sl else 1); s=SZ[m]*min(1,f*1.8)*(u>0)+2e-4; V[m]=Q+P[:,None]+ico[None]*s[:,None,None]; E[m]=(1.2+4*HOT[m])*f
    return V.reshape(-1,3),np.repeat(E,len(ico)),np.repeat(HOT,len(ico))
# ---- light: blast -> collector -> focus (all paths have the same length 2a), then mirrors to the wafer
def ell(r): return Q[0]+CC-AA*math.sqrt(1-(r/BB)**2)
def tubes(P,R):
    d=np.gradient(P,axis=1); d/=np.linalg.norm(d,axis=-1,keepdims=True)+1e-9; up=np.zeros_like(d); up[...,1]=1.; up[...,0]=.05; a=np.cross(d,up); a/=np.linalg.norm(a,axis=-1,keepdims=True)+1e-9; b=np.cross(d,a); R=R[...,None]; return np.stack([P+a*R,P+b*R,P-a*R,P-b*R],2)
def tfaces(n,k): return [((i*k+j)*4+q,(i*k+j)*4+(q+1)%4,(i*k+j)*4+4+(q+1)%4,(i*k+j)*4+4+q) for i in range(n) for j in range(k-1) for q in range(4)]
RY=[]
for r,n in ((.75,8),(1.4,14),(2.05,20),(2.65,26)):
    for i in range(n): q=2*math.pi*(i+.5*(n%3))/n; m=np.array([ell(r),Q[1]+r*math.cos(q),Q[2]+r*math.sin(q)]); RY.append(np.concatenate([np.linspace(Q,m,14),np.linspace(m,F2,34)[1:]]))
RY=np.array(RY); RL=np.concatenate([np.zeros((len(RY),1)),np.cumsum(np.linalg.norm(np.diff(RY,axis=1),axis=2),1)],1); RT=tubes(RY,np.full(RY.shape[:2],.0075)); LEN=2*AA
def lit(t):                                        # 0-1 fades for the two times the light is explained
    return mj((t-12.5)/.3)*(1-mj((t-17.0)/.5))+mj((t-21.3)/.5)*(1-mj((t-23.5)/.5))
def rays(t):
    f=(t-12.75)/1.75*LEN if t<20 else 99.; L=RL; on=nmj((f-L)/.8); e=lit(t)*on*(.30+.9*np.exp(-(((L-t*4.2)%2.1-1.)/.28)**2))+lit(t)*3.*np.exp(-((L-f)/.45)**2); s=np.clip(e*3,0,1); V=RY[:,:,None]+(RT-RY[:,:,None])*s[:,:,None,None]
    return V.reshape(-1,3),np.repeat(e.reshape(-1),4),np.zeros(e.size*4)
W=np.array([10.,0,-3.2]); BP=np.array([F2,(11.5,0,2.4),(8.8,0,4.1),(11.6,0,1.0),(8.8,0,-.4),W])
def poly(P,st=.12):
    o=[P[0]]
    for a,b in zip(P,P[1:]): n=int(np.linalg.norm(b-a)/st)+1; o+=[a+(b-a)*(i+1)/n for i in range(n)]
    return np.array(o)
BL=poly(BP); BS=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(BL,axis=0),axis=1))]); BLEN=BS[-1]; HITS=[float(BS[np.argmin(np.linalg.norm(BL-p,axis=1))]) for p in BP]
def front(t): return mj((t-14.45)/2.0)*BLEN*1.02 if t<20 else 99.
NS=12
def light(t):
    d=np.gradient(BL,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; y=np.array([0,1.,0]); c=np.cross(d,y); a=np.arange(NS)*2*np.pi/NS; f=front(t); on=nmj((f-BS)/.25)*(1-mj((t-18.45)/.4)); r=(.060+.016*np.sin(BS*5-t*13))*on+1e-5
    V=BL[:,None]+(np.cos(a)[None,:,None]*y+np.sin(a)[None,:,None]*c[:,None])*r[:,None,None]; e=on*(1.5+1.3*np.exp(-(((BS-t*7)%2.4-1.2)/.3)**2)); return V.reshape(-1,3),np.repeat(e,NS),np.zeros(len(BS)*NS)
# ---- wafer: the stage moves, the light stays; dies are drawn one by one
PX,PY=.46,.54; DIES=[(i,j) for j in range(-4,5) for i in range(-4,5) if (abs(i*PX)+PX/2)**2+(abs(j*PY)+PY/2)**2<2.02**2]; SEQ=[(i,-j) for j,row in ((0,1),(1,-1)) for i in ([-3,-2,-1,0,1,2,3] if row>0 else [3,2,1,0,-1,-2,-3])]; TE=16.35; DT=.30
def stage(t):
    x=(t-TE)/DT; k=int(math.floor(x)); u=mj((x-k)/.72) if 0<=k<len(SEQ) else 1.; k=min(max(k,0),len(SEQ)-1); a=np.array(SEQ[max(0,k-1)],float); b=np.array(SEQ[k],float); p=a+(b-a)*u; return -p[0]*PX,-p[1]*PY
NR=8
def dies(t):                                       # r = printed 0-1, e = fresh glow; vertices keep their order: die, row, side
    E=[];RR=[]
    for d in DIES:
        k=SEQ.index(d) if d in SEQ else (-99 if d[1]>0 else 999); u=(t-TE-k*DT-.17)/.13
        for q in range(NR+1): v=q/NR; f=u*1.2-.1; pr=float(np.clip((f-v)/.12,0,1)) if k>-90 else 1.; age=(u-1)*.13; RR+=[pr]*2; E+=[(2.2*math.exp(-((v-f)/.14)**2) if 0<=u<=1.2 else 0)+pr*(1.1*math.exp(-max(0,age)/.45) if k>-90 else 0)]*2
    return np.array(E),np.array(RR)
# ---- comparison: long wave = coarse lines, short wave = fine lines
SL=np.array([10.,-5.3,-4.2]); X1=[SL[0]-.69+(i-1)*.40 for i in range(3)]; X2=[SL[0]+.69+(i-6.5)*.086 for i in range(14)]; Y0,Y1=SL[1]-1.15,SL[1]+1.15; HW=2.3
def sweep(t): return Y0+(Y1-Y0)*mj((t-18.75)/2.3)
def waves(t):
    o=[];E=[]
    for X,am,lm,r,n,k in ((X1,.155,.80,.030,70,3),(X2,.026,.16,.0085,190,14)):
        z=np.linspace(0,1,n); f=mj((t-18.05)/.6)*(1-mj((t-21.0)/.35)); q=np.array(X)[:,None]; P=np.stack([q+am*np.sin(2*np.pi*(z*HW/lm+t*1.5)+0*q)*np.clip(z*6+.25,0,1),np.full((k,n),sweep(t)),np.broadcast_to(SL[2]+.02+z*HW,(k,n))],-1)
        v=np.clip((f*1.15-(1-z))/.12,0,1); V=tubes(P,np.broadcast_to(r*v*(1-.7*z**3),(k,n))+1e-6); o.append(V.reshape(-1,3)); E.append(np.repeat(np.broadcast_to((1.5*(1-z**2)+.15)*f,(k,n)).reshape(-1),4))
    e=np.concatenate(E); return np.concatenate(o),e,np.zeros(len(e))
