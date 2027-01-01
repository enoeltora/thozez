# video 45: volcano and soda bottle. everything that moves is a plain function of time
import numpy as np, math
T=29.3; pi=math.pi; TCAP=6.55; TJ=8.75; TB=21.22; TV=22.65
B=np.array([19.,0,0]); D=np.array([-19.,0,0])
def mj(u): u=min(1.,max(0.,u)); return u*u*u*(10-15*u+6*u*u)
def nmj(u): u=np.clip(u,0,1); return u**3*(10-15*u+6*u*u)
def ico(n):
    p=(1+5**.5)/2; V=[(-1,p,0),(1,p,0),(-1,-p,0),(1,-p,0),(0,-1,p),(0,1,p),(0,-1,-p),(0,1,-p),(p,0,-1),(p,0,1),(-p,0,-1),(-p,0,1)]; V=[np.array(v)/np.linalg.norm(v) for v in V]
    F=[(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)]
    for _ in range(n):
        c={}; G=[]
        def mid(a,b):
            k=(min(a,b),max(a,b))
            if k not in c: v=V[a]+V[b]; V.append(v/np.linalg.norm(v)); c[k]=len(V)-1
            return c[k]
        for a,b,d in F: x,y,z=mid(a,b),mid(b,d),mid(d,a); G+=[(a,x,z),(b,y,x),(d,z,y),(x,y,z)]
        F=G
    return np.array(V),np.array(F)
I1,F1=ico(1); I2,F2=ico(2); I3,F3=ico(3)
_g=np.random.default_rng(4)
def lump(I,k,n=9,amp=.30):
    c=_g.normal(size=(n,3)); c/=np.linalg.norm(c,axis=1)[:,None]; d=I@c.T; b=np.sqrt(np.clip(d-.55,0,1)); return I*(.86+amp*b.max(1)*1.35+.035*np.sin(9*I[:,:1]+k).sum(1)*np.cos(8*I[:,2]+k))[:,None]
LUMP=[lump(I3,k) for k in range(5)]; LUMP2=[lump(I2,k) for k in range(5)]
# ---------- volcano shape ----------
H0=4.6
def base(r): r=np.asarray(r,float); return H0*np.exp(-(np.maximum(r,.0)/2.75)**.98)-.05
RIM=.62
def prof(r): r=np.asarray(r,float); q=base(np.maximum(r,RIM)); return np.where(r<RIM,q-.55*(1-(r/RIM)**2),q)
def W(z):
    z=np.asarray(z,float); con=.42+.04*np.sin(2.1*z)+.02*np.sin(5.3*z+1)+.16*np.clip((z-2.75)/.75,0,1)**2; con=np.where(z<-5.3,.02,con); ch=2.55*np.sqrt(np.clip(1-((z+5.3)/1.45)**2,0,1)); return (con**4+ch**4)**.25*(z>-6.75)+con*0
ZB=-6.70
def level(t):
    if t<20: return -3.55+6.15*(.35*mj((t-12.5)/4.7)+.65*min(1,max(0,(t-12.7)/4.4)))
    return 3.35
# ---------- bottle ----------
BP=np.array([(0,.96),(.25,1.02),(3.6,1.02),(4.1,.97),(4.6,.80),(5.1,.56),(5.6,.42),(6.2,.37),(6.9,.36)])
def rin(z): 
    z=np.asarray(z,float); return sum(np.interp(z+o,BP[:,0],BP[:,1]) for o in (-.18,-.09,0,.09,.18))/5-.07
def sodalev(t): return 5.45+.55*mj((t-TCAP-.3)/1.9)-1.5*mj((t-TJ-.4)/2.6)
# ---------- tubes ----------
RT=.80
def levL(t): return 3.5+.03*math.sin(5*t)
def levR(t): return 3.3+1.15*mj((t-19.0)/2.2)-2.2*mj((t-TB)/.55)
def dome(t): return .55*mj((t-19.6)/1.6)-.75*mj((t-TB)/.3)
def ball(P,s,I=I2): return (P[:,None]+I[None]*np.asarray(s)[:,None,None]).reshape(-1,3)
def pack(P,s,e,I,n):
    k=len(P); PP=np.tile([[0.,50,0]],(n,1)); S=np.full(n,1e-5); E=np.zeros(n); PP[:k]=P; S[:k]=np.maximum(s,1e-5); E[:k]=e; PP=np.where(S[:,None]>2e-5,PP,[[0.,50,0]]); return ball(PP,S,I),np.repeat(E,len(I))
NBUB=760; r1=np.random.default_rng(11); U=r1.random((NBUB,6))
def bub(t):
    u=U
    if t<11.6:                                                 # soda
        a=-pi/2+(u[:,0]-.5)*2.9; lv=sodalev(t); hid=mj((t-3.75)/.5)*(1-mj((t-4.95)/.6)); dl=TCAP+.05+1.1*u[:,1]**1.4
        v=.35+1.5*u[:,2]; age=np.maximum(0,t-dl); grow=nmj(age/1.0); z0=.25+u[:,3]*(5.0)
        s=v*(age+.35*age**2); z=.2+np.mod(z0-.2+s,lv-.25); q=(z-.2)/(lv-.2)
        r=.020*hid*(1-grow)*(u[:,4]<.75)+grow*(.022+.085*u[:,4]**2.2)*(.55+.75*q); r=r*np.clip((lv-z)/.12,0,1)
        R=rin(z)-.5*r; P=np.stack([R*np.cos(a)+.02*np.sin(6*t+9*u[:,5])*grow,R*np.sin(a),z],1)+B; return pack(P,r,1.0+.6*u[:,5]-.4*hid*(1-grow),I2,NBUB)
    if t<17.9 or t>22.2:                                      # volcano
        pay=t>20; lv=level(t); q=np.mod(u[:,0]+((t-12)*.20 if not pay else (t-22)*.9),1.); zb=-6.35+1.7*u[:,1]; z=zb+(lv-.03-zb)*q**1.15
        g=mj((t-13.7)/1.3) if not pay else 1.; f=np.clip((z+3.9)/6.2,0,1); w=W(z)
        r=.026*(1-.6*g)*(.6+.8*u[:,3])+g*nmj((z+4.4)/1.6)*(.018+.20*f**1.6*(.35+.65*u[:,3]**1.5)); r=np.minimum(r,.52*w)*np.clip((lv-z)/.15,0,1)*np.clip(q/.04,0,1)
        x=(2*u[:,2]-1)*np.maximum(w-r-.02,0)+.02*np.sin(4*t+20*u[:,4]); keep=(z<-3.6)|(u[:,5]<.42); r=r*np.where(keep,1,0)
        return pack(np.stack([x,-.02-.06*u[:,4],z],1),r,(.75+.7*u[:,5])*(1+.6*f),I2,NBUB)
    n=NBUB//2; ul,ur=u[:n],u[n:]                               # tubes
    q=np.mod(ul[:,0]+(t-17)*(.38+.35*ul[:,1]),1.); a=-pi/2+(ul[:,2]-.5)*2.8; z=.25+(levL(t)-.25)*q; r=(.022+.085*ul[:,3]**1.5)*(.5+.8*q)*np.clip((1-q)/.03,0,1)*np.clip(q/.05,0,1)*(ul[:,4]<.5); rL=r; Q=RT+.1*r; PL=np.stack([Q*np.cos(a)-1.2,Q*np.sin(a),z],1)
    lv=levR(t); q=np.clip(ur[:,0]**.8+.03*(t-19),0,.985); a=-pi/2+(ur[:,2]-.5)*2.8; z=.25+(lv-.25)*q; g=nmj((t-18.4-.8*ur[:,1])/2.4); r=(.030+.20*ur[:,3]**1.9*g*(.4+.6*q))*(1-.75*mj((t-TB)/.25)); Q=np.minimum(RT+.1*r,.985-r); PR=np.stack([Q*np.cos(a)+1.2,Q*np.sin(a),z],1)
    return pack(np.concatenate([PL,PR])+D,np.concatenate([rL,r]),1.1,I2,NBUB)
# ---------- ash: a boiling column of lumps ----------
NASH=430; UA=np.random.default_rng(5).random((NASH,7)); RA=UA[:,5]*2*pi; NV=len(I3); LA=np.stack([LUMP[i%5] for i in range(NASH)])
def eclock(t):                                                 # (time, started at 0?)
    if t<11: return t,False
    if t>27.0: return t-T,False
    return t-TV,True
def rot(L,a): c,s=np.cos(a)[:,None],np.sin(a)[:,None]; return np.stack([L[...,0]*c-L[...,1]*s,L[...,0]*s+L[...,1]*c,L[...,2]],2)
def ash(t):
    if 18<t<TV-.02: tau,on,k,O=2.4*(t-TB),True,.50,D+np.array([1.2,0,3.6]); PER=3.2
    else: (tau,on),k,O,PER=eclock(t),1.,np.array([0,0,2.95]),6.4
    if on: tau*=1.7
    u=UA; p=np.mod(tau/PER+(np.arange(NASH)*.61803)%1,1.); alive=(tau-p*PER>0) if on else np.ones(NASH,bool)
    z=9.6*p**.66; R=(.16+2.9*p**.85)*np.sqrt(u[:,0]); ph=u[:,1]*2*pi+1.6*p; s=(.30+1.02*p**.8)*(.65+.6*u[:,2])*np.clip(p/.03,0,1)*np.clip((1-p)/.10,0,1)
    if on: s=s*np.clip(tau/.12,0,1)
    P=np.stack([R*np.cos(ph)+1.3*p**2,R*np.sin(ph),z+.25*(u[:,3]-.5)],1); s=np.where(alive,s,1e-5)*k; P=np.where(alive[:,None],P*k+O,[[0.,50,0]]); V=P[:,None]+rot(LA,RA+.9*tau*(u[:,4]-.5))*s[:,None,None]; e=np.exp(-z/1.15)*2.2+.0; dn=np.clip(-(LA[...,2])*.7+.35,0,1.2); return V.reshape(-1,3),(e[:,None]*(.25+dn)+.30*np.exp(-z/3.6)[:,None]*np.clip(dn-.35,0,1)).ravel()
# ---------- embers / bombs ----------
NE=820; UE=np.random.default_rng(6).random((NE,7)); GR=5.2
def streaks(P,V,s,e,I,st=.055):
    sp=np.linalg.norm(V,axis=1,keepdims=True)+1e-6; d=V/sp; l=(I@np.eye(3)); al=np.einsum('vk,nk->nv',l,d); S=s[:,None,None]; return P[:,None]+l[None]*S+(al*(sp*st))[:,:,None]*d[:,None]*np.minimum(1,s/.02)[:,None,None],np.repeat(e,len(I))
def emb(t):
    u=UE
    if 17<t<TV-.05: tau,on,k,O=1.25*(t-TB),True,.85,D+np.array([1.2,0,3.7])
    else: (tau,on),k,O=eclock(t),1.,np.array([0,0,3.05])
    L=1.5+1.5*u[:,0]; p=np.mod(tau/L+u[:,1],1.); a=p*L; alive=(tau-a>0) if on else np.ones(NE,bool); bst=1+(.45*math.exp(-tau*1.2) if on and tau>0 else 0)
    ph=u[:,2]*2*pi; vh=(.25+2.3*u[:,3]**1.3); vz=(3.6+4.4*u[:,4])*bst; V=np.stack([vh*np.cos(ph),vh*np.sin(ph),vz-GR*a],1); P=np.stack([vh*np.cos(ph)*a,vh*np.sin(ph)*a,vz*a-.5*GR*a*a],1)*k+O
    if k==1: rr=np.hypot(P[:,0],P[:,1]); alive&=(P[:,2]>prof(rr)+.02)|(a<.35)
    else: alive&=P[:,2]>.05
    s=np.where(alive,(.012+.038*u[:,5]**3)*(1.3 if k==1 else .55),1e-5); P=np.where(alive[:,None],P,[[0.,50,0]]); v,e=streaks(P,V*k,s,np.where(alive,2.2+5*np.exp(-a*1.3),0),I1,.045); return v.reshape(-1,3),e
# ---------- soda foam and drops ----------
NF_=300; UF=np.random.default_rng(8).random((NF_,7)); LF=np.stack([LUMP2[i%5] for i in range(NF_)]); ND=520; UD=np.random.default_rng(9).random((ND,6))
def foam(t):
    u=UF; tau=t-TJ; PER=1.7; p=np.mod(tau/PER+(np.arange(NF_)*.61803)%1,1.); alive=(tau-p*PER>0); a=np.maximum(0,p*PER-.30); inn=np.clip(p*PER/.30,0,1); ph=u[:,1]*2*pi; pw=min(1,.45+max(0,tau)*.7)
    vz=(4.2+3.2*u[:,2])*pw; vh=.15+1.05*u[:,3]; R=.24*np.sqrt(u[:,0]); z=5.35+1.6*inn+vz*a-.5*7.5*a*a; P=np.stack([R*np.cos(ph)+vh*np.cos(ph)*a,R*np.sin(ph)+vh*np.sin(ph)*a,z],1)+B
    s=np.where(alive,(.13+.17*u[:,4]*np.minimum(1,a*2.2))*np.clip(p/.05,0,1)*np.clip((1-p)/.25,0,1),1e-5); P=np.where(alive[:,None],P,[[0.,50,0]]); V=P[:,None]+rot(LF,ph+2*tau*(u[:,5]-.5))*s[:,None,None]; return V.reshape(-1,3),np.repeat(.0*s,len(I2))
def drops(t):
    u=UD; tau=t-TJ-.15; L=1.35; p=np.mod(tau/L+u[:,0],1.); a=p*L; alive=tau-a>0; ph=u[:,1]*2*pi; pw=min(1,.5+max(0,tau)*.7); vz=(4.0+4.6*u[:,2])*pw; vh=.2+1.7*u[:,3]; V=np.stack([vh*np.cos(ph),vh*np.sin(ph),vz-7.5*a],1); P=np.stack([(.2+vh*a)*np.cos(ph),(.2+vh*a)*np.sin(ph),6.9+vz*a-3.75*a*a],1)
    alive&=P[:,2]>.05; s=np.where(alive,.014+.040*u[:,4]**2,1e-5); P=np.where(alive[:,None],P+B,[[0.,50,0]]); v,e=streaks(P,V,s,0*s,I1,.018); return v.reshape(-1,3),e
def cap(t):
    a=t-TCAP
    if a<0: return (0,0,6.98),(0,0,0)
    return (.55*a+.0,-1.5*a,6.98+7.2*a-.5*7.5*a*a),(5.5*a,2.2*a,0)
if __name__=="__main__":
    import time
    for f in (bub,ash,emb,foam,drops):
        for t in (.5,5,9.5,13,16,20,21.6,23,28.5):
            t0=time.time(); v,e=f(t); assert v.shape[0]==e.shape[0] and np.isfinite(v).all(),(f,t,v.shape,e.shape)
        print(f.__name__,v.shape,round(time.time()-t0,3))
