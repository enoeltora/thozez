import cv2, numpy as np, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
F="/usr/share/fonts/truetype/google-fonts/ofl/"; W,H=1080,1920
def font(s,w=700):
    f=ImageFont.truetype(F+"montserrat/Montserrat[wght].ttf",s); f.set_variation_by_axes([w]); return f
D="#17131A"; C="#FFFFFF"; Y_="#FFFFFE"; I_="#FFFFFD"; ACC={C:"#FF3B48",Y_:"#FFB52E",I_:"#9AD4FF"}
# start, end, lines (*bold*), colour, small line
CAP=[(-1,.72,["Kenapa nyamuk"],C,None),(.72,2.3,["suka banget","*kakimu?*"],C,None),(2.4,3.68,["*Bakteri*","di kakimu"],Y_,"emas = bakteri, diperbesar"),(3.73,5.7,["memang bikin","*aroma yang memikat*"],I_,"titik merah = aroma"),
(5.85,6.8,["Tapi lihat."],C,None),(6.88,7.97,["Saat orang","*duduk,*"],C,None),(8.05,10.15,["hampir semua gigitan","*kena kaki*"],C,"titik merah = gigitan"),(10.26,11.55,["Begitu dia","*berbaring,*"],C,None),(11.61,12.75,["gigitannya","*menyebar*"],C,"titik merah = gigitan"),(12.8,14.4,["di sisi badan","*dekat lantai*"],C,"titik merah = gigitan"),
(14.52,15.25,["Ternyata,"],C,None),(15.33,16.9,["*nyamuk malaria*","di tes ini"],C,None),(16.98,19.0,["menggigit yang","*paling dekat lantai*"],C,None),(19.14,21.0,["Nyamuk demam berdarah","*beda*"],Y_,None),(21.09,23.08,["Dia lebih suka","*kepala dan bahu*"],Y_,"titik kuning = gigitan"),
(23.22,25.98,["PART 11: kenapa nyamuk","*kalah sama kipas?*"],C,None),(26.06,27.5,["*Follow*","biar nggak ketinggalan"],C,None),(27.58,40,["Kenapa nyamuk"],C,None)]
def layer(lines,col,small,acc):
    im=Image.new("RGBA",(W,420),(0,0,0,0)); d=ImageDraw.Draw(im); y=10
    for ln in lines:
        s=70
        while True:
            seg=[(p,i%2) for i,p in enumerate(ln.split("*")) if p]; ws=[d.textlength(p,font=font(s,850 if b else 550)) for p,b in seg]
            if sum(ws)<=930: break
            s-=2
        x=(W-sum(ws))/2
        for (p,b),w in zip(seg,ws): d.text((x,y+66-s),p,font=font(s,850 if b else 550),fill=acc if b else col); x+=w
        y+=86
    if small: f=font(32,550); d.text(((W-d.textlength(small,font=f))/2,y+22),small,font=f,fill=col)
    a=np.array(im); return a[...,2::-1].astype(np.float32),a[...,3:].astype(np.float32)/255
def shad(rgb,al,c):
    m=cv2.dilate(al[...,0],np.ones((25,45),np.uint8)); m=cv2.GaussianBlur(np.pad(m,((60,0),(0,0))),(0,0),26)[60:]; return (m*(.80))[...,None]
LY=[(a,b)+layer(l,c,s,ACC[c]) for a,b,l,c,s in CAP]; LY=[x+(shad(x[2],x[3],q[3]),0) for x,q in zip(LY,CAP)]; Y0=138
from grade import grade
def badge():
    f=font(34,800); w=430; im=Image.new("RGBA",(W,70),(0,0,0,0)); q=ImageDraw.Draw(im); x=(W-w)//2; q.rounded_rectangle((x,4,x+w,62),29,fill="#E01A2A"); q.text((W/2,33),"NYAMUK  ·  PART 10",font=f,fill="#FFFFFF",anchor="mm"); a=np.array(im); return a[...,2::-1].astype(np.float32),a[...,3:].astype(np.float32)/255
BR,BA=badge()
def frame(i):
    im=cv2.imread(f"frames/f_{i:04d}.jpg") if not TEST else cv2.imread(f"test/t_{i:04d}.jpg"); im=grade(cv2.resize(im,(W,H),interpolation=cv2.INTER_LANCZOS4)); t=i/30
    for a,b,rgb,al,sh,hc in LY:
        if a<=t<b:
            u=min(1,(t-a)/.2); v=min(1,(b-t)/.08); e=1-(1-u)**3; o=e*v
            if a==-1: o=v; e=1
            y=Y0+int(36*(1-e)); r=im[y:y+420].astype(np.float32)*(1-sh*o)+hc*sh*o; m=al*o; im[y:y+420]=(r*(1-m)+rgb*m).astype(np.uint8)
    o=min(1,max(0,(3.3-t)/.3)) if t<5 else min(1,max(0,(t-27.5)/.2))
    if o>0: r=im[52:122].astype(np.float32); m=BA*o; im[52:122]=(r*(1-m)+BR*m).astype(np.uint8)
    return im
TEST=len(sys.argv)>1
if __name__=="__main__":
    if len(sys.argv)>1:
        for x in sys.argv[1:]: cv2.imwrite(f"test/c_{int(x):04d}.jpg",frame(int(x)))
    else:
        p=subprocess.Popen("ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -i final.wav -c:v libx264 -preset veryfast -crf 17 -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart -t 27.9 48.mp4".split(),stdin=subprocess.PIPE)
        for i in range(837): p.stdin.write(cv2.cvtColor(frame(i),cv2.COLOR_BGR2RGB).tobytes())
        p.stdin.close(); print(p.wait())
