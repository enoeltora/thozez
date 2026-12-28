import subprocess,numpy as np,soundfile as sf
SR=48000; S=1.09; IDS=[0,1,2,3,4,5,6,7,9]; GAP=[.05,.10,.34,.16,.36,.10,.22,.28,.34]; end=0; Y=[]; A=[]
def sil(y,m):
    e=np.sqrt(np.convolve(y**2,np.ones(1440)/1440,"same"))[::480]; q=e<.02; r=[]; st=None
    for k,v in enumerate(q):
        if v and st is None: st=k
        if not v and st is not None:
            if st>0 and k-st>=m: r.append((st,k))
            st=None
    return r
for i,g in zip(IDS,GAP):
    subprocess.run(f"ffmpeg -y -v error -i p{i}.wav -af atempo={S} -ar {SR} -ac 1 q.wav",shell=True,check=True); y,_=sf.read("q.wav",dtype="float32"); y*=.8/abs(y).max()
    for a,b in reversed(sil(y,23)):   # long comma pauses -> 0.20 s, 10 ms crossfade
        c=(b-a-20)*480; m=(a+b)//2*480-c//2; f=np.linspace(0,1,480); y=np.concatenate([y[:m],y[m:m+480]*(1-f)+y[m+c:m+c+480]*f,y[m+c+480:]])
    a=round(end+g,2); end=a+len(y)/SR; Y.append(y); A.append(a); print(i,a,round(end,2),[(round(a+p/100,2),round(a+q/100,2)) for p,q in sil(y,5)])
T=round(end+.45,1); o=np.zeros(int(T*SR),np.float32)
for a,y in zip(A,Y): j=int(a*SR); o[j:j+len(y)]+=y[:len(o)-j]
sf.write("voice2.wav",o,SR); print("T",T)
