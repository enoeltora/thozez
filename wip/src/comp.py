import cv2, numpy as np, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
F="/usr/share/fonts/truetype/google-fonts/ofl/"; W,H=1080,1920
def font(s,w=700):
    f=ImageFont.truetype(F+"montserrat/Montserrat[wght].ttf",s); f.set_variation_by_axes([w]); return f
D="#17131A"; C="#FFFFFF"
# start, end, lines (*bold*), colour, small line
CAP=[(-1,2.35,["Itu *bukan tulangmu.*"],C,None),
(2.5,4.0,["Ujung tulangmu dibungkus","*kapsul rapat,*"],C,None),(4.0,6.05,["berisi *cairan licin.*"],C,None),
(6.15,9.15,["Pas ditarik, ruangnya","*melebar mendadak.*"],C,None),
(9.3,10.95,["Cairannya *kalah cepat,*"],C,None),(10.95,12.5,["jadi muncul *rongga gas.*"],C,"Kawchuk dkk., PLOS ONE 2015 (MRI)"),
(13.0,15.1,["Mirip suntikan","yang *ujungnya ditutup.*"],D,None),(15.2,17.5,["*Gelembungnya*","*muncul sendiri.*"],D,None),
(17.9,21.75,["Tunggu dulu, baru","jarimu bisa *kretek lagi.*"],C,None),
(21.9,23.5,["Bikin *radang sendi?*"],C,None),
(23.65,26.1,["Seorang dokter mengkretek","*tangan kirinya saja.*"],C,None),(26.1,27.75,["Minimal *2x sehari.*"],C,"Unger, Arthritis & Rheumatism 1998"),
(27.95,30.6,["Dua tangannya","*sama-sama sehat.*"],C,"1 orang · studi 215 orang: hasilnya serupa"),
(30.8,31.75,["Jadi, *yang bunyi* itu..."],C,None),(31.75,33.4,["*bukan tulang.*"],C,None),(33.42,40,["Itu *bukan tulangmu.*"],C,None)]
def layer(lines,col,small,acc):
    im=Image.new("RGBA",(W,420),(0,0,0,0)); d=ImageDraw.Draw(im); y=10
    for ln in lines:
        s=66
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
    if c!=C: return np.zeros((420,W,1),np.float32)
    m=cv2.dilate(al[...,0],np.ones((25,45),np.uint8)); m=cv2.GaussianBlur(np.pad(m,((60,0),(0,0))),(0,0),26)[60:]; return (m*.80)[...,None]
LY=[(a,b)+layer(l,c,s,"#FFFFFF" if a in (17.9,21.9) else "#FF4A58" if c==C else "#E01A2A") for a,b,l,c,s in CAP]; LY=[x+(shad(x[2],x[3],q[3]),) for x,q in zip(LY,CAP)]; Y0=118
hd=Image.new("RGBA",(W,80),(0,0,0,0)); d=ImageDraw.Draw(hd); f=font(30,650)
sys.path.insert(0,"/home/claude/kretek"); FH,FW=240,135; fy,fx=np.mgrid[0:FH,0:FW].astype(np.float32); fx/=FW; fy/=FH
def flow(t):
    o=np.zeros((FH,FW,3),np.float32)
    for k,(b,a,l,sp,wd,col) in enumerate(((.10,.05,.9,.22,.028,(1,.12,.14)),(.17,.06,1.3,-.17,.022,(1,.85,.8)),(.24,.045,.7,.29,.03,(.9,.1,.12)),(.86,.04,1.1,-.2,.025,(1,.2,.2)))):
        y=b+a*np.sin(2*np.pi*fx/l+t*sp+k)+.02*np.sin(2*np.pi*fx*2.3-t*sp*1.7+k*2); m=np.exp(-((fy-y)/(wd*1.5))**2)*(.6+.4*np.sin(2*np.pi*fx*1.1+t*.4+k))**2; o+=m[...,None]*np.array(col[::-1],np.float32)
    return cv2.resize(cv2.GaussianBlur(np.clip(o*62,0,255),(0,0),2.5),(W,H),interpolation=cv2.INTER_CUBIC).clip(0,255).astype(np.uint8)
def frame(i):
    im=cv2.imread(f"frames/f_{i:04d}.jpg"); im=cv2.resize(im,(W,H),interpolation=cv2.INTER_LANCZOS4); t=i/30
    k=255-cv2.multiply(im.max(2),3); fl=flow(2*np.pi*0+t); im=cv2.add(im,cv2.multiply(fl,cv2.merge([k]*3),scale=1/255))
    for a,b,rgb,al,sh in LY:
        if a<=t<b:
            u=min(1,(t-a)/.22); v=min(1,(b-t)/.10); e=1-(1-u)**3; o=e*v; y=Y0+int(44*(1-e)); r=im[y:y+420].astype(np.float32)*(1-sh*o); m=al*o; im[y:y+420]=(r*(1-m)+rgb*m).astype(np.uint8)
    return im
if __name__=="__main__":
    if len(sys.argv)>1:
        for x in sys.argv[1:]: cv2.imwrite(f"test/c_{int(x):04d}.jpg",frame(int(x)))
    else:
        p=subprocess.Popen("ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -i final.wav -c:v libx264 -preset veryfast -crf 17 -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart -t 33.8 30.mp4".split(),stdin=subprocess.PIPE)
        for i in range(1014): p.stdin.write(cv2.cvtColor(frame(i),cv2.COLOR_BGR2RGB).tobytes())
        p.stdin.close(); print(p.wait())
