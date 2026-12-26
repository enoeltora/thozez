import cv2,glob,numpy as np,sys
f=sys.argv[1:]; I=[cv2.resize(cv2.imread(x),(432,768),interpolation=cv2.INTER_AREA) for x in f]; I+=[I[0]*0]*(-len(I)%8); cv2.imwrite("test/sheet.png",cv2.resize(np.vstack([np.hstack(I[i:i+8]) for i in range(0,len(I),8)]),None,fx=.6,fy=.6,interpolation=cv2.INTER_AREA))
