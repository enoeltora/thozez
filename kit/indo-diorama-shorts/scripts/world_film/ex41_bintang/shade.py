# Matamu part 4: everything that moves as a function of time (local eye axes: z = front, y = up, x = towards the camera in the section)
import numpy as np
T=27.9; FPS=30; Z0=1.75; EC=np.array([.18,0,Z0])
def mj(u): u=np.clip(u,0,1); return u*u*u*(10-15*u+6*u*u)
def pitch(t): return 0.
A60=np.radians(60); PN=np.array([0,np.sin(A60),np.cos(A60)])            # where the finger presses: 60 deg above the front
P0,P1=11.75,19.45
def press(t):
    p=mj((t-P0)/.85)*(1-mj((t-P1)/.8)); w=mj((t-12.5)/.5)*(1-mj((t-18.9)/.5)); return p*(1-.16*w*(1-np.cos(2*np.pi*1.35*(t-12.5))))
def dentv(p,n,D=.40,sg=.46):                                              # displacement at full press
    r=np.linalg.norm(p,axis=1); c=np.clip((p@n)/(r+1e-9),-1,1); a=np.arccos(c); w=np.exp(-(a/sg)**2)*np.clip(r/1.45,0,1)**2; return -D*w[:,None]*n
def lids(t): return mj((t-5.25)/.75)-mj((t-10.35)/.6)                     # 0 closed, 1 open (section)
# ---- cells
rg=np.random.default_rng(5); ND=np.array([-.10,-.42,-1.]); ND/=np.linalg.norm(ND)
th=np.radians(np.arange(-113,113.1,2.75)); th=th[np.abs(th+np.radians(22.8))>.14]
ROW=np.stack([np.full(len(th),.012),np.sin(th),-np.cos(th)],1); ROW/=np.linalg.norm(ROW,axis=1)[:,None]
H=[]
for i in range(2600):
    z=1-2*(i+.5)/2600; ph=i*2.399963; s=np.sqrt(1-z*z); v=np.array([s*np.cos(ph),s*np.sin(ph),z])
    if v[0]<-.05 and v[2]<.42 and v@ND<.985: H.append(v)
H=np.array(H); U=np.concatenate([ROW,H]); NR=len(ROW); NC=len(U)
def light(t): return mj((t-6.55)/.6)*(1-mj((t-10.25)/.4))
def sense(t): return mj((t-12.35)/.6)*(1-mj((t-19.6)/.7))*(.55+.45*press(t))
AB=np.arccos(np.clip(-U[:,2],-1,1)); AP=np.arccos(np.clip(U@PN,-1,1)); JT=rg.uniform(0,6.28,NC)
def act(t):                                                               # brightness and redness of each cell
    tw=.78+.22*np.sin(5.2*t+JT); a=light(t)*mj((np.radians(50)-AB)/.12)*tw
    q=(t-4.05)/1.35; w=.8*np.exp(-((AB/2.0-q*1.35+.1)/.13)**2)*(0<q<1)     # one soft wave when the voice names them
    b=sense(t)*np.exp(-(np.maximum(0,AP-.35)/.55)**2)*tw; e=np.maximum(np.maximum(a,1.6*b),w); return np.maximum(e,.04),(b>np.maximum(a,w)).astype(float)
def cellpos(base,own,t): return base+press(t)*dentv(base,PN) if press(t)>1e-4 else base
# ---- nerve and pulses (world axes)
def W(p): p=np.atleast_2d(p); return EC+np.stack([-p[:,2],-p[:,0],p[:,1]],1)
q0=W(ND*1.40)[0]; q1=W(ND*2.6)[0]; NK=[q0,q1,np.array([3.55,.35,.98]),np.array([4.35,.45,1.55]),np.array([4.95,.5,2.05]),np.array([5.7,.45,2.45])]
def cr(P,n=30):
    P=[2*P[0]-P[1]]+list(P)+[2*P[-1]-P[-2]]; o=[]
    for i in range(1,len(P)-2):
        for u in np.linspace(0,1,n,endpoint=False): a,b,c,d=P[i-1:i+3]; o.append(.5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3))
    return np.array(o+[P[-2]])
NV=cr(NK); s_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(NV,axis=0),axis=1))]; LEN=s_[-1]
def nerve(s): return np.stack([np.interp(s,s_,NV[:,i]) for i in range(3)],1)
NB=300; gL=np.where(AB<.80)[0]; gP=np.where((AP<1.0)&(U[:,2]<.4))[0]; src=np.r_[rg.choice(gL,NB//2),rg.choice(gP,NB//2)]; RD=np.r_[np.zeros(NB//2),np.ones(NB//2)]
phs=rg.uniform(0,1,NB); ang=rg.uniform(0,6.28,NB); DUR=1.75; S0=U[src]; OM=np.arccos(np.clip(S0@ND,-1,1))
def beads(t):                                                             # world positions, radius, redness
    x=(t/DUR+phs)%1.; t0=t-x*DUR; on=np.where(RD>0,[sense(a) for a in t0],[light(a) for a in t0]); D=OM*1.29+LEN; d=x*D; e=d<OM*1.29; k=np.clip(d/(OM*1.29+1e-9),0,1)
    u=(np.sin((1-k)*OM)/np.sin(OM))[:,None]*S0+(np.sin(k*OM)/np.sin(OM))[:,None]*ND; u=u*1.27; u[:,0]=np.minimum(u[:,0]+.10,.05); u=u+press(t)*dentv(u,PN); a=W(u); n=nerve(np.clip(d-OM*1.29,0,LEN)); r=.13*mj((d-OM*1.29)/.5)
    b=n+np.stack([np.zeros(NB),-.20-.03*np.sin(ang),r*np.cos(ang)],1); p=np.where(e[:,None],a,b); fade=mj(x/.06)*(1-mj((x-.93)/.07)); return p,.036*on*fade*(1+.25*np.sin(ang)),RD
