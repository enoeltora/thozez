import numpy as np, soundfile as sf
SR=48000; T=33.8; N=int(T*SR); rng=np.random.default_rng(30); out=np.zeros((N,2),np.float32); sc=np.ones(N,np.float32)
L=[0,3.3,13.25,18.5,23.0,31.4]; BPM=106.5; B=60/BPM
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
CH=[(40,[55,59,64,67]),(36,[55,60,64,67]),(43,[55,59,62,67]),(38,[54,57,62,66])]; k=kick(); c=clap(); K=[]
nb=int(T/B)
for b in range(nb):
    t=b*B; root,ch=CH[(b//4)%4]; brk= 7.2<t<11.0 or 17.4<t<23.4 or t<.5 or 30.4<t<31.3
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
def krek(g=1.):          # knuckle pop: a few rounded clicks, warm body, no harsh top
    t=tt(.35); x=np.zeros(len(t),np.float32)
    for d,f,k in ((0,1050,1.),(.028,820,.7),(.052,1240,.55),(.085,700,.4)):
        n=int(d*SR); u=t[:len(t)-n]; y=np.sin(2*np.pi*f*u*(1-.8*u))*np.exp(-u*95)+.55*lp(rng.normal(size=len(u)),2600)*np.exp(-u*120); x[n:]+=soft(y,.0025)*k
    return x+.8*soft(np.sin(2*np.pi*95*t)*np.exp(-t*26),.004)
def bub(f): t=tt(.16); return soft(np.sin(2*np.pi*f*(t+2.2*t*t))*np.exp(-t*26),.01)
for i,l in enumerate(L[1:],1): add(whoosh(1.15,.7),l-.85,.45,.2*(-1)**i); add(thud(),l,.5)
add(krek(),.02,1.); add(ting(1180),.08,.10)
for q_ in (3.6,4.3,5.0): add(pop(560),q_,.22)
add(whoosh(1.0,.5),7.9,.4); add(roll(2.4),8.4,.35); add(krek(),11.04,1.1); add(thud(),11.05,.7); add(ting(1320),11.1,.14)
add(pop(420),13.65,.25); add(roll(1.4),15.3,.55); add(whoosh(1.1,.5),15.3,.35)
for i in range(24): add(bub(rng.uniform(420,1100)),15.6+1.7*rng.random(),.13,rng.uniform(-.5,.5))
for i in range(20): add(pop(640+9*i),18.75+i*.125,.13,.2)
add(ting(1250),21.3,.14); add(pop(480),22.65,.22); add(pop(560),22.85,.22)
for i in range(7): add(krek(),24.0+.52*i,.62,-.35); add(pop(500+30*i),24.02+.52*i,.12)
add(whoosh(1.7,.5),27.8,.5); add(ting(1180),29.17,.18,-.3); add(ting(1400),29.42,.18,.3); add(thud(),31.7,.5); add(pop(420),31.7,.3); add(whoosh(.8,.8),33.0,.3)
out=np.stack([lp(out[:,c_],5200) for c_ in (0,1)],1)
m=int(.23*SR); wet=out.copy()
for q_,g_ in ((.23,.20),(.37,.12),(.53,.07)):
    n=int(q_*SR); wet[n:]+=out[:-n,::-1]*g_
out=wet*.8
x=mus+out; x[-int(.05*SR):]*=np.linspace(1,0,int(.05*SR))[:,None]; x=np.tanh(x*1.1); x*=.85/np.abs(x).max(); sf.write('mix2.wav',x,SR); print(np.abs(x).max(), np.sqrt((x**2).mean()))
