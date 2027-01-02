# head, ear, foot as smooth signed distance fields -> meshes. 1 unit = 1 cm. Face looks to -x, camera side = -y, ear canal at (0,-7.3,0)
import numpy as np
from skimage.measure import marching_cubes
from scipy.ndimage import gaussian_filter
V=lambda *a:np.array(a,np.float32)
def grid(x,y,z,h): X,Y,Z=[np.arange(a,b,h,dtype=np.float32) for a,b in (x,y,z)]; return np.stack(np.meshgrid(X,Y,Z,indexing="ij"),-1),V(x[0],y[0],z[0])
def ell(c,r,rot=0.):     # rot about y
    p=G-V(*c); s,k=np.sin(rot),np.cos(rot); q=np.stack([p[...,0]*k-p[...,2]*s,p[...,1],p[...,0]*s+p[...,2]*k],-1)/V(*r); n=np.sqrt((q*q).sum(-1))+1e-6; return (n-1)*n/(np.sqrt(((q/V(*r))**2).sum(-1))+1e-6)
def cap(a,b,ra,rb): a,b=V(*a),V(*b); ab=b-a; u=np.clip(((G-a)@ab)/(ab@ab),0,1); d=G-(a+u[...,None]*ab); return np.sqrt((d*d).sum(-1))-(ra+(rb-ra)*u)
def smin(a,b,k): q=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-q)+a*q-k*q*(1-q)
sub=lambda a,b,k:-smin(-a,b,k)
def tube(P,R,k=.12):
    f=None
    for i in range(len(P)-1): c=cap(P[i],P[i+1],R[i],R[i+1]); f=c if f is None else np.minimum(f,c)
    return f
def spl(K,n):
    K=np.array(K,float); o=[]; m=len(K)-1
    for i in range(n+1):
        x=i/n*m; j=min(int(x),m-1); f=x-j; a,b,c,d=K[max(j-1,0)],K[j],K[j+1],K[min(j+2,m)]; o.append(.5*((2*b)+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f**3))
    return np.array(o)
def out(n,d,h,o,sg): d=gaussian_filter(d,sg); v,f,_,_=marching_cubes(d,0,spacing=(h,)*3); v=v+o; np.savez(n,v=v.astype(np.float32),f=f); print(n,v.shape,v.min(0).round(1),v.max(0).round(1),flush=True)
import sys; what=sys.argv[1:] or ["head","ear","foot","body"]
if "head" in what:
    h=.13; G,o=grid((-14,12),(-22,22),(-30,15),h) if 0 else grid((-14,13),(-10,10),(-27,15),h); G=G.copy(); A=np.abs(G[...,1]); G0=G; G=G.copy(); G[...,1]=A   # mirror
    d=ell((1.0,0,4.3),(9.3,7.3,8.6),.10); d=smin(d,ell((-3.6,0,4.2),(6.3,6.3,6.6)),1.6)                      # cranium, forehead
    d=smin(d,ell((-4.4,0,-2.2),(5.6,5.5,6.6)),1.8)                                                              # midface
    d=smin(d,cap((-.8,5.3,-3.6),(-7.4,1.7,-8.3),1.35,1.35),1.7); d=smin(d,ell((-6.6,0,-6.2),(3.5,3.6,3.6)),1.5)       # jaw line, mouth block
    d=smin(d,ell((-8.6,0,-8.3),(1.75,1.9,1.5)),1.1); d=smin(d,ell((-6.6,3.7,-1.1),(2.3,2.0,1.5)),1.3)          # chin, cheekbone
    d=smin(d,cap((-9.3,.6,3.55),(-7.6,4.4,3.7),.75,.6),1.0)                                                    # brow
    d=sub(d,ell((-9.7,3.1,1.75),(1.5,1.75,1.25)),1.1); d=smin(d,ell((-7.45,3.1,1.5),(1.62,1.78,1.42)),.35)             # socket, lid over the ball
    d=smin(d,cap((-9.6,0,2.3),(-11.7,0,-1.75),.62,.80),.75); d=smin(d,ell((-11.85,0,-2.1),(.98,.95,.85)),.5); d=smin(d,ell((-10.35,1.15,-2.45),(1.0,.72,.78)),.45)   # nose
    d=sub(d,ell((-10.95,.62,-3.0),(.62,.33,.55)),.18)                                                            # nostril
    d=smin(d,ell((-9.95,0,-4.75),(.95,2.1,.62)),.45); d=smin(d,ell((-9.75,0,-5.95),(.95,1.9,.68)),.40)         # lips
    d=sub(d,cap((-10.9,0,-5.32),(-9.0,2.6,-5.35),.16,.10),.16); d=sub(d,ell((-10.3,0,-7.0),(.9,1.6,.45)),.6)
    n=cap((2.4,0,-4),(3.6,0,-24),5.0,5.3); n=smin(n,cap((2.8,5.0,-3.5),(-.4,2.2,-25),1.0,.9),2.0); n=smin(n,ell((-2.2,0,-13.4),(.9,.8,1.3)),1.6); d=smin(d,n,1.7)
    d=sub(d,cap((-8.9,2.0,2.45),(-7.8,4.5,2.55),.10,.08),.25)
    d=sub(d,ell((-.3,7.6,-.2),(1.2,1.3,1.5)),.5)
    d=gaussian_filter(d,.9); u=np.clip((G[...,1]-3.1)/1.42,-1,1); w=1-u*u; up=1.62+.60*w**.8-.10*u; lo=1.52-.42*w-.02*u; al=np.maximum(np.maximum(G[...,2]-up,lo-G[...,2]),np.maximum(np.abs(G[...,1]-3.1)-1.42,G[...,0]+7.5)); d=sub(d,al,.10); d=gaussian_filter(d,.45); np.savez("/tmp/hd.npz",d=d,o=o,h=h); out("head.npz",d,h,o,0)
if "ear" in what:   # local: x back, z up, y outward = -y; w = height above the head
    h=.042; G,o=grid((-3.4,3.8),(-3.0,2.6),(-4.4,4.5),h); G=G.copy(); T=lambda P,w0=0.:[(u,-(w+w0+.30*(u+1.1)),z) for u,z,w in P]
    hx=T([(.55,-.05,.10),(-.25,.28,.28),(-.95,.75,.55),(-1.25,1.55,.75),(-.95,2.55,.88),(-.05,3.22,.95),(1.05,3.10,.98),(1.88,2.25,.98),(2.05,1.05,.92),(1.78,-.10,.80),(1.42,-1.10,.66),(1.05,-1.95,.52)]); H=spl(hx,46); R=np.interp(np.linspace(0,1,47),[0,.12,.3,.6,.85,1],[.10,.21,.30,.33,.27,.20])
    d=tube(H,R)
    # base dish (thin plate following the helix) and lobe
    pl=ell((.42,-.80,.75),(1.62,.26,2.45),-.18); 
    q=G.copy(); G[...,1]=G[...,1]+.30*(G[...,0]-.42); pl=ell((.42,-.78,.75),(1.66,.24,2.50),-.14); lb=ell((.18,-.62,-2.35),(.92,.34,1.10),-.15); lb2=ell((-.55,-.35,-1.55),(.50,.42,.95),-.1); G=q
    d=smin(d,pl,.22); d=smin(d,smin(lb,lb2,.4),.42)
    ah=T([(.30,-1.62,.66),(.92,-1.02,.80),(1.18,-.15,.92),(1.13,.70,.98),(.82,1.45,.98)]); d=smin(d,tube(spl(ah,20),np.linspace(.20,.27,21)),.26)
    for P in ([(.82,1.45,.98),(.55,2.05,.90),(.15,2.50,.80)],[(.82,1.45,.98),(.20,1.55,.84),(-.50,1.45,.66)]): d=smin(d,tube(spl(T(P),10),np.linspace(.25,.13,11)),.26)
    q=G.copy(); G[...,1]=G[...,1]+.30*(G[...,0]-.42)
    con=ell((.18,-1.02,-.42),(.98,.92,1.02),-.12); cym=ell((-.12,-1.12,.78),(.78,.42,.34),-.2); d=sub(d,con,.24); d=sub(d,cym,.18); G=q
    bk=ell((.0,.10,-.2),(1.65,.55,2.5)); d=smin(d,sub(bk,ell((.1,-.55,-.4),(.92,.75,1.0)),.2),.25); 
    d=smin(d,tube(T([(-1.15,.25,.35),(-1.02,-.35,.55),(-.98,-.95,.40)]),[.26,.36,.24]),.34); d=smin(d,ell((-.72,-1.02,-.40),(.30,.26,.42)),.25)   # tragus
    d=smin(d,ell((.36,-.98,-1.55),(.42,.30,.26),-.3),.25)                                                                          # antitragus
    from scipy.ndimage import map_coordinates
    Z=np.load("/tmp/hd.npz"); q=(G+V(0,-6.55,0)-Z["o"])/float(Z["h"]); hd=map_coordinates(Z["d"],np.moveaxis(q,-1,0),order=1,mode="nearest"); d=smin(d,hd,.45)
    d=sub(d,cap((-.35,-.35,-.28),(-.75,.8,-.15),.40,.34),.16)                                                                       # canal
    d=smin(d,tube(T([(1.86,2.1,1.14),(2.03,1.2,1.10)]),[.20,.18]),.2)
    e=np.maximum(np.abs(G[...,0]-.2)-3.0,np.abs(G[...,2])-3.9); w=np.clip(-e/.5,0,1); d=gaussian_filter(d,1.3); d=d*w+hd*(1-w); out("ear.npz",d,h,o,0)
if "foot" in what:  # heel at x=+7, toes at x=-17; sole z=0; inner side towards the camera (-y)
    h=.13; G,o=grid((-19,11),(-7,7),(-.8,24),h); G=G.copy()
    d=ell((4.6,.1,2.7),(3.5,2.9,2.9)); d=smin(d,cap((3.0,0,5.5),(3.4,.2,26),3.0,4.1),2.0); d=smin(d,cap((2.2,-.2,6.6),(-7.5,-.5,3.0),2.8,1.9),2.0); d=smin(d,cap((-.5,1.2,2.6),(-8.5,2.3,1.6),2.0,1.5),1.4)
    d=smin(d,ell((-8.6,-1.9,1.9),(2.7,2.0,1.9)),1.2); d=smin(d,ell((-7.6,1.9,1.5),(3.0,2.3,1.5)),1.2)
    d=smin(d,ell((2.4,-3.0,6.9),(1.35,.9,1.35)),.9); d=smin(d,ell((2.9,3.2,6.2),(1.3,.9,1.3)),.9); d=sub(d,ell((-1.4,-3.8,.3),(4.2,2.3,1.5)),1.5); d=smin(d,cap((6.4,0,5.5),(5.6,0,14),1.0,1.1),1.3)
    for y,x0,x1,r in ((-2.25,-10.6,-14.2,1.12),(-.35,-10.6,-14.5,.78),(1.05,-10.2,-13.7,.72),(2.25,-9.6,-12.6,.68),(3.3,-8.8,-11.3,.64)):
        m=(x0+x1)/2-.4; t=tube([(x0+2.2,y*.93,1.75),(m,y,2.0*(.9 if y>-2 else .85)),(x1+.75,y,r+.03),(x1,y,r*.86)],[r*1.0,r*.82,r*.98,r*.80]); d=smin(d,t,.42)
    for y,x1,r in ((-2.25,-14.2,1.12),(-.35,-14.5,.78),(1.05,-13.7,.72),(2.25,-12.6,.68),(3.3,-11.3,.64)): d=sub(d,ell((x1+.05,y,r*1.86),(r*.62,r*.66,r*.20),-.35),.07)
    d=np.maximum(d,-(G[...,2]-.03)); out("foot.npz",d,h,o,.8)

if "body" in what:
    h=.42; G,o=grid((-17,22),(-28,28),(-62,-14),h); G=G.copy(); G[...,1]=np.abs(G[...,1])
    d=ell((3.5,0,-42),(10.5,16.5,24)); d=smin(d,cap((3.8,0,-21),(4.5,17.5,-27),4.6,5.2),4.); d=smin(d,cap((4.5,18.5,-28),(3.5,21.5,-60),5.2,4.2),2.5); d=smin(d,cap((2.8,0,-17.6),(3.6,0,-24),5.9,7.2),2.5)
    d=sub(d,cap((2.4,0,-12),(2.9,0,-19.5),5.75,5.55),.3); d=d+.16*np.sin(G[...,2]*.55+G[...,0]*.35+1.5*np.sin(G[...,1]*.3))*np.clip((-G[...,2]-24)/8,0,1); out("body.npz",d,h,o,.8)
