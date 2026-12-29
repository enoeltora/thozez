# all moving geometry of video 39 in phone centimetres: finger path, field arcs, signal pillars, lit wires
import numpy as np, math
T=25.6; PI=.45; NX,NY=14,32; X=(np.arange(NX)-6.5)*PI; Y=(np.arange(NY)-15.5)*PI; ZG=.06; ZT=.15; P1=np.array([.225,-.675])
def mj(u): u=min(1.,max(0.,u)); return u*u*u*(10-15*u+6*u*u)
def npmj(u): u=np.clip(u,0,1); return u**3*(10-15*u+6*u*u)
def drag(u): s=mj((u+1.1)/3.0); return -1.9+3.3*s, .9*math.sin(2*math.pi*s)+.1
def finger(t):                                     # x, y, height above the glass
    if t<8 or t>21.8:
        u=t if t<8 else t-T; x,y=drag(u); a=mj((u-1.75)/1.1); b=mj((u-3.4)/1.5); return x+7*b, y+1.5*b, .95*a+.10*a*math.sin(2.2*u)+4*b+.0
    a=1-mj((t-10.2)/1.7); b=mj((t-10.6)/1.6)
    x,y=P1; r=mj((t-18.2)/.7); q=(t-18.2)*1.9; x+=r*(1.9*math.sin(q)); y+=r*(2.0*(1-math.cos(q))*.9)
    return x+6*a, y+1.2*a, .40+2.2*(1-b)+2*a-.40*mj((t-14.2)/.7)
def near(t): return math.exp(-max(0,finger(t)[2])/1.3) if 9<t<21.8 else 0.
# ---- wires: list of (kind, index, path)
def tubes(P,R):                                    # P (n,k,3) -> square tubes
    d=np.gradient(P,axis=1); d/=np.linalg.norm(d,axis=-1,keepdims=True)+1e-9; up=np.zeros_like(d); up[...,0]=.31; up[...,1]=.95; a=np.cross(d,up); a/=np.linalg.norm(a,axis=-1,keepdims=True)+1e-9; b=np.cross(d,a); R=R[...,None]
    return np.stack([P+a*R,P+b*R,P-a*R,P-b*R],2)
def tfaces(n,k):
    F=[]
    for i in range(n):
        for j in range(k-1):
            o=(i*k+j)*4
            for q in range(4): F.append((o+q,o+(q+1)%4,o+4+(q+1)%4,o+4+q))
    return F
K=11; ROWS=[j for j in range(NY) if abs(Y[j]-P1[1])<3.4]
ND=np.array([(x,Y[j]) for j in ROWS for x in X]); Q=[(sx,sx,l) for sx in (-1,1) for l in (0,1)]
AN=np.repeat(ND,len(Q),0); AQ=np.tile(np.array(Q,float),(len(ND),1)); S=np.linspace(0,1,K)[None,:]
def arcs(t):
    g=npmj((t-7.1-np.linalg.norm(AN-P1,axis=1)*.28)/.7)*(1-npmj((t-14.3)/.6))*np.exp(-(np.linalg.norm((AN-P1)*[1.,.8],axis=1)/2.0)**4); l=AQ[:,2]; r=.10+.075*l; h=(.20+.20*l)*(1+.07*np.sin(5*t+AN[:,0]*3+AN[:,1]*2))*g
    fx,fy,fh=finger(t); fp=np.array([fx,fy]); d=np.linalg.norm(AN-fp,axis=1); w=npmj(np.exp(-(d/1.0)**2)*near(t)*1.9)*np.where(l==1,1.,.35*(d<.45))
    c=np.pi*S; A=np.stack([AN[:,:1]+AQ[:,:1]*r[:,None]*(np.cos(c)+1)/2,AN[:,1:]+AQ[:,1:2]*r[:,None]*(1-np.cos(c))/2,ZG+.03+np.sin(c)*h[:,None]],-1)
    e=fp+(AN-fp)*.62; ze=ZT+max(0,fh)+.02+(np.linalg.norm(e-fp,axis=1)**2)/1.7; s=S; B=np.stack([AN[:,:1]+AQ[:,:1]*r[:,None]*(1-s)**2+(e[:,:1]-AN[:,:1])*s**2,AN[:,1:]+(e[:,1:]-AN[:,1:])*s**2+AQ[:,1:2]*.05*np.sin(c),ZG+.03+(ze[:,None]-ZG-.03)*s**.8],-1)
    P=A+(B-A)*w[:,None,None]; R=(.0052+.0065*w)[:,None]*np.ones_like(S)*np.clip(g*3,0,1)[:,None]; V=tubes(P,R)
    fl=.65+.35*np.sin(2*np.pi*(S*1.2-t*1.1+AN[:,:1]*.7)); E=(1.15+2.4*w)[:,None]*fl*g[:,None]
    ex=lambda a:np.repeat(a.reshape(-1),4); return V.reshape(-1,3),ex(E),ex(np.repeat(np.clip(w*1.5,0,1)[:,None],K,1))
GN=np.array([(x,y) for y in Y for x in X])
BX=np.array([(sx,sy,sz) for sz in (0,1) for sy in (-1,1) for sx in (-1,1)],float); BF=[(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)]
def pillars(t):
    fx,fy,fh=finger(t); d=np.linalg.norm(GN-np.array([fx,fy]),axis=1); D=np.exp(-(d/.78)**2)*near(t); rise=npmj((t-14.5-np.linalg.norm(GN-P1,axis=1)*.10)/.8)*(1-npmj((t-20.9-0*d)/.6))
    H=.86*rise*(1-.93*D)*(1+.025*np.sin(3*t+GN[:,0]*4+GN[:,1]*3)); H=np.maximum(H,.012*rise); w=.125*np.clip(rise*4,0,1)
    V=np.concatenate([np.stack([GN[:,0,None]+BX[None,:,0]*w[:,None],GN[:,1,None]+BX[None,:,1]*w[:,None],ZG+.02+BX[None,:,2]*H[:,None]],-1)],0); r=np.clip((D-.12)*1.5,0,1); lk=npmj((t-17.1)/.5)*(1-npmj((t-18.3)/.5)); low=np.exp(-(d/.28)**2)*lk
    E=(.05+2.3*r+3.*low)[:,None]*np.where(BX[None,:,2]>0,1.,.25); return V.reshape(-1,3),E.reshape(-1),np.repeat(np.clip(r*5,0,1),8)
def wires(t,kind,idx,s):                          # brightness and redness of every wire vertex; s = distance along the wire
    fx,fy,_=finger(t); pos=np.where(kind==0,X[np.clip(idx,0,NX-1)],Y[np.clip(idx,0,NY-1)]); f=np.where(kind==0,fx,fy); op=mj((t-4.3)/1.2)*(1-mj((t-21)/.6)); e=.20*op*np.ones(len(idx))
    wv=np.exp(-(((s*.12+idx*.03-t*.55)%1-.5)/.035)**2); e=e+1.0*op*wv*(1 if t<14.6 else .4)
    sc=mj((t-16.3)/.2)*(1-mj((t-17.25)/.2)); yy=-7.2+14.4*(((t-16.3)/.5)%1); e=e+sc*np.where(kind==1,3.*np.exp(-((pos-yy)/.25)**2),0)
    lk=mj((t-17.1)/.35)*(1-mj((t-20.7)/.4)); m=np.exp(-((pos-f)/.24)**2)*lk; pu=.6+.4*np.sin(s*2.2-t*9); return e*(1-m)+3.2*m*pu,np.clip(m*2,0,1)
def trail(t,ut):                                   # ut = time at which the finger passed each vertex
    u=t if t<8 else t-T; a=u-ut; return np.where((a>0)&(t<8 or t>21.8),np.exp(-a/1.0),0)*3.*(1-mj((u-2.0)/1.4))
