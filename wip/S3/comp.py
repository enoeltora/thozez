import cv2, numpy as np, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
F="/usr/share/fonts/truetype/google-fonts/ofl/"; W,H=1080,1920
def font(s,w=700):
    f=ImageFont.truetype(F+"montserrat/Montserrat[wght].ttf",s); f.set_variation_by_axes([w]); return f
D="#17131A"; C="#FFFFFF"
# start, end, lines (*bold*), colour, small line
CAP=[(-1,1.60,["Semua HP","*ganti tahun*"],C,None),(1.66,2.62,["*hampir bersamaan*"],C,"di zona waktu yang sama"),(2.70,3.18,["*Kok bisa?*"],C,None),(3.24,5.78,["Padahal, jamnya","sering *meleset*"],C,None),
(5.88,7.72,["Ia menghitung getaran","_kristal kecil_"],C,"umumnya 32.768 getaran per detik"),(7.84,9.40,["Tiap kristal","*sedikit beda*"],C,None),(9.49,10.60,["Dibiarkan *sebulan*"],C,None),(10.66,12.12,["bisa meleset","*setengah menit*"],C,"kasus terburuk, 1 detik per hari"),
(12.19,15.15,["Makanya, HP-mu rutin","*bertanya ke server*"],C,None),(15.25,17.95,["Server itu mengikuti","~jam atom~"],C,"1 detik = 9.192.631.770 getaran (sesium)"),(18.05,19.20,["Jawabannya *datang*"],C,None),(19.28,21.05,["jam HP-mu","*dibetulkan*"],C,None),
(21.14,22.38,["Jadi, semua HP","*menyontek*"],C,None),(22.44,23.95,["*jam yang sama*"],C,None),(24.05,26.60,["PART 7: kenapa peta HP-mu","*butuh Einstein?*"],C,None),(26.69,28.14,["*Follow*","biar nggak ketinggalan"],C,None),(28.20,40,["Semua HP","*ganti tahun*"],C,None)]
import json
LAB=json.load(open("lab.json"))
def pill(t,c):
    f=font(38,800); d=ImageDraw.Draw(Image.new("RGBA",(9,9))); w=int(d.textlength(t,font=f))+40; im=Image.new("RGBA",(w,64),(0,0,0,0)); d=ImageDraw.Draw(im); d.rounded_rectangle((0,0,w-1,63),16,fill=(12,12,15,220)); d.text((w/2,32),t,font=f,fill=c,anchor="mm"); return np.array(im)
RD=(72,59,255); IC=(255,205,165); WH=(255,255,255); GD=(52,181,255); PL=[("pL",pill("+20 detik","#FF6A70"),11.35,12.75,None,0,RD),("pC",pill("-30 detik".replace("-","\u2212"),"#FF6A70"),11.45,12.75,None,0,RD),("pR",pill("+9 detik","#FF6A70"),11.55,12.75,None,0,RD),("pC",pill("tepat","#FFFFFF"),19.65,20.95,None,0,WH),("pL",pill("tepat","#FFFFFF"),19.80,20.95,None,0,WH),("pR",pill("tepat","#FFFFFF"),19.95,20.95,None,0,WH),("atom",pill("atom sesium","#FFC23A"),15.3,17.6,130,-190,GD),("srv",pill("server","#FFFFFF"),14.95,17.2,-60,190,WH)]
def labels(im,i):
    t=i/30
    for k,p,a,b,dx,dy,c in PL:
        o=min(1,max(0,(t-a)/.25),1)*min(1,max(0,(b-t)/.2))
        if o<=0: continue
        x,y=LAB[k][min(i,len(LAB[k])-1)]; h,w=p.shape[:2]; nl=dx is None; X=int(min(max(24,x-w/2 if nl else x+dx),W-w-24)); Y=int(min(max(330,y-20 if nl else y+dy),H-h)); cp=im.copy(); e=(X if X>x else X+w,Y+h//2)
        if not nl: cv2.line(cp,e,(int(x),int(y)),c,4,cv2.LINE_AA); cv2.circle(cp,(int(x),int(y)),8,c,-1,cv2.LINE_AA)
        r=cp[Y:Y+h,X:X+w].astype(np.float32); m=p[...,3:]/255.; cp[Y:Y+h,X:X+w]=(r*(1-m)+p[...,2::-1]*m).astype(np.uint8); im=cv2.addWeighted(cp,o,im,1-o,0)
    return im
def layer(lines,col,small,acc):
    im=Image.new("RGBA",(W,420),(0,0,0,0)); d=ImageDraw.Draw(im); y=94 if 'KLIK' in lines[0] else 10
    for ln in lines:
        s=150 if 'KLIK' in ln else 70
        while True:
            seg=[(m[1] or m[2] or m[4] or m[3],1 if m[1] else 2 if m[2] else 3 if m[4] else 0) for m in __import__("re").finditer(r"\*([^*]+)\*|_([^_]+)_|([^*_~]+)|~([^~]+)~",ln)]; ws=[d.textlength(p,font=font(s,850 if b else 550)) for p,b in seg]
            if sum(ws)<=930: break
            s-=2
        x=(W-sum(ws))/2
        for (p,b),w in zip(seg,ws): d.text((x,y+66-s),p,font=font(s,850 if b else 550),fill={0:col,1:acc,2:"#9CC4FF",3:"#FFC23A"}[b]); x+=w
        y+=86
    if small: f=font(32,550); d.text(((W-d.textlength(small,font=f))/2,y+22),small,font=f,fill=col)
    a=np.array(im); return a[...,2::-1].astype(np.float32),a[...,3:].astype(np.float32)/255
def shad(rgb,al,c):
    m=cv2.dilate(al[...,0],np.ones((25,45),np.uint8)); m=cv2.GaussianBlur(np.pad(m,((60,0),(0,0))),(0,0),26)[60:]; return (m*(.90 if c==C else .86))[...,None]
LY=[(a,b)+layer(l,c,s,"#FF3B48" if c==C else "#E01A2A") for a,b,l,c,s in CAP]; LY=[x+(shad(x[2],x[3],q[3]),0 if q[3]==C else 236.) for x,q in zip(LY,CAP)]; Y0=138
from grade import grade
def badge():
    f=font(34,800); w=430; im=Image.new("RGBA",(W,70),(0,0,0,0)); q=ImageDraw.Draw(im); x=(W-w)//2; q.rounded_rectangle((x,4,x+w,62),29,fill="#E01A2A"); q.text((W/2,33),"CARA KERJA  ·  PART 6",font=f,fill="#FFFFFF",anchor="mm"); a=np.array(im); return a[...,2::-1].astype(np.float32),a[...,3:].astype(np.float32)/255
BR,BA=badge()
def frame(i):
    im=cv2.imread(f"frames/f_{i:04d}.jpg") if not TEST else cv2.imread(f"test/t_{i:04d}.jpg"); im=grade(cv2.resize(im,(W,H),interpolation=cv2.INTER_LANCZOS4)); im=labels(im,i); t=i/30
    bo=max(min(1,max(0,(t-a+.35)/.35))*min(1,max(0,(b+.35-t)/.35)) for a,b in ((-9,3.6),(9.7,13.0),(18.6,24.4),(28.0,40)))
    if bo>0: g=np.clip((470-np.arange(620))/170,0,1); g=1-.94*bo*(g*g*(3-2*g)); im[:620]=(im[:620]*g[:,None,None]).astype(np.uint8)
    for a,b,rgb,al,sh,hc in LY:
        if a<=t<b:
            u=min(1,(t-a)/.2); v=min(1,(b-t)/.08); e=1-(1-u)**3; o=e*v
            if a==-9: o=e=1
            if b==-9: o=e=1
            y=Y0+int(36*(1-e)); r=im[y:y+420].astype(np.float32)*(1-sh*o)+hc*sh*o; m=al*o; im[y:y+420]=(r*(1-m)+rgb*m).astype(np.uint8)
    o=min(1,max(0,(3.2-t)/.3)) if t<5 else min(1,max(0,(t-28.15)/.2))
    if o>0: r=im[52:122].astype(np.float32); m=BA*o; im[52:122]=(r*(1-m)+BR*m).astype(np.uint8)
    return im
TEST=len(sys.argv)>1
if __name__=="__main__":
    if len(sys.argv)>1:
        for x in sys.argv[1:]: cv2.imwrite(f"test/c_{int(x):04d}.jpg",frame(int(x)))
    else:
        p=subprocess.Popen("ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -i final.wav -c:v libx264 -preset veryfast -crf 19 -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart -t 28.5 43.mp4".split(),stdin=subprocess.PIPE)
        for i in range(855): p.stdin.write(cv2.cvtColor(frame(i),cv2.COLOR_BGR2RGB).tobytes())
        p.stdin.close(); print(p.wait())
