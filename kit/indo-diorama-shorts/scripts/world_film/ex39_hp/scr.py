from PIL import Image,ImageDraw,ImageFilter; import numpy as np
W,H=710,1500; y,x=np.mgrid[0:H,0:W]/1.; a=np.zeros((H,W,3)); 
for k,(c,w) in enumerate((((150,10,20),120),((90,6,14),200),((210,215,225),16))): d=np.abs(y-(430+k*150+190*np.sin(x/210+k*.9)+.35*x)); a+=np.exp(-(d/w)**2)[...,None]*np.array(c)*.55
im=Image.fromarray(np.clip(a+np.array([6,7,10]),0,255).astype(np.uint8)); d=ImageDraw.Draw(im); R=(205,20,32); Wt=(232,234,240); S=(96,102,116); B=(26,28,36)
cols=[R,Wt,S,B,B,S,R,Wt,Wt,B,S,R,S,R,Wt,B,B,Wt,R,S]
def icon(i,cx,cy,r=58):
    c=cols[i%20]; f=B if c==Wt else Wt; d.rounded_rectangle((cx-r,cy-r,cx+r,cy+r),28,fill=c); q=r*.46
    k=i%7
    if k==0: d.ellipse((cx-q,cy-q,cx+q,cy+q),outline=f,width=9)
    if k==1: d.polygon([(cx-q*.7,cy-q),(cx-q*.7,cy+q),(cx+q,cy)],fill=f)
    if k==2: [d.rounded_rectangle((cx-q,cy-q+j*q*.8,cx+q,cy-q+j*q*.8+8),4,fill=f) for j in range(3)]
    if k==3: [d.rounded_rectangle((cx-q+j*q*.75,cy+q-(j+1)*q*.6,cx-q+j*q*.75+14,cy+q),4,fill=f) for j in range(3)]
    if k==4: d.rounded_rectangle((cx-q,cy-q*.7,cx+q,cy+q*.7),10,outline=f,width=9); d.line((cx-q,cy-q*.6,cx,cy+q*.1,cx+q,cy-q*.6),fill=f,width=8)
    if k==5: d.ellipse((cx-q,cy-q,cx+q*.35,cy+q*.35),outline=f,width=9); d.line((cx+q*.2,cy+q*.2,cx+q,cy+q),fill=f,width=11)
    if k==6: d.polygon([(cx,cy-q*1.1),(cx+q*1.1,cy),(cx,cy+q*1.1),(cx-q*1.1,cy)],fill=f)
for r in range(6):
    for c in range(4):
        if r==5: continue
        icon(r*4+c,107+c*165,250+r*190)
d.rounded_rectangle((40,1290,670,1450),50,fill=(20,21,28)); [icon(j+3,125+j*153,1370,54) for j in range(4)]
d.ellipse((335,30,375,70),fill=(0,0,0)); im.save("scr.png")
