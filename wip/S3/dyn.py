# video 46: GPS clocks and relativity. everything that moves is a function of time
import numpy as np, math
T=28.8; pi=math.pi; Z0=26.; H=(14.,-3.,1.7)
def mj(u): u=min(1.,max(0.,u)); return u*u*u*(10-15*u+6*u*u)
def nmj(u): u=np.clip(u,0,1); return u**3*(10-15*u+6*u*u)
def w0(t): return t-T if t>26.5 else t                                   # the last second runs into frame 0
# ---- car on the pier: (distance of the nose axle behind the edge, pitch)
def car(t):
    t=w0(t)
    if t<10:
        u=min(1,max(0,(t+.45)/1.15)); y=3.4*(1-u)**2.2*(1-.0*u)-.95; x=max(0,t-.34); p=.33*(1-math.exp(-x*5.5)*(math.cos(x*9)+.55*math.sin(x*9)))+.030*math.sin(x*3.4)*mj((x-.6)/.8)
        return y,p
    if t<22.9: return 1.25,0.
    return 1.25+1.5*mj((t-23.55)/.95),.235*(1-mj((t-23.15)/.55))*0
def pin(t):
    t=w0(t); b=.07*math.sin(t*2.6)
    if t<10:
        u=mj((t+.30)/1.05); return (-.35+1.25*u,1.5-4.2*u,1.45-3.15*u+1.15*math.sin(pi*u)*.5+b),.45*math.sin(pi*u)
    if t<22.5: u=km(t)/11.4; return (0.,.9-34.2*u,2.55-1.35*mj(u*3)+b),-.28*math.sin(pi*min(1,u))
    u=mj((t-23.15)/.95); return (.0,-7.5+10.1*u,1.3+1.25*u+.7*math.sin(pi*u)+b),.3*math.sin(pi*u)
L0,L1=17.35,20.15
def us(t): return 38.*mj((t-L0)/(L1-L0))*.55+38*.45*min(1,max(0,(t-L0)/(L1-L0)))   # microseconds shown
def km(t): return us(t)*.299792
# ---- clocks (clockwise angle)
E0,E1=6.72,8.25
def G(t): return 2*pi*(.016*t+.19*mj((t-E0)/(E1-E0))*1.0+1.25*(mj((t-11.9)/3.6))+.8*mj((t-21.2)/2.2))+.5
DM=1.35
def diff(t): return DM*mj((t-12.1)/2.9)*(1-mj((t-21.85)/1.05))
def wedge(t,which):                                                       # returns (start, end) angle
    if which=="S": return G(t),G(t)+diff(t)
    a=G(E0); k=1-mj((t-9.5)/.4); e=G(min(t,E1)); return e-(e-a)*k,e
NW=40
def fan(a,b,r0,r1):
    q=np.linspace(a,b,NW+1); return np.concatenate([np.stack([r*np.sin(q),r*np.cos(q),0*q],1) for r in (r0,r1)])
FF=[(i,i+1,NW+2+i,NW+1+i) for i in range(NW)]
# ---- gravity: dots that fall towards the Earth
NG=1500; g=np.random.default_rng(4); X0=g.uniform(-3.3,3.3,NG); Y0=g.uniform(-2.2,3.5,NG); P0=g.random(NG); SZ=g.uniform(.010,.024,NG); PERG=3.2
def grav(t,ico):
    u=(P0+t/PERG)%1; s=.18*u+.82*u**2.6; z=Z0+5.2-10.0*s; k=mj((t-9.5)/.6)*(1-mj((t-14.0)/.5)); near=np.clip((Z0+3.5-z)/8,0,1); ln=1+9*near**1.6
    V=ico[None]*(SZ*(.8+.7*near))[:,None,None]*np.stack([0*ln+1,0*ln+1,ln],1)[:,None,:]; c=1-.10*s
    P=np.stack([X0*c,Y0*c,z],1); return (P[:,None]+V*k).reshape(-1,3),np.repeat((.25+2.6*near**1.8)*nmj(u/.08)*nmj((1-u)/.06),len(ico)),np.zeros(NG*len(ico))
