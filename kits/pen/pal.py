import cv2,sys,numpy as np
for p in sys.argv[1:]:
    im=cv2.imread(p)[...,::-1][::3,::3].reshape(-1,3).astype(int); l=im@[.2126,.7152,.0722]; m=im.max(1); s=np.where(m>0,(m-im.min(1))/np.maximum(m,1),0); q=(im>>5)@[64,8,1]; hx=lambda a:'#%02x%02x%02x'%tuple(np.round(a.mean(0)).astype(int)) if len(a) else '-'
    u,c=np.unique(q,return_counts=True); o=np.argsort(-c)[:7]; print(p,'L%d/%d/%d'%tuple(np.percentile(l,[5,50,95])),'S%.2f'%s.mean(),'sh',hx(im[l<50]),'hi',hx(im[l>190]),*[hx(im[q==u[i]])+str(round(100*c[i]/len(q))) for i in o])
