# calm the shimmer of low-sample frames: neighbours are moved onto this frame, averaged only where they agree
import cv2,numpy as np
_d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST); _g=None
def tden(prev,cur,nxt):
    global _g
    h,w=cur.shape[:2]
    if _g is None: _g=np.dstack(np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32)))
    c=cv2.GaussianBlur(cv2.cvtColor(cur,cv2.COLOR_BGR2GRAY),(0,0),1.2); cb=cv2.GaussianBlur(cur,(0,0),1.5); acc=cur.astype(np.float32); ws=np.ones((h,w,1),np.float32)
    for o in(prev,nxt):
        if o is None: continue
        g=cv2.GaussianBlur(cv2.cvtColor(o,cv2.COLOR_BGR2GRAY),(0,0),1.2); m=_g+_d.calc(c,g,None); q=cv2.remap(o,m[...,0],m[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); df=cv2.absdiff(cv2.GaussianBlur(q,(0,0),1.5),cb).max(2).astype(np.float32); k=np.clip(1-(df-5)/16,0,1)[...,None]*.9; acc+=q*k; ws+=k
    return np.uint8(np.clip(acc/ws+.5,0,255))
