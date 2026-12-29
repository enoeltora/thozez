import cv2,sys
T=sys.argv[1:]; im=[cv2.imread(f'/home/claude/real/test/t_{float(t):05.2f}.png') for t in T]
while len(im)%6: im.append(im[0]*0)
cv2.imwrite('/home/claude/real/test/sh.jpg',cv2.vconcat([cv2.hconcat(im[i:i+6]) for i in range(0,len(im),6)]))
