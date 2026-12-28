import json
GAP=[0,.08,.45,.5,.12,.10,.05,.45,.15,.35]
D=json.load(open('dur.json')); st=[]; e_=.05
for g,d in zip(GAP,D): st.append((round(e_+g,2),1.08)); e_=st[-1][0]+d/1.08
print('END',e_)
import subprocess,numpy as np,soundfile as sf,json
SR=48000; T=round(e_+.75,1); print('T',T); o=np.zeros(int(T*SR),np.float32); end=0
for i,(a,s) in enumerate(st):
    subprocess.run(f"ffmpeg -y -v error -i p{i}.wav -af atempo={s} -ar {SR} -ac 1 q.wav",shell=True,check=True); y,_=sf.read("q.wav",dtype="float32"); y*=.8/abs(y).max(); j=int(a*SR)
    if a<end: print("OVERLAP",i,a,end)
    end=a+len(y)/SR; o[j:j+len(y)]+=y[:len(o)-j]; e=np.sqrt(np.convolve(y**2,np.ones(1440)/1440,"same"))[::480]; q=e<.02; r=[]; st=None
    for k,v in enumerate(q):
        if v and st is None: st=k
        if not v and st is not None:
            if k-st>=6: r.append((round(a+st/100,2),round(a+k/100,2)))
            st=None
    print(i,a,round(end,2),"pauses",r)
sf.write("voice2.wav",o,SR)
