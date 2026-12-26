import subprocess,numpy as np,soundfile as sf
SR=48000; T=33.8; o=np.zeros(int(T*SR),np.float32); end=0
for n,a,s in ((0,.15,1.12),(2,2.45,1.15),(3,6.15,1.15),(4,9.3,1.15),(6,12.95,1.12),(7,15.15,1.15),(8,17.75,1.15),(9,21.85,1.13),(10,23.6,1.15),(11,27.9,1.15),(12,30.75,1.15)):
    subprocess.run(f"ffmpeg -y -v error -i p{n}.wav -af atempo={s} -ar {SR} -ac 1 q.wav",shell=True,check=True); y,_=sf.read("q.wav",dtype="float32"); y*=.8/abs(y).max(); j=int(a*SR)
    if a<end: print("OVERLAP",n,a,end)
    end=a+len(y)/SR; print(n,a,round(end,2)); o[j:j+len(y)]+=y[:len(o)-j]
sf.write("voice2.wav",o,SR)
