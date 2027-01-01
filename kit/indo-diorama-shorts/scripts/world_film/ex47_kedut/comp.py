import cv2, numpy as np, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
F="/usr/share/fonts/truetype/google-fonts/ofl/"; W,H=1080,1920
def font(s,w=700):
    f=ImageFont.truetype(F+"montserrat/Montserrat[wght].ttf",s); f.set_variation_by_axes([w]); return f
D="#17131A"; C="#FFFFFF"
# start, end, lines (*bold*), colour, small line
CAP=[(-1,.92,["Matamu *berkedut?*"],C,None),(1.02,2.28,["Itu *bukan*","bola matamu"],C,None),(2.40,3.28,["Di bawah kulit,"],C,None),(3.33,4.98,["ada *otot*","melingkari matamu"],C,None),
(5.10,6.45,["Biasanya seluruh","seratnya"],C,"skema sederhana"),(6.48,7.55,["*menarik bersama*"],C,"skema sederhana"),(7.60,8.80,["dan kamu","*berkedip*"],C,"skema sederhana"),
(8.93,9.83,["Waktu kedutan,"],C,None),(9.92,11.60,["cuma *sekelompok kecil*","yang menarik"],C,"skema sederhana"),(11.70,13.35,["sampai *8 kali*","per detik"],C,"skema sederhana"),
(13.50,14.03,["Jadi,"],C,None),(14.10,15.35,["itu *otot*","*kelopakmu*"],C,None),(15.42,16.98,["bergerak","*tanpa disuruh*"],C,None),
(17.14,18.75,["Pemicunya bisa","*kurang tidur*"],C,None),(18.83,19.50,["*stres*,"],C,None),(19.58,21.0,["atau kebanyakan","*kopi*"],C,None),
(21.16,22.67,["Biasanya","*hilang sendiri*"],C,None),(22.74,23.82,["Kalau","*berminggu-minggu*"],C,None),(23.88,24.90,["periksa","*ke dokter*"],C,None),
(25.0,27.04,["PART 6: kenapa matamu","*merah di foto?*"],C,None),(27.1,28.62,["*Follow*","biar nggak ketinggalan"],C,None),(28.68,40,["Matamu *berkedut?*"],C,None)]
import json
LAB=json.load(open("lab.json"))
def pill(t,c):
    f=font(38,800); d=ImageDraw.Draw(Image.new("RGBA",(9,9))); w=int(d.textlength(t,font=f))+40; im=Image.new("RGBA",(w,64),(0,0,0,0)); d=ImageDraw.Draw(im); d.rounded_rectangle((0,0,w-1,63),16,fill=(12,12,15,220)); d.text((w/2,32),t,font=f,fill=c,anchor="mm"); return np.array(im)
PL=[("mus",pill("otot kelopak","#FFFFFF"),3.75,4.9,-60,-330,(255,255,255)),("grp",pill("serat yang kedut","#FF5A55"),9.95,11.2,-420,190,(85,90,255))]
def labels(im,i):
    t=i/30
    for k,p,a,b,dx,dy,c in PL:
        o=min(1,max(0,(t-a)/.25),1)*min(1,max(0,(b-t)/.2))
        if o<=0: continue
        x,y=LAB[k][min(i,len(LAB[k])-1)]; h,w=p.shape[:2]; X=int(min(max(24,x+dx),W-w-24)); Y=int(min(max(330,y+dy),H-h)); cp=im.copy(); e=(X if X>x else X+w,Y+h//2); cv2.line(cp,e,(int(x),int(y)),c,4,cv2.LINE_AA); cv2.circle(cp,(int(x),int(y)),8,c,-1,cv2.LINE_AA)
        r=cp[Y:Y+h,X:X+w].astype(np.float32); m=p[...,3:]/255.; cp[Y:Y+h,X:X+w]=(r*(1-m)+p[...,2::-1]*m).astype(np.uint8); im=cv2.addWeighted(cp,o,im,1-o,0)
    return im
def layer(lines,col,small,acc):
    im=Image.new("RGBA",(W,420),(0,0,0,0)); d=ImageDraw.Draw(im); y=10
    for ln in lines:
        s=74
        while True:
            seg=[(m[1] or m[2] or m[3],1 if m[1] else 2 if m[2] else 0) for m in __import__("re").finditer(r"\*([^*]+)\*|_([^_]+)_|([^*_]+)",ln)]; ws=[d.textlength(p,font=font(s,850 if b else 550)) for p,b in seg]
            if sum(ws)<=930: break
            s-=2
        x=(W-sum(ws))/2
        for (p,b),w in zip(seg,ws): d.text((x,y+66-s),p,font=font(s,850 if b else 550),fill={0:col,1:acc,2:"#FFB02E"}[b]); x+=w
        y+=86
    if small: f=font(32,550); d.text(((W-d.textlength(small,font=f))/2,y+22),small,font=f,fill=col)
    a=np.array(im); return a[...,2::-1].astype(np.float32),a[...,3:].astype(np.float32)/255
def shad(rgb,al,c):
    m=cv2.dilate(al[...,0],np.ones((25,45),np.uint8)); m=cv2.GaussianBlur(np.pad(m,((60,0),(0,0))),(0,0),26)[60:]; return (m*(.80 if c==C else .86))[...,None]
LY=[(a,b)+layer(l,c,s,"#FF3B48" if c==C else "#E01A2A") for a,b,l,c,s in CAP]; LY=[x+(shad(x[2],x[3],q[3]),0 if q[3]==C else 236.) for x,q in zip(LY,CAP)]; Y0=138
from grade import grade
def badge():
    f=font(34,800); w=430; im=Image.new("RGBA",(W,70),(0,0,0,0)); q=ImageDraw.Draw(im); x=(W-w)//2; q.rounded_rectangle((x,4,x+w,62),29,fill="#E01A2A"); q.text((W/2,33),"MATAMU  ·  PART 5",font=f,fill="#FFFFFF",anchor="mm"); a=np.array(im); return a[...,2::-1].astype(np.float32),a[...,3:].astype(np.float32)/255
BR,BA=badge()
def frame(i):
    im=cv2.imread(f"frames/f_{i:04d}.jpg") if not TEST else cv2.imread(f"test/t_{i:04d}.jpg"); im=grade(cv2.resize(im,(W,H),interpolation=cv2.INTER_LANCZOS4)); t=i/30; im=finder(trace(labels(im,i),t),t)
    for a,b,rgb,al,sh,hc in LY:
        if a<=t<b:
            u=min(1,(t-a)/.2); v=min(1,(b-t)/.08); e=1-(1-u)**3; o=e*v
            if a==-9: o=e=1
            if b==-9: o=e=1
            y=Y0+int(36*(1-e)); r=im[y:y+420].astype(np.float32)*(1-sh*o)+hc*sh*o; m=al*o; im[y:y+420]=(r*(1-m)+rgb*m).astype(np.uint8)
    o=min(1,max(0,(2.6-t)/.3)) if t<5 else min(1,max(0,(t-28.7)/.2))
    if o>0: r=im[52:122].astype(np.float32); m=BA*o; im[52:122]=(r*(1-m)+BR*m).astype(np.uint8)
    return im
import dyn
NF_=font(64,850); NS=font(34,650)
def trace(im,t):                                                           # the twitch itself, drawn from the same function that moves the muscle
    o=float(dyn.mj((t-9.9)/.4)*(1-dyn.mj((t-13.2)/.3)))
    if o<=0: return im
    cp=im.copy(); y0=1560; cv2.rectangle(cp,(90,1400),(990,1640),(14,12,12),-1); cp=cv2.addWeighted(cp,.72,im,.28,0); ts=np.linspace(max(9.2,t-1.9),t,300); P=np.stack([90+900*(ts-(t-1.9))/1.9*.97,y0-130*np.array([dyn.q(a) for a in ts])],1).astype(np.int32)
    cv2.line(cp,(110,y0+18),(970,y0+18),(70,70,80),2,cv2.LINE_AA); cv2.polylines(cp,[P],False,(60,60,255),7,cv2.LINE_AA); cv2.circle(cp,tuple(int(v) for v in P[-1]),13,(235,235,255),-1,cv2.LINE_AA)
    p=Image.fromarray(cp); d=ImageDraw.Draw(p); d.text((540,1690),f"{int(dyn.rate(t)+.52)}x per detik",font=NF_,fill=(255,255,255),anchor="mm",stroke_width=3,stroke_fill=(10,8,8)); return cv2.addWeighted(np.array(p),o,im,1-o,0)
def finder(im,t):                                                          # corner marks of a photo
    o=float(dyn.mj((t-25.1)/.3)*(1-dyn.mj((t-27.3)/.35)))
    if o<=0: return im
    cp=im.copy(); k=int(40*(1-o)); a,b,c,e=70-k,520-k,1010+k,1500+k
    for x,y,sx,sy in ((a,b,1,1),(c,b,-1,1),(a,e,1,-1),(c,e,-1,-1)): cv2.line(cp,(x,y),(x+110*sx,y),(255,255,255),7,cv2.LINE_AA); cv2.line(cp,(x,y),(x,y+110*sy),(255,255,255),7,cv2.LINE_AA)
    return cv2.addWeighted(cp,o,im,1-o,0)
TEST=len(sys.argv)>1
if __name__=="__main__":
    if len(sys.argv)>1:
        for x in sys.argv[1:]: cv2.imwrite(f"test/c_{int(x):04d}.jpg",frame(int(x)))
    else:
        p=subprocess.Popen("ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -i final.wav -c:v libx264 -preset veryfast -crf 17 -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart -t 29.0 47.mp4".split(),stdin=subprocess.PIPE)
        for i in range(870): p.stdin.write(cv2.cvtColor(frame(i),cv2.COLOR_BGR2RGB).tobytes())
        p.stdin.close(); print(p.wait())
