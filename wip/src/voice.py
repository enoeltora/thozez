import subprocess,numpy as np,soundfile as sf,json
SR=48000; T=32.0; o=np.zeros(int(T*SR),np.float32); end=0
for i,(a,s) in enumerate(((.05,1.05),(3.65,1),(4.65,1.08),(7.85,1.06),(11.5,1.08),(14.2,1.08),(17.6,1.05),(20.7,1.08),(25.1,1.08),(28.95,1.05))):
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
