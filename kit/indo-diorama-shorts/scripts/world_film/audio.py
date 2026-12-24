import numpy as np, soundfile as sf
SR=48000; T=44.4; N=int(T*SR); rng=np.random.default_rng(5); out=np.zeros((N,2),np.float32); sc=np.ones(N,np.float32)
L=[0,3.5,7.5,11.5,15.25,40.15,43.8]; BPM=120; B=60/BPM
def add(x,t,g=1.,pan=0.):
    i=int(t*SR)
    if i<0: x=x[-i:]; i=0
    x=x[:max(0,N-i)]; out[i:i+len(x),0]+=x*g*np.sqrt((1-pan)/2)*1.41; out[i:i+len(x),1]+=x*g*np.sqrt((1+pan)/2)*1.41
def lp(x,fc):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); return np.fft.irfft(X/np.sqrt(1+(f/fc)**6),len(x)).astype(np.float32)
def bpn(x,a,b): return lp(x,b)-lp(x,a)
tt=lambda d: np.arange(int(d*SR))/SR
def kick():
    t=tt(.42); return np.sin(2*np.pi*(46*t+ (150-46)/28*(1-np.exp(-28*t))))*np.exp(-7.5*t)+.25*np.exp(-t*400)
def clap():
    t=tt(.25); return bpn(rng.normal(size=len(t)),900,6000)*np.exp(-t*20)*.9
def hat(d): t=tt(d); return bpn(rng.normal(size=len(t)),7000,16000)*np.exp(-t*(5/d))
def pluck(f,d=.5):
    t=tt(d); return sum(np.sin(2*np.pi*f*k*t+.2*k)*np.exp(-t*(5+3.5*k))/k for k in (1,2,3,4,5))*.5*np.minimum(1,t/.003)
def saw(f,d,fc):
    t=tt(d); x=sum(2*((f*(1+dt)*t+p)%1)-1 for dt,p in ((-.004,.1),(0,.5),(.004,.8)))/3; return lp(x,fc)*np.minimum(1,t/.02)*np.minimum(1,(d-t)/.05)
mid=lambda m:440*2**((m-69)/12)
CH=[(45,[57,60,64,69]),(41,[57,60,65,69]),(48,[55,60,64,67]),(43,[55,59,62,67])]; k=kick(); c=clap(); K=[]
nb=int(T/B)
for b in range(nb):
    t=b*B; root,ch=CH[(b//4)%4]; brk= L[4]-.8<t<19.4 or 21.9<t<29.1 or t<1.4
    if not brk: add(k,t,.62); K.append(t)
    if not brk and b%2: add(lp(c,3800),t,.17)
    for e in range(4):
        if not brk or e==0: add(hat(.05 if e!=2 else .13),t+e*B/4,.05 if e!=2 else .075,.3*(-1)**e)
    for e in range(2 if brk else 4):
        q=ch[(b*3+e*(2 if brk else 1))%4]+12*((b+e)%2); st=B/(2 if brk else 4); add(pluck(mid(q)),t+e*st,.16,.45*np.sin(b*2+e)); add(pluck(mid(q)),t+e*st+B*.75,.05,-.5*np.sin(b*2+e))
    for e in (0,1): 
        if not brk: add(saw(mid(root-12),B*.42,420),t+e*B/2,.42)
for b in range(0,nb,4):
    for m in CH[(b//4)%4][1]: add(saw(mid(m),min(4*B,T-b*B),1300),b*B,.05,(m%3-1)*.6)
for t in K:
    i=int(t*SR); n=min(int(.26*SR),N-i); sc[i:i+n]=np.minimum(sc[i:i+n],.45+.55*np.linspace(0,1,n)**.7)
mus=out*sc[:,None]
for t in K: pass
out=np.zeros((N,2),np.float32)
def soft(x,a=.02):
    n=int(a*SR); x=x.copy(); x[:n]*=.5-.5*np.cos(np.pi*np.arange(n)/n); return x
def whoosh(d,pk):          # airy swell, no hiss, rounded in and out
    t=tt(d); x=rng.normal(size=len(t)); a=bpn(x,140,600); b=bpn(x,500,1900); u=t/d; e=np.where(u<pk,np.sin(np.pi/2*u/pk)**3,np.cos(np.pi/2*(u-pk)/(1-pk))**2.4); return (a*1.5+b*.8*np.sin(np.pi*u)**2)*e*1.5
def ting(f):               # soft warm bell
    t=tt(1.6); return soft(np.sin(np.pi*f*t)*np.exp(-t*3)+.25*np.sin(2*np.pi*f*t)*np.exp(-t*5),.018)
def thud(): t=tt(.8); return soft(np.sin(2*np.pi*(42*t+1.6*(1-np.exp(-14*t))))*np.exp(-5*t),.014)
def pop(f): t=tt(.2); return soft(np.sin(2*np.pi*f*t*(1+.6*t))*np.exp(-t*20),.012)
def roll(d): t=tt(d); return bpn(rng.normal(size=len(t)),90,420)*(.8+.2*np.sin(2*np.pi*4*t))*np.sin(np.pi*t/d)**.6
for i,l in enumerate(L[1:],1):
    add(whoosh(1.15,.7),l-.8,.55,.2*(-1)**i); add(thud(),l,.75); add(ting(1250+90*i),l,.16)
    if i<6: add(pop(520),l+.12,.3); add(pop(700),l+.32,.25)
for i in range(5): add(pop(300+60*i),1.48+.075*i,.34,-.4+.2*i)
add(thud(),1.44,.6); add(ting(1100),2.0,.12); add(ting(1180),2.35,.07); add(roll(2.9),L[5]+.1,.35); add(whoosh(.7,.5),L[6]-.65,.5)
add(pop(420),15.6,.3); add(whoosh(.6,.6),17.2,.35); add(pop(480),19.5,.3); add(pop(620),19.7,.25)
for i,(t_,f_) in enumerate(((29.2,300),(30.3,380),(31.4,340))): add(whoosh(.8,.45),t_-.12,.5,(-.3,.3,0)[i]); add(thud(),t_+.04,.5); add(pop(f_),t_+.05,.35)
for i in range(7): add(pop(700+90*((i*3)%5)),29.42+.09*i,.10,.3)
add(whoosh(1.2,.6),32.2,.4); add(ting(1200),33.1,.12); add(pop(460),33.3,.3)
out=np.stack([lp(out[:,c_],5200) for c_ in (0,1)],1)
m=int(.23*SR); wet=out.copy()
for q_,g_ in ((.23,.20),(.37,.12),(.53,.07)):
    n=int(q_*SR); wet[n:]+=out[:-n,::-1]*g_
out=wet*.8
x=mus+out; x[-int(.05*SR):]*=np.linspace(1,0,int(.05*SR))[:,None]; x=np.tanh(x*1.1); x*=.85/np.abs(x).max(); sf.write('mix2.wav',x,SR); print(np.abs(x).max(), np.sqrt((x**2).mean()))
