# film finish: halation, gentle lens softness at the borders, cool shadows / warm highlights, vignette, fine grain
import cv2,numpy as np
_c={}
def film(im,seed=0,up=(1080,1920)):
    a=cv2.resize(im,up,interpolation=cv2.INTER_LANCZOS4); W,H=up
    if 'v' not in _c:
        y,x=np.mgrid[0:H,0:W].astype(np.float32); q=np.hypot((x-W/2)/(W*.78),(y-H/2)/(H*.72)); v=np.clip(1-.62*np.clip(q-.28,0,2)**1.7,0,1); _c['v']=cv2.merge([np.uint8(v*255)]*3)
        g=np.random.default_rng(1).normal(0,1,(H+200,W+200)).astype(np.float32); _c['g']=cv2.GaussianBlur(g,(0,0),.8)
        t=np.arange(256)/255.; cur=t+.055*np.sin((t-.5)*2*np.pi)*-1*-1; s=lambda k:np.uint8(np.clip(k,0,1)*255); base=np.clip(t**1.04,0,1); sh=(1-t)**3; hi=t**2.2; _c['l']=np.dstack([s(base+.020*sh-.030*hi),s(base+.006*sh-.004*hi),s(base-.004*sh+.012*hi)])
    q=cv2.resize(a,(W//4,H//4),interpolation=cv2.INTER_AREA); hot=cv2.subtract(q,(150,150,150)); b=cv2.addWeighted(cv2.GaussianBlur(hot,(0,0),7),.75,cv2.GaussianBlur(hot,(0,0),28),.75,0); b=cv2.multiply(b,(1.05,.95,1.0,0)); a=cv2.add(a,cv2.multiply(cv2.resize(b,(W,H)),(.55,.55,.55,0)))
    a=cv2.addWeighted(a,1.35,cv2.GaussianBlur(a,(0,0),1.6),-.35,0); a=cv2.LUT(a,_c['l']); a=cv2.multiply(a,_c['v'],scale=1/255)
    r=np.random.default_rng(seed); oy,ox=r.integers(0,200,2); g=_c['g'][oy:oy+H,ox:ox+W]; n=np.int16(np.rint(g*2.4))[...,None]; return np.uint8(np.clip(a.astype(np.int16)+n,0,255))
if __name__=="__main__":
    import sys; [cv2.imwrite(p[:-4]+'_f.png',film(cv2.imread(p))) for p in sys.argv[1:]]
