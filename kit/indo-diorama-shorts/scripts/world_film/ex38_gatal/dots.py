# particle clouds as closed functions of time: saliva (gold), histamine (red), plasma (ice), red blood cells
import numpy as np
r=np.random.default_rng(7); ss=lambda x:(lambda u:u*u*(3-2*u))(np.clip(x,0,1)); mj=lambda x:(lambda u:u**3*(10-15*u+6*u*u))(np.clip(x,0,1))
zv=lambda x:-4.95+.30*np.sin(.7*x+.5); VR=.62
def wide(t): return .42*(ss((t-9.9)/1.2)*(1-ss((t-22.6)/1.0)))
CELLS=[((-2.15,-.15,-2.65),.95),((-1.5,-.1,-7.0),.78),((1.75,-.1,-7.15),.72)]
def sph(n): v=r.normal(size=(n,3)); return v/np.linalg.norm(v,axis=1)[:,None]
# receptors: front half of cell A
g=sph(4000); REC=[]
for v in g:
    if v[1]<.35 and all(np.dot(v,q)<.90 for q in REC): REC.append(v)
REC=np.array(REC[:44])
END=np.array([(.75,-.45,-1.55),(1.55,-.45,-1.35),(2.35,-.45,-1.45),(3.15,-.45,-1.75)])
def wob(t,ph,f=1.): return np.stack([np.sin(t*1.3*f+ph[:,0]*6.3),np.sin(t*1.1*f+ph[:,1]*6.3),np.sin(t*1.6*f+ph[:,2]*6.3)],1)
# ---- saliva
NS=260; sT=4.55+1.5*r.random(NS); sP=r.random((NS,3)); tip=np.array([.02,-.42,-2.35]); q=sph(NS)*(r.random(NS)**.5)[:,None]; sA=tip+q*np.array([1.25,.35,1.15])+np.array([-.25,-.12,-.35]); hit=np.arange(NS)<120; ci=r.integers(0,len(REC),NS); A0=np.array(CELLS[0][0]); sB=A0+REC[ci]*(CELLS[0][1]*1.24)+r.normal(size=(NS,3))*.035; sR=r.uniform(.034,.062,NS); sH=6.1+1.2*r.random(NS)
def sal(t):
    u=mj((t-sT)/1.0)[:,None]; p=tip*(1-u)+sA*u; p=p+wob(t,sP)*.05*u; v=(mj((t-sH)/1.0)*hit)[:,None]; m=np.sin(np.pi*v)*np.array([0,-.35,.25]); p=p*(1-v)+sB*v+m
    R=sR*ss((t-sT)/.15)*(1-ss((t-(10.5+2*sP[:,0]))/1.0)); return p,R
# ---- histamine
NH=1000; cell=np.where(np.arange(NH)<560,0,np.where(np.arange(NH)<780,1,2)); C=np.array([c for c,_ in CELLS])[cell]; CR=np.array([k for _,k in CELLS])[cell]; d=sph(NH); h0=C+d*(CR*(.35+.47*r.random(NH)**.6))[:,None]; hP=r.random((NH,3)); stay=(np.arange(NH)%7==0)
rel=np.where(cell==0,7.95+1.35*r.random(NH)**1.2,16.6+2.2*r.random(NH)); rel[stay]=99; dd=d.copy(); dd[:,1]=-abs(dd[:,1])*.6-.1; h1=C+dd*(CR*(1.35+.9*r.random(NH)))[:,None]
gk=np.where(cell==0,np.arange(NH)%2,2); xv=r.uniform(-2.7,2.3,NH); ang=r.uniform(.15*np.pi,.85*np.pi,NH)
tv=np.stack([xv,-.12-.80*np.abs(np.sin(ang+.5)),zv(xv)+.95*np.cos(ang*.9)],1); e_=END[r.integers(0,4,NH)]; tn=e_+sph(NH)*(.10+.30*r.random(NH)[:,None]); 
up=np.stack([r.uniform(-3,3,NH),r.uniform(-.75,-.25,NH),r.uniform(-4.3,-1.2,NH)],1); T2=np.where((gk==0)[:,None],tv,np.where((gk==1)[:,None],tn,up)); go=np.where(gk==0,9.1+1.2*r.random(NH),np.where(gk==1,10.8+2.0*r.random(NH),rel+.5+.5*r.random(NH))); dur=np.where(gk==1,1.9,1.5); hR=r.uniform(.045,.078,NH)
def his(t):
    u=mj((t-rel)/.75)[:,None]; p=h0*(1-u)+h1*u; v=mj((t-go)/dur)[:,None]*(rel<90)[:,None]; p=p*(1-v)+T2*v+np.sin(np.pi*v)*np.array([0,-.35,.3]); p=p+wob(t,hP)*(.012+.05*u)
    fade=(1-ss((t-(20.2+2.2*hP[:,1]))/.7)*(rel<90))*(1-ss((t-(11.6+1.6*hP[:,1]))/.6)*((gk==0)&(hP[:,2]<.72))); back=ss((t-24.2-hP[:,2])/1.); R=hR*fade
    k=(t>24.1)&(rel<90); p=np.where(k[:,None],h0+wob(t,hP)*.012,p); R=np.where(k,hR*back,R); return p,R
# ---- plasma leaking out of the vessel
NP=420; pT=10.75+1.9*r.random(NP); pP=r.random((NP,3)); x0=r.uniform(-2.4,2.4,NP); pA=np.stack([x0,-.25-.4*pP[:,0],zv(x0)+.45],1); x1=x0*.75+r.normal(size=NP)*.35; pB=np.stack([x1,-.22-.35*pP[:,1],-4.0+3.35*pP[:,2]*np.exp(-(x1/2.2)**2)],1); pR=r.uniform(.03,.06,NP)
def pla(t):
    u=mj((t-pT)/1.5)[:,None]; p=pA*(1-u)+pB*u+wob(t,pP)*.06*u; return p,pR*ss((t-pT)/.2)*(1-ss((t-(20.4+2*pP[:,0]))/.8))
# ---- red blood cells
NB=150; bx=r.uniform(-9,9,NB); br=np.sqrt(r.random(NB))*.66; ba=r.random(NB)*6.28; bs=r.uniform(.85,1.15,NB); bP=r.random((NB,3))
def rbc(t):
    n=np.round(bs*1.32*27.2/18)*18/27.2; x=(bx+9+n*t)%18-9; w=VR*(1+wide(t)*np.exp(-(x/3.2)**2)); a=ba+.35*np.sin(t*.9+bP[:,0]*6); p=np.stack([x,.10+br*w*np.cos(a),zv(x)+br*w*np.sin(a)],1)
    return p,np.stack([np.sin(t*1.1+bP[:,1]*6)*.9,np.cos(t*.8+bP[:,2]*6)*.9,bP[:,0]*6+t*.5],1)
