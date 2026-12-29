import cv2, numpy as np, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
F="/usr/share/fonts/truetype/google-fonts/ofl/"; W,H=1080,1920
def font(s,w=700):
    f=ImageFont.truetype(F+"montserrat/Montserrat[wght].ttf",s); f.set_variation_by_axes([w]); return f
D="#17131A"; C="#FFFFFF"; Y_="#FFFFFE"; I_="#FFFFFD"; ACC={C:"#FF3B48",Y_:"#FFB52E",I_:"#9AD4FF"}
# start, end, lines (*bold*), colour, small line
CAP=[(-1,1.02,["Nyamuknya sudah kabur"],C,None),(1.02,1.42,["Nyamuknya sudah kabur"],C,None),(1.5,3.05,["Gatalnya","*baru mulai*"],C,None),(3.12,3.9,["*Kenapa?*"],C,None),
(3.98,6.35,["Nyamuk menyuntikkan","*air liur* ke kulitmu"],Y_,None),(6.5,7.95,["*Sel penjagamu* melawan"],I_,None),(8.02,9.7,["lalu melepas *histamin*"],C,"titik merah"),
(9.83,11.4,["Pembuluh darah","jadi *bocor*"],I_,"titik biru = cairan"),(11.5,12.65,["kulitmu *bengkak*"],C,None),(12.76,13.9,["Begitu kena *saraf*"],I_,None),(13.96,15.65,["otakmu merasa","*gatal*"],C,None),
(15.81,16.6,["*Digaruk?*"],C,None),(16.7,19.35,["Di tikus, malah","*makin meradang*"],C,"Science, 2025"),(19.53,22.65,["Gatal itu","*alarm tubuhmu sendiri*"],C,None),
(22.83,25.05,["PART 9: kenapa nyamuk","*ngiung di telinga?*"],C,None),(25.2,26.8,["*Follow*","biar nggak ketinggalan"],C,None),(26.88,40,["Nyamuknya sudah kabur"],C,None)]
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
    f=font(34,800); w=430; im=Image.new("RGBA",(W,70),(0,0,0,0)); q=ImageDraw.Draw(im); x=(W-w)//2; q.rounded_rectangle((x,4,x+w,62),29,fill="#E01A2A"); q.text((W/2,33),"NYAMUK  ·  PART 8",font=f,fill="#FFFFFF",anchor="mm"); a=np.array(im); return a[...,2::-1].astype(np.float32),a[...,3:].astype(np.float32)/255
BR,BA=badge()
def frame(i):
    im=cv2.imread(f"frames/f_{i:04d}.jpg") if not TEST else cv2.imread(f"test/t_{i:04d}.jpg"); im=grade(cv2.resize(im,(W,H),interpolation=cv2.INTER_LANCZOS4)); t=i/30
    for a,b,rgb,al,sh,hc in LY:
        if a<=t<b:
            u=min(1,(t-a)/.2); v=min(1,(b-t)/.08); e=1-(1-u)**3; o=e*v
            if a==1.02: o=e=1
            if b==1.02: o=e=1
            y=Y0+int(36*(1-e)); r=im[y:y+420].astype(np.float32)*(1-sh*o)+hc*sh*o; m=al*o; im[y:y+420]=(r*(1-m)+rgb*m).astype(np.uint8)
    o=min(1,max(0,(3.3-t)/.3)) if t<5 else min(1,max(0,(t-26.8)/.2))
    if o>0: r=im[52:122].astype(np.float32); m=BA*o; im[52:122]=(r*(1-m)+BR*m).astype(np.uint8)
    return im
TEST=len(sys.argv)>1
if __name__=="__main__":
    if len(sys.argv)>1:
        for x in sys.argv[1:]: cv2.imwrite(f"test/c_{int(x):04d}.jpg",frame(int(x)))
    else:
        p=subprocess.Popen("ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -i final.wav -c:v libx264 -preset veryfast -crf 17 -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart -t 27.2 38.mp4".split(),stdin=subprocess.PIPE)
        for i in range(816): p.stdin.write(cv2.cvtColor(frame(i),cv2.COLOR_BGR2RGB).tobytes())
        p.stdin.close(); print(p.wait())
