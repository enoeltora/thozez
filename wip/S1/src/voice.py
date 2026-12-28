import subprocess,numpy as np,soundfile as sf,json
SR=48000; T=34.4; o=np.zeros(int(T*SR),np.float32); end=0; G=[0.05,.15,.3,.22,.22,.2,.3,.3,.15]
for i,g in enumerate(G):
    subprocess.run(f"ffmpeg -y -v error -i p{i}.wav -af atempo={1.05 if i==0 else 1.14 if i==8 else 1.1} -ar {SR} -ac 1 q.wav",shell=True,check=True); y,_=sf.read("q.wav",dtype="float32"); y*=.8/abs(y).max(); a=end+g; j=int(a*SR); end=a+len(y)/SR
    if j+len(y)>len(o): print("LONG",end)
    o[j:j+len(y)]+=y[:len(o)-j]; e=np.sqrt(np.convolve(y**2,np.ones(1440)/1440,"same"))[::480]; q=e<.02; r=[]; st=None
    for k,v in enumerate(q):
        if v and st is None: st=k
        if not v and st is not None:
            if k-st>=6: r.append((round(a+st/100,2),round(a+k/100,2)))
            st=None
    print(i,round(a,2),round(end,2),"pauses",r)
sf.write("voice2.wav",o,SR)
