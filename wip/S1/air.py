# air dots: a real flow field (source sheet in front of the moving plate, sink sheet behind), dots are carried by it. -> air.npz
import numpy as np
FPS=30; T=28.4; NF=round(T*FPS); ss=lambda x:(lambda u:u*u*(3-2*u))(np.clip(x,0,1)); cl=lambda x:np.clip(x,0,1)
BX,CX=11.,-11.; PX=(-1.98,1.98)
# hand heights: A world (0..3.4, 20.3..end), B world (3..14)
def zA(t):
    if t<5:  u=cl((t+.45)/.95); return 9.2-5.0*u**1.5 if t<.5 else 4.2-.95*(1-np.exp(-(t-.5)*8.3))-.05*(t-.5)
    if t<24: u=cl((t-20.9)/2.7); return 8.8-5.6*ss(u)**1.0
    if t<27.2: return 3.2+2.2*ss((t-24.0)/1.1)
    a=9.2-5.0*(.45/.95)**1.5; u=(t-27.2)/1.2; hi=9.3; return 5.4+(hi-5.4)*ss(u/.62) if u<.62 else hi+(a-hi)*((u-.62)/.38)**1.9
def zB(t): u=t-3.3; return 9.-1.18*np.clip(u,0,99)*1.0+0
def zP(k,t):          # swatters: 0 solid, 1 with holes
    t0,d=((13.9,1.9),(16.75,1.9))[k]; u=cl((t-t0)/(d+.45)); return 6.9-4.3*u*u*u*(10-15*u+6*u*u)
def sheet(hx,hy,n=9,m=5): X,Y=np.meshgrid(np.linspace(-hx,hx,n),np.linspace(-hy,hy,m)); return np.stack([X.ravel(),Y.ravel()],1)
def disc(R,n=48): i=np.arange(n)+.5; r=R*np.sqrt(i/n); a=i*2.39996; return np.stack([r*np.cos(a),r*np.sin(a)],1)
def field(p,c,pts,U,dl=1.3,e=.45,k=1.):     # velocity at p; plate centre c, moving with U along -z (U>0 = down)
    o=np.zeros_like(p)
    for sg,dz in ((1,-.35),(-1,dl)):
        d=p[:,None,:]-(np.concatenate([pts,np.full((len(pts),1),dz)],1)+c)[None]; r=(d*d).sum(-1)+e*e; o+=sg*(d/r[...,None]**1.5).sum(1)
    return o*U*k
def norm(pts): return 1/abs(field(np.array([[0,0,-.55]]),np.zeros(3),pts,1.)[0,2])
SH=sheet(3.0,1.3); DS=disc(1.75); KH,KD=norm(SH),norm(DS)
if __name__=="__main__":
    g=np.random.default_rng(3); N=3600; pos=np.zeros((NF,N,3),np.float32); vel=np.zeros_like(pos); rad=np.zeros((NF,N),np.float32); R=.018+.030*g.random(N)**2
    def run(f0,f1,home,cen,pts,kn,k=1.,hole=False,off=0,fin=.35,fout=.35,ext=(3.3,1.5)):
        p=home.copy(); n=len(p); ph=g.random((n,3))*6.28
        for f in range(f0,f1):
            for s in range(2):
                t=(f+s/2)/FPS; h=1/60; c=cen(t); U=-(cen(t+1e-3)-c)[2]/1e-3; v=field(p,c,pts,U,k=kn*k); sp=np.linalg.norm(v,axis=1,keepdims=True); v*=np.minimum(1,1.35*abs(U)/(sp+1e-6))
                wk=np.exp(-((p[:,2]-c[2]-1.2)/1.3)**2)*np.exp(-(((p[:,0]-c[0])/ext[0])**2)**2)*abs(U)*.35; v+=wk[:,None]*np.stack([np.sin(p[:,2]*2.1+ph[:,0]+t*3),np.cos(p[:,0]*1.9+ph[:,1]),np.sin(p[:,0]*2.3+ph[:,2]+t*2)],1)
                q=p+v*h
                if not hole:
                    c2=cen(t+h); i=(abs(q[:,0]-c[0])<ext[0])&(abs(q[:,1]-c[1])<ext[1])&(q[:,2]>c2[2]-.6)&(p[:,2]<c[2]+.1); q[i,2]=c2[2]-.6
                p=q
            if f<0: continue
            p2=p+.03*np.sin(ph+f/FPS*np.array([1.3,1.1,1.7])); j=slice(off,off+n); pos[f,j]=p2; vel[f,j]=v; rad[f,j]=R[j]*ss((f-f0)/FPS/fin)*ss((f1-f)/FPS/fout)*(ss((p2[:,2]+.35)/.5) if n==1500 else 1)
    U_=lambda n,a,b:g.uniform(a,b,(n,3))
    A=lambda t:np.array([0.,0.,zA(t)]); B=lambda t:np.array([BX,0.,zB(t)])
    run(-14,round(3.4*30),U_(2400,(-5,-2.6,-2),(5,2.2,11)),A,SH,KH,fin=.2)
    run(round(3.0*30),round(14.1*30),U_(3600,(BX-5,-2.4,-10),(BX+5,2.,10.5)),B,SH,KH)
    # hand over the shared slots: A keeps the first 2400 until 3.4 s, so B fades in from 3.4
    f0=round(3.4*30)
    for k in (0,1): run(round(13.5*30) if 0 else round(14.1*30)-14,round(20.75*30),U_(1500,(CX+PX[k]-2.,-1.9,-1.5),(CX+PX[k]+2.,1.9,8.6)),(lambda t,k=k:np.array([CX+PX[k],0.,zP(k,t)])),DS,KD,k=(1.,.28)[k],hole=k==1,off=1500*k,ext=(1.7,1.7),fin=.3)
    run(round(20.3*30)+13,round(27.0*30),U_(2400,(-5,-2.6,-2),(5,2.2,11)),A,SH,KH)
    run(round(27.0*30),NF,U_(2400,(-5,-2.6,-2),(5,2.2,11)),A,SH,KH,fin=.6,fout=.01)
    np.savez("air.npz",pos=pos,vel=vel.astype(np.float16),rad=rad); print("air",np.abs(vel).max(),KH,KD)
