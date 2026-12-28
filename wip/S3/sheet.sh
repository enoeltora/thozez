cd /home/claude/uang; rm -f test/t_*; xvfb-run -a blender -b film.blend -P rend.py -- t ${P:-33} "$@" 2>&1 | grep -E "^FR|rror" | tail -4; ls test/t_*.jpg | wc -l
montage test/t_*.jpg -label '%f' -tile 6x -geometry 300x+4+4 -background '#444' test/sheet.jpg 2>/dev/null || python3 - <<'P'
import cv2,glob,numpy as np
L=[]
for p in sorted(glob.glob("test/t_*.jpg")): i=cv2.resize(cv2.imread(p),(300,533)); cv2.putText(i,"%.1f"%(int(p[-8:-4])/30),(8,28),0,.8,(0,255,0),2); L.append(i)
while len(L)%6: L.append(np.zeros_like(L[0]))
cv2.imwrite("test/sheet.jpg",np.vstack([np.hstack(L[i:i+6]) for i in range(0,len(L),6)]))
P
