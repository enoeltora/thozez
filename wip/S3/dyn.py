# video 43: clocks in phones. everything that moves is a function of time
import numpy as np, math
T=28.5; TF1=.5; TF2=22.55; pi=math.pi
def mj(u): u=min(1.,max(0.,u)); return u*u*u*(10-15*u+6*u*u)
def nmj(u): u=np.clip(u,0,1); return u**3*(10-15*u+6*u*u)
COL=[(i,j) for i in range(-3,4) for j in range(-2,3)]
def pos(i,j): return (i*1.42, .22*(abs(i)+abs(j))*(abs(i)+abs(j)>1), j*2.62+(.45 if i%2 else 0))
def tick(x): f=math.floor(x); return f-1+mj((x-f)/.16)
_r=np.random.default_rng(7); OFF={c:float(_r.uniform(-28,28)) for c in COL}; OFF.update({(-1,0):20.,(0,0):-30.,(1,0):9.})
A0,A1=9.55,11.75                                  # time lapse of a month
C=np.array([0.,2.5,15.]); LOW=C+np.array([0,-.75,-3.0])
FIX={(-1,0):19.5,(0,0):19.32,(1,0):19.66}; g=np.random.default_rng(3)
for c in COL: FIX.setdefault(c,float(21.40+.12*(2-c[1])*.6+g.uniform(0,.30)))
def hand(c,t):                                    # seconds on the dial
    if t<6.5: return tick(t-TF1)
    if t<26.0:
        v=(OFF[c]+180*(1 if OFF[c]>-99 else 0))*mj((t-A0)/(A1-A0)); good=180+tick(t-TF2); k=mj((t-FIX[c])/.42); return v*(1-k)+good*k
    return tick(t-T-TF1)
def new(t): return mj((t-TF1+.02)/.26)*(1 if t<6.5 else 0) if t<12 else mj((t-TF2+.02)/.26)*(1 if t<26.0 else 0)
def flash(t): return max(mj((t-TF1+.03)/.12)*(.30+.70*math.exp(-max(0,t-TF1-.1)*1.8))*(t<6.5), mj((t-TF2+.03)/.12)*(.30+.70*math.exp(-max(0,t-TF2-.1)*1.8))*(20<t<26.0))
# signals
def bez(P,u): u=np.asarray(u)[:,None]; P=[np.array(p,float) for p in P]; return (1-u)**3*P[0]+3*u*(1-u)**2*P[1]+3*u*u*(1-u)*P[2]+u**3*P[3]
def path(c): x,y,z=pos(*c); a=(x,y-.10,z+1.22); return [a,(x,y-.75,z+3.2),(x*.25,LOW[1]-.9,7.5),tuple(LOW)]
SIG=[((0,0),12.7,14.75,1,1.)]+[(c,FIX[c]-1.55+(.0 if c[0] or c[1] else 0),FIX[c],-1,.0) for c in FIX]   # (phone, start, end, direction, red)
NB=70; TR=.20
def beads(t,ico):
    V=[];E=[];R=[]; n=len(ico)
    for c,a,b,d,r in SIG:
        u=(t-a)/(b-a)
        if not -.02<u<1.25: P=np.tile([[0,50,0]],(NB,1)); s=np.full(NB,1e-5); e=np.zeros(NB)
        else:
            h=mj(u)*1. if u<1 else 1.; k=np.arange(NB)/NB; q=h-k*TR*(min(1,max(0,u)/.2)); q=np.where(u>1,1-k*TR*max(0,1-(u-1)/.2),q); q=np.clip(q,0,1); P=bez(path(c),q if d>0 else 1-q); s=(.085 if abs(c[0])+abs(c[1])<2 else .06)*(1-k)**.8*(1-mj((u-1)/.2)); s=np.where(k==0,s*1.25,s)*min(1,max(0,u)/.05+.01); e=2.6*(1-k)**1.5+.25
        V.append((P[:,None]+ico[None]*s[:,None,None]).reshape(-1,3)); E.append(np.repeat(e,n)); R.append(np.full(NB*n,r))
    return np.concatenate(V),np.concatenate(E),np.concatenate(R)
# atoms: a cold ball thrown up and falling back
NA=520; _q=np.random.default_rng(5); G=_q.normal(size=(NA,3))*np.array([.115,.115,.105]); SA=_q.uniform(.013,.026,NA); PER=1.55; T0=14.35
def atoms(t,ico):
    x=(t-T0)/PER; u=x-math.floor(x); h=4*u*(1-u); w=1+.9*u; Z=-1.75+3.35*h; P=C+np.array([0,0,Z])+G*np.array([w,w,1+.5*u])+.012*np.sin(9*t+np.arange(NA)[:,None]*np.array([1,2.1,3.3])); hot=math.exp(-u*7)+math.exp(-(1-u)*7)+.9*math.exp(-((Z-.15)/.16)**2)
    return (P[:,None]+ico[None]*SA[:,None,None]).reshape(-1,3),np.full(NA*len(ico),1.1+1.6*hot),np.full(NA*len(ico),.5)
def laser(t): x=(t-T0)/PER; u=x-math.floor(x); return max(1-mj(u/.16),mj((u-.86)/.12))
def fork(t,k): f=(3.4,2.95)[k]; return math.sin(2*pi*f*(t-5.6))*mj((t-5.3)/.5)*(1-mj((t-9.6)/.3))
if __name__=="__main__": print(hand((0,0),0),hand((0,0),T),hand((0,0),.7),hand((0,0),19.5),FIX)
