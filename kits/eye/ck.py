import sys,shutil,os; sys.path.insert(0,'.'); T=sys.argv[1:]; sys.argv=['x']; os.makedirs('tf',exist_ok=True)
import comp,cv2,numpy as np
from PIL import Image
o=comp.ld if hasattr(comp,'ld') else None; mp={int(float(t)*24):f"framesp/f_{int(float(t)*24):05d}.png" for t in T}
def ld(j): k=min(mp,key=lambda q:abs(q-j)); return Image.open(mp[k]).convert('RGB')
comp.ld=ld; im=[cv2.resize(np.asarray(comp.frame(int(float(t)*24)))[...,::-1],(432,768),interpolation=cv2.INTER_AREA) for t in T]
while len(im)%6: im.append(im[0]*0)
cv2.imwrite('test/k.jpg',cv2.vconcat([cv2.hconcat(im[i:i+6]) for i in range(0,len(im),6)]))
