import numpy as np, cv2, glob, os
import global_land_mask as g
p=glob.glob(os.path.dirname(g.__file__)+"/*.npz")[0]; d=np.load(p); print(d.files,[d[k].shape for k in d.files]); m=d["mask"]; m=~m if m.mean()>.5 else m      # land = True
W,H=4096,2048; land=cv2.resize(m.astype(np.float32)[::1],(W,H),interpolation=cv2.INTER_AREA)
R=np.random.RandomState(3)
def fbm(o0,n,sx=1,sy=1):
    a=np.zeros((H,W),np.float32); am=1
    for o in range(n): k=o0*2**o; q=R.rand(max(2,int(k*sy)),max(2,int(2*k*sx))).astype(np.float32); q=np.c_[q,q[:,:1]]; z=cv2.resize(q,(W+W//q.shape[1],H),interpolation=cv2.INTER_CUBIC)[:,:W]; a+=am*z; am*=.55
    return (a-a.min())/(a.max()-a.min())
lat=np.linspace(90,-90,H)[:,None]*np.ones((1,W)); n1=fbm(5,6); n2=fbm(14,6); n3=fbm(40,5); al=np.abs(lat)+(n1-.5)*22
mix=lambda a,b,t: a*(1-t[...,None])+np.array(b,np.float32)*t[...,None]
s=lambda x,a,b: np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
c=np.ones((H,W,3),np.float32)*np.array((.060,.135,.045),np.float32)          # forest
c=mix(c,(.46,.33,.18),s(al,11,19)*(1-s(al,31,40))); c=mix(c,(.17,.20,.075),s(al,36,44)*(1-s(al,54,60))); c=mix(c,(.085,.12,.06),s(al,50,57)); c=mix(c,(.30,.27,.22),s(al,62,69)); c=mix(c,(.86,.89,.93),s(al,68,75))
lon=np.linspace(-180,180,W)[None,:]*np.ones((H,1)); wet=np.zeros((H,W))
for la,lo,sa,so in((33,-85,8,12),(27,112,8,11),(33,132,6,9),(-24,-52,9,10),(-28,152,9,4),(24,94,5,9),(-22,33,8,5),(43,5,6,14),(20,-92,5,6)): wet=np.maximum(wet,np.exp(-((lat-la)/sa)**2-((lon-lo)/so)**2))
c=mix(c,(.095,.165,.06),np.clip(wet**.8*(.45+.9*n2)*1.05,0,1)); c*=(.62+.75*n3[...,None])*(.75+.5*n2[...,None])
coast=cv2.GaussianBlur(land,(0,0),9); oc=np.ones((H,W,3),np.float32)*np.array((.006,.020,.060),np.float32); oc=mix(oc,(.020,.11,.17),np.clip(coast*2.2,0,1)); oc=mix(oc,(.80,.86,.92),s(np.abs(lat)+(n1-.5)*10,80,84))
L=cv2.GaussianBlur(land,(0,0),.7)[...,None]; col=oc*(1-L)+c*L; cv2.imwrite("col.png",np.uint8(np.clip(col,0,1)**(1/2.2)*255)[...,::-1])
h=land*(.35+.65*n2*n3*1.6); h=cv2.GaussianBlur(h,(0,0),1.2); cv2.imwrite("hgt.png",np.uint8(np.clip(h,0,1)*255)); np.save("land.npy",cv2.resize(cv2.GaussianBlur(land,(0,0),3),(720,360),interpolation=cv2.INTER_AREA)); cv2.imwrite("lnd.png",np.uint8(land*255))
# clouds with swirls, and long wind streaks
q=.62*fbm(9,6)+.38*fbm(4,3); X,Y=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32)); dx=(fbm(5,3)-.5)*420; dy=(fbm(5,3)-.5)*150
for k in range(16):
    cx,cy,rr,sg=R.randint(0,W),int(H*(.5+R.choice([-1,1])*R.uniform(.12,.33))),R.uniform(70,170),R.choice([-1,1]); ddx=(X-cx+W/2)%W-W/2; ddy=Y-cy; r=np.hypot(ddx,ddy); a=sg*3.2*np.exp(-(r/rr)**2); dx+=ddx*(np.cos(a)-1)-ddy*np.sin(a); dy+=ddx*np.sin(a)+ddy*(np.cos(a)-1)
cl=cv2.remap(q,(X+dx)%W,np.clip(Y+dy,0,H-1),cv2.INTER_LINEAR); a_,b_=np.percentile(cl,[60,97]); cl=np.clip((cl-a_)/(b_-a_),0,1)**1.4; e=np.clip(np.minimum(X,W-X)/60,0,1); cv2.imwrite("cld.png",np.uint8(cl*255)); st=fbm(26,5,.22,3.2); st=np.clip((st-.55)/.28,0,1); cv2.imwrite("stk.png",np.uint8(st*255)); cv2.imwrite("prev.jpg",cv2.resize(np.vstack([np.uint8(np.clip(col,0,1)**(1/2.2)*255)[...,::-1],cv2.merge([np.uint8(cl*255)]*3)]),(1024,1024)))
