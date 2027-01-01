import cv2, numpy as np, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
F="/usr/share/fonts/truetype/google-fonts/ofl/"; W,H=1080,1920
def font(s,w=700):
    f=ImageFont.truetype(F+"montserrat/Montserrat[wght].ttf",s); f.set_variation_by_axes([w]); return f
D="#17131A"; C="#FFFFFF"
# start, end, lines (*bold*), colour, small line
CAP=[(-1,1.0,["Matamu *tertutup*,"],C,None),(1.02,2.25,["kok muncul","*bintang?*"],C,None),(2.42,4.10,["Di dalam matamu","ada _retina_"],C,None),(4.19,5.85,["Lapisan sel","_peka cahaya_"],C,None),
(6.02,8.20,["Kena cahaya,","selnya _menyala_"],C,"skema sederhana"),(8.31,10.05,["lalu mengirim","_sinyal ke otak_"],C,"skema sederhana"),
(10.45,11.35,["Waktu *dikucek*,"],C,None),(11.47,12.98,["jarimu *menekan*","bola mata"],C,None),(13.07,14.75,["dan selnya","*ikut menyala*"],C,None),
(15.02,16.40,["Otakmu *salah kira*"],C,None),(16.51,17.88,["Bintang itu","*tekanan*"],C,None),(17.95,19.25,["yang dikira","_cahaya_"],C,None),
(19.45,20.72,["Jangan","*ditekan keras*"],C,None),(20.81,22.40,["Kilatan muncul","*tanpa dikucek?*"],C,None),(22.45,23.90,["Segera ke","*dokter mata*"],C,None),
(24.03,25.95,["PART 5: kenapa matamu","*berkedut?*"],C,None),(26.0,27.5,["*Follow*","biar nggak ketinggalan"],C,None),(27.56,40,["Matamu *tertutup*,"],C,None)]
import json
LAB=json.load(open("lab.json"))
def pill(t,c):
    f=font(38,800); d=ImageDraw.Draw(Image.new("RGBA",(9,9))); w=int(d.textlength(t,font=f))+40; im=Image.new("RGBA",(w,64),(0,0,0,0)); d=ImageDraw.Draw(im); d.rounded_rectangle((0,0,w-1,63),16,fill=(12,12,15,220)); d.text((w/2,32),t,font=f,fill=c,anchor="mm"); return np.array(im)
PL=[("ret",pill("retina","#FFB02E"),3.45,4.35,-330,420,(46,176,255)),("nrv",pill("saraf mata","#FFFFFF"),8.35,9.1,-160,230,(255,255,255)),("brn",pill("otak","#FFFFFF"),9.45,10.2,-260,-330,(255,255,255)),("brn",pill("otak","#FFFFFF"),15.5,16.4,-260,-330,(255,255,255))]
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
    f=font(34,800); w=430; im=Image.new("RGBA",(W,70),(0,0,0,0)); q=ImageDraw.Draw(im); x=(W-w)//2; q.rounded_rectangle((x,4,x+w,62),29,fill="#E01A2A"); q.text((W/2,33),"MATAMU  ·  PART 4",font=f,fill="#FFFFFF",anchor="mm"); a=np.array(im); return a[...,2::-1].astype(np.float32),a[...,3:].astype(np.float32)/255
BR,BA=badge()
def frame(i):
    im=cv2.imread(f"frames/f_{i:04d}.jpg") if not TEST else cv2.imread(f"test/t_{i:04d}.jpg"); im=grade(cv2.resize(im,(W,H),interpolation=cv2.INTER_LANCZOS4)); im=labels(im,i); t=i/30
    for a,b,rgb,al,sh,hc in LY:
        if a<=t<b:
            u=min(1,(t-a)/.2); v=min(1,(b-t)/.08); e=1-(1-u)**3; o=e*v
            if a==-9: o=e=1
            if b==-9: o=e=1
            y=Y0+int(36*(1-e)); r=im[y:y+420].astype(np.float32)*(1-sh*o)+hc*sh*o; m=al*o; im[y:y+420]=(r*(1-m)+rgb*m).astype(np.uint8)
    o=min(1,max(0,(2.6-t)/.3)) if t<5 else min(1,max(0,(t-27.6)/.2))
    if o>0: r=im[52:122].astype(np.float32); m=BA*o; im[52:122]=(r*(1-m)+BR*m).astype(np.uint8)
    return im
TEST=len(sys.argv)>1
if __name__=="__main__":
    if len(sys.argv)>1:
        for x in sys.argv[1:]: cv2.imwrite(f"test/c_{int(x):04d}.jpg",frame(int(x)))
    else:
        p=subprocess.Popen("ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -i final.wav -c:v libx264 -preset veryfast -crf 17 -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart -t 27.9 41.mp4".split(),stdin=subprocess.PIPE)
        for i in range(837): p.stdin.write(cv2.cvtColor(frame(i),cv2.COLOR_BGR2RGB).tobytes())
        p.stdin.close(); print(p.wait())
