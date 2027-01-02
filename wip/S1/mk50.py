import cv2, json, math, subprocess, sys, numpy as np
from PIL import Image
import hcomp as hc, kinetic as K
from film import film
from tden import tden
W=json.load(open("words.json")); S=json.load(open("seg.json")); w=lambda i:W[i][1]-.05; T=S[7][1]+.5; n=int(T*24); X,Y=72,330
def ph(a,b,lines,i1,big=True,tilt=(12,-26,3),y=Y,x=X):                    # words a..b appear on the voice, leave when word i1 starts
    at=[w(i) for i in range(a,b+1)]
    return dict(t0=at[0],t1=(w(i1)+.14 if i1 is not None else 99),x=x,y=y,at=at,tilt=tilt,lines=lines)
L=(-10,26,-3)
SC=[dict(t0=0,t1=2.72,x=X,y=Y,cover=True,lines=[("Kenapa matamu jadi",False,70),("merah",True,158),("di foto?",False,70)]),
 ph(6,10,[("Merah itu warna",False,66),("darahmu",True,172),("sendiri.",False,66)],11),
 ph(11,13,[("Di tempat",False,66),("gelap,",True,170)],14,tilt=L),
 ph(14,16,[("pupilmu membuka",False,66),("lebar.",True,176)],17),
 ph(17,18,[("Kilat",False,66),("menyala,",True,164)],19,tilt=L),
 ph(19,22,[("dan pupilmu telat",False,66),("menutup.",True,166)],23),
 ph(23,27,[("Cahayanya masuk",False,66),("ke belakang",False,66),("mata,",True,170)],28,tilt=L),
 ph(28,30,[("yang penuh",False,66),("darah.",True,176)],31),
 ph(31,35,[("Di situ ia memantul",False,66),("merah,",True,176)],36,tilt=L),
 ph(36,38,[("lurus ke",False,66),("kamera.",True,170)],39),
 ph(39,42,[("Tapi kalau",False,66),("pantulannya",False,66),("putih,",True,170)],43,tilt=L),
 ph(43,46,[("periksakan ke",False,66),("dokter mata.",True,150)],47),
 ph(47,51,[("Besok: kenapa",False,66),("mata kucing",False,66),("menyala?",True,164)],52,tilt=L),
 ph(52,52,[("Follow.",True,176)],None)]
# key word glides in slightly before it is spoken
for s in SC[1:]: 
    if len(s["at"])>1: s["at"]=[a if i<len(s["at"])-1 else a-.06 for i,a in enumerate(s["at"])]
def cam(t): return (9*math.sin(t*.8),6*math.sin(t*.6+1),2.2*math.sin(t*.5),1.4*math.sin(t*.6))
C={}
def ld(j):
    if not 0<=j<n: return None
    if j not in C: [C.pop(q) for q in list(C) if q<j-3]; C[j]=cv2.imread(f"frames/f_{j:05d}.png")
    return C[j]
def mk(i):
    m=cv2.imread(f"mask/m_{i:05d}.png",-1); return None if m is None else cv2.GaussianBlur(cv2.resize(m[...,3].astype(np.float32)/255,(1080,1920),interpolation=cv2.INTER_CUBIC),(0,0),1.6).clip(0,1)
def finish(a,i,t):
    im=Image.fromarray(K.draw(a[...,::-1],t,SC,cam,mk(i))); hc.text(im,"Thozez ID  /  50   \u00b7   Matamu 6",False,24,64,168,.85,med=True,shade=False); hc.text(im,"Ilustrasi",False,22,40,1862,.6,med=True,shade=False); return im
def frame(i): return finish(film(tden(*[ld(j) for j in (i-1,i,i+1)]),i),i,i/24)
if __name__=="__main__":
    a=sys.argv[1:]
    if a==["cov"]:
        from cov import check; check(SC,cam,mk)
    elif a and a[0]=="test":
        for s in a[1:]: s=float(s); i=int(s*24); finish(film(cv2.imread(f"test/t_{s:05.2f}.png")),i,s).resize((540,960),Image.LANCZOS).save(f"test/k_{s:05.2f}.png")
    elif a and a[0]=="part":                                         # part i0 i1 out: one silent chunk
        p=subprocess.Popen(f"ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 24 -i - -c:v libx264 -crf 17 -preset medium -threads 1 -pix_fmt yuv420p {a[3]}".split(),stdin=subprocess.PIPE)
        for i in range(int(a[1]),min(n,int(a[2]))): p.stdin.write(frame(i).tobytes())
        p.stdin.close(); print(p.wait())
    else: print(n,T)
