# Matamu part 5 (kedutan): everything that moves, as a function of time. x = right (nose at -x), z = up, y = -depth
import numpy as np
T=29.0; FPS=30; Z0=1.75; NU=360; NBU=24
def mj(u): u=np.clip(u,0,1); return u*u*u*(10-15*u+6*u*u)
def smax(a,b,k=.16): return k*np.logaddexp(a/k,b/k)
# ---- timing
U0=.83
EV=[(.04,1),(.23,.7),(.42,1),(.66,.8),(.86,1),(1.1,.7),(1.34,1),(1.55,.8),(1.77,1),(2.0,.8),(2.25,.9)]
t=9.35
for n,d in ((3,10),(3,8),(4,6),(5,5)):
    for _ in range(n): EV.append((round(t*30)/30,1)); t+=d/30
while t<13.6: EV.append((round(t*30)/30,1)); t+=4/30
F1=t
for a in np.arange(14.55,17.2,.2): EV.append((round(a*30)/30,1))
for a,b in ((17.45,18.05),(18.7,19.4),(20.0,21.0)):
    for c in np.arange(a,b,.2): EV.append((round(c*30)/30,.8))
EV+=[(21.35,.6),(21.65,.42),(22.0,.25),(22.4,.12)]
EV+=[(27.75,.6),(27.95,.9),(28.15,.7),(28.35,1),(28.55,.8),(28.75,1)]
EV.sort(); ET=np.array([e[0] for e in EV]); EA=np.array([e[1] for e in EV]); EI=np.minimum(np.diff(ET,append=99),np.diff(ET,prepend=-99)); ES=np.clip(.30*EI,.036,.058)
def q(t): return float(min(1,np.sum(EA*np.exp(-((t-ET)/ES)**2)))) + (.9*np.exp(-((t-29.04)/.05)**2) if t>28.5 else 0)
def rate(t):                                                            # twitches per second, from the events themselves
    i=np.searchsorted(ET,t+1e-6); return 1/max(.01,ET[min(i,len(ET)-1)]-ET[max(0,i-1)])
def bl(t,c,a,h,z): return mj((t-c)/a)*(1-mj((t-c-a-h)/z))
def blink(t): return max(bl(t,5.75,.42,.12,.5),bl(t,7.5,.34,.16,.5),bl(t,16.95,.14,.03,.22),bl(t,23.0,.13,.03,.22),bl(t,24.95,.13,.03,.22))
def work(t): return max(bl(t,5.55,.5,.15,.6),bl(t,7.3,.45,.18,.6),.25*bl(t,3.6,.5,.3,.8))              # the whole ring pulls
def droop(t): return .40*mj((t-17.5)/.9)*(1-mj((t-20.95)/.6))+.03*np.sin(2.1*t)*mj((t-17.5)/.9)*(1-mj((t-20.9)/.6))
def gaze(t):                                                            # yaw, pitch in degrees (pitch < 0 = down)
    K=[(0,0,0),(2.3,0,0),(2.9,7,5),(3.5,-6,3),(4.2,3,-4),(5.2,0,0),(8.9,0,0),(9.5,7,-6),(13.8,7,-6),(14.5,0,0),(17.9,0,0),(18.3,-7,-7),(19.2,-6,-7),(19.45,1,-8),(20.0,1,-8),(20.25,8,-7),(20.9,7,-7),(21.4,0,0),(22.7,0,0),(23.2,4,-3),(24.6,3,-2),(25.1,0,0),(99,0,0)]
    for (a,y,p),(b,Y,P) in zip(K,K[1:]):
        if a<=t<b: u=mj((t-a)/(b-a)); return y+(Y-y)*u,p+(P-p)*u
    return 0,0
def wipe(t): return 1.12*(mj((t-2.35)/1.75)-mj((t-13.75)/1.15))           # how much of the skin window is open
def gray(t): return mj((t-8.95)/.7)*(1-mj((t-13.45)/.5))
def hot(t): return mj((t-9.0)/.5)*(1-mj((t-17.0)/.5))+ .8*(1-mj((t-2.0)/.5))+.8*mj((t-27.6)/.4)
# ---- surface
def depth(x,z):
    dome=np.sqrt(np.maximum(1.80**2-(x/1.12)**2-z*z,.01))
    b=.72+.62*np.exp(-((z-2.25-.05*x)/.75)**2)*(1-.25*np.clip(x/3,0,1))+1.5*mj((-x-1.95)/1.7)*(1-.35*mj((z-.5)/3))+.34*np.exp(-((z+2.9)/1.2)**2-((x-.8)/2)**2)-.25*mj((np.abs(x)-2.2)/2.5)*(x>0)
    return smax(b,dome)
def sg(a,p): return np.sign(a)*np.abs(a)**p
def plan(u,s,b):
    th=2*np.pi*u; c,n=np.cos(th),np.sin(th); up=n>0; f=np.abs(n)**1.25
    ix=1.62*c; z0=np.where(up,.64*f,-.46*f)+.05*ix; z1=-.38*f+.05*ix+np.where(up,.012,-.012)*f; iz=z0+(z1-z0)*b; w=1-mj(np.maximum(s,0)/.95)
    mx,mz=2.75*c,np.where(up,1.95,2.15)*n; ox=4.9*sg(c,.7); oz=np.where(up,5.9,5.7)*sg(n,.7)
    k=np.clip(s,0,1); k2=np.clip(s-1,0,1)**1.5; x=ix+(mx-ix)*k; z=z0+(mz-z0)*k+(iz-z0)*w; return x+(ox-mx)*k2,z+(oz-mz)*k2,up,f
def twd(u,s):
    A=np.exp(-((u-U0)/.085)**2)*np.exp(-np.maximum(0,s-.30)/.22); G=np.exp(-((u-U0)/.07)**2)*mj((s-.03)/.08)*(1-mj((s-.36)/.14)); return A,G
def skin(u,s,t):
    b=min(1,blink(t)+droop(t)*(1-blink(t))-.012*gaze(t)[1]); Q=q(t); x,z,up,f=plan(u,s,b); A,G=twd(u,s); x=x-.06*A*Q; z=z+.20*A*Q; d=depth(x,z)
    d=d+f*np.where(up,-.085*(1-.75*b)*np.exp(-((s-.30)/.040)**2)+.055*(1-.6*b)*np.exp(-((s-.42)/.09)**2),.050*np.exp(-((s-.16)/.10)**2)-.040*np.exp(-((s-.46)/.06)**2))
    d=d-.05*np.exp(-np.maximum(s,0)/.018)+G*Q*(.075+.030*np.cos(150*(u-U0))); d=d-np.where(s<0,-s*1.0,0); return x,z,d,G
def musc(u,s,rel,t):
    b=min(1,blink(t)); Q=q(t); W=work(t); x,z,up,f=plan(u,s,b); A,G=twd(u,s); x=x-.06*A*Q; z=z+.13*A*Q; d=depth(x,z)-.115+.050*rel*(1+.5*W+.9*G*Q)+.05*G*Q; return x,z,d
