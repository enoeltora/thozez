import cv2,sys
a,b,k,o=sys.argv[1:]; cv2.imwrite(o,cv2.addWeighted(cv2.imread(a),1-float(k),cv2.imread(b),float(k),0))
