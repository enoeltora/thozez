cd /home/claude/ngiung; rm -f test/t_*; xvfb-run -a blender -b film.blend -P rend.py -- t ${P:-33} "$@" 2>&1 | grep -E "^FR|rror" | tail -4
python3 - <<'P'
import cv2,glob,numpy as np
from grade import grade,check
L=[]
for p in sorted(glob.glob("test/t_*.jpg")):
    i=grade(cv2.imread(p)); print(p[-8:-4],check(i)); i=cv2.resize(i,(300,533)); cv2.putText(i,"%.1f"%(int(p[-8:-4])/30),(8,28),0,.8,(0,255,0),2); L.append(i)
while len(L)%7: L.append(np.zeros_like(L[0]))
cv2.imwrite("test/sheet.jpg",np.vstack([np.hstack(L[i:i+7]) for i in range(0,len(L),7)]))
P
