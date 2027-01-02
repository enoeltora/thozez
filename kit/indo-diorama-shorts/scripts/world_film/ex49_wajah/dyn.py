# video 49: face under infrared dots. every moving thing is a function of time. 1 unit = 6.7 cm
import numpy as np, math
T=27.9; pi=math.pi; PP=np.array([0.,-7.3,-1.75]); YC=-2.35; M=np.array([-11.,-.55,.75]); C0=np.array([0.,-1.25,.05])
def mj(u): u=np.clip(u,0,1); return u**3*(10-15*u+6*u*u)
def prism(a,b,r):
    d=b-a; d=d/(np.linalg.norm(d,axis=1)[:,None]+1e-9); s=np.cross(d,[0.13,.35,.93]); s/=np.linalg.norm(s,axis=1)[:,None]+1e-9; q=np.cross(d,s); r=np.broadcast_to(r,len(a))[:,None]
    return np.stack([e+r*(math.cos(k)*s+math.sin(k)*q) for e in (a,b) for k in (0,2.094,4.189)],1).reshape(-1,3)
PF=[(0,1,4,3),(1,2,5,4),(2,0,3,5)]
def w0(t): return t-T if t>26.3 else t
def room(t):                                                               # light on the head: 1 normal, low in the dark
    t=w0(t); k=.62+.38*mj((t-6.3)/.7); k-=(.57)*mj((t-4.6)/.6)*(1-mj((t-6.3)/.7)); k-=.50*mj((t-12.8)/.8); return float(k+.45*mj((t-23.2)/.5)) if t>20 else float(k)
def cardx(t): return 4.2-4.2*float(mj((t-6.45)/.95))+4.6*float(mj((t-9.35)/.95))
def ang(t): return .62*math.cos((t-17.6)*1.25) if t<21.2 else None
def rot(t):
    a=.60*math.cos((min(t,21.)-17.5)*1.15); return a*(1-float(mj((t-20.9)/.7)))+float(mj((t-20.9)/.7))*(.45+1.0*float(mj((t-21.75)/1.0)))
class S:
    def __init__(s,z):
        s.G=z["G"]; s.F=z["F"]; s.hit=z["hit"]; s.nj=int(z["nj"]); s.ni=len(s.G)//s.nj; n=len(s.G); i,j=np.divmod(np.arange(n),s.nj); s.i,s.j=i,j; rg=np.random.default_rng(3); s.rd=rg.random(n)
        s.dep=np.clip((s.F[:,1]+1.88)/1.15,0,1); s.gs=np.where(s.hit&(i%4==1)&(j%4==1)&(s.F[:,1]<.1))[0]; s.ry=np.where((i%7==3)&(j%6==2))[0]
        ok=s.hit&(s.F[:,1]<-.15)&~((s.F[:,2]<-1.0)&(s.F[:,1]>-.85))&(np.abs(s.F[:,0])<.93); E=[]; 
        for di,dj in ((2,0),(0,2)):
            a=np.where((i%2==0)&(j%2==0)&(i+di<s.ni)&(j+dj<s.nj))[0]; b=a+di*s.nj+dj; k=ok[a]&ok[b]&(np.abs(s.F[a,1]-s.F[b,1])<.40); E.append(np.stack([a[k],b[k]],1))
        s.E=np.concatenate(E); s.ok=ok; s.N=n
    def onM(s,P,t,dx=0.):
        a=rot(t); q=(P-C0)*1.22; c,k=math.cos(a),math.sin(a); return np.stack([q[:,0]*c-q[:,1]*k+dx,q[:,0]*k+q[:,1]*c,q[:,2]],1)+M
    def flat(s): f=s.G.copy(); f[:,1]=C0[1]; return (f-np.array([0,0,-.15]))*np.array([1.05,1,1.05])
    def dx(s,t):                                                            # sideways place of the fresh scan
        if t<20.8: return -.0-.0*t
        return -3.6*(1-float(mj((t-21.0)/.75)))
    def dots(s,t):
        t=w0(t); n=s.N; r=np.ones(n); e=np.full(n,1.5); z=np.full(n,.0125)
        k=mj((t-9.72-.34*(1.6-s.G[:,2])/3.1-.05*s.rd)/.95) if t>6 else 1-mj((t-(6.62+.55*(s.G[:,0]*-.35+.45)))/.30)
        if t<6:                                                            # two waves of light run over the face
            f=-1.9+4.2*float(mj((t+.55)/1.35)); z=z*mj((f-s.G[:,2])/.10+.5); e=e+2.5*np.exp(-((s.G[:,2]-f)/.20)**2)
            for a in (1.55,3.5): f=-2.2+4.6*(t-a)/.9; e=e+1.8*np.exp(-((s.G[:,2]-f)/.22)**2)
        P=s.G+(s.F-s.G)*k[:,None]; z=z*np.where(s.hit,1,np.clip(1-3.5*k,0,1))*(1-.28*(1-k)); e=e-.1*(1-k)
        c=mj((t-12.9-1.3*s.dep)/.5) if t>12 else 0.*s.rd; r=1-c*s.dep; e=e+1.6*c*(1-c)*4-.45*c
        if t>16.0:
            u=mj((t-16.15-.45*s.rd)/1.35); D=(s.F if t<20.8 else s.flat()); Q=s.onM(D,t,s.dx(t)); w=np.sin(pi*u); P=P+(Q-P)*u[:,None]+np.stack([0*w,-1.1*w*(.6+.8*s.rd),.7*w*(s.rd-.35)],1); z=np.where(s.ok,z*(1-.05*u),z*(1-u)); q=float(mj((t-18.5)/.35)); r=r*(1-q)+q
            if t<20.8: g=float(mj((t-19.3)/.35)); r=r*(1-g); e=e+1.6*math.exp(-((t-19.4)/.16)**2); z=z*(1-float(mj((t-20.55)/.25)))
            else: z=np.full(n,.0125)*((s.i%2==0)|(s.j%2==0))*(np.abs(s.G[:,0])<.84)*(s.G[:,2]<1.30)*(s.G[:,2]>-1.42)*float(mj((t-20.95)/.3))*(1-float(mj((t-23.35)/.3))); r=np.ones(n); e=np.full(n,1.5+.9*math.exp(-((t-22.05)/.2)**2)); P=Q+np.array([-.55*float(mj((t-22.2)/.5)),-.15,0])
        return P,e,r,z
    def rel(s,t):                                                           # how far the scan is from the saved map before they meet
        return 1-float(mj((t-18.75)/.6))
    def saved(s,t):
        on=float(mj((t-17.5)/.6))*(1-float(mj((t-23.35)/.3))); P=s.onM(s.F,t,2.1*s.rel(t) if t<20.8 else 0.); a,b=P[s.E[:,0]],P[s.E[:,1]]; fl=math.exp(-((t-19.4)/.18)**2)
        return a,b,.0045*on+1e-5,.55+1.6*fl,0.
    def scan(s,t):
        P,e,r,z=s.dots(t); on=float(mj((t-17.0)/.6))*(1-float(mj((t-19.35)/.3))) if t<20.8 else 0.; a,b=P[s.E[:,0]],P[s.E[:,1]]; return a,b,.0045*on+1e-5,.7,np.repeat(r[s.E[:,0]],6)
    def ghost(s,t):
        on=float(mj((t-9.9)/.5))*(1-float(mj((t-15.9)/.35))); P,e,r,z=s.dots(t); g=s.gs; return s.G[g],P[g],r[g],on
    def rays(s,t):
        t=w0(t); P,e,r,z=s.dots(t); on=float(mj((t-3.25)/.6))*(1-.55*float(mj((t-6.6)/.8)))*(1-float(mj((t-10.9)/.8))); x=s.ry; f=(t*.9+s.rd[x])%1.; vis=np.where(s.hit[x],1,float(t>6.6)*np.clip((9.9-t)/.3,0,1)); return np.repeat(PP[None],len(x),0),P[x],.0045,on*vis*(.55 if 6.6<t<10 else 1.)*(.12+.22*np.exp(-((f-.5)/.16)**2))
def bud(t): return -3.1+1.93*float(mj((t-24.35)/1.05))
