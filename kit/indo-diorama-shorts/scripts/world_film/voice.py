import subprocess,numpy as np,soundfile as sf
SR=48000; o=np.zeros(int(44.4*SR),np.float32); end=0
P=[("n0",.05,1),("n1",1.55,1),("n2",3.45,1.1),("n3",7.3,1.17),("n4",11.35,1)]+[(f"p{i}",a,s) for i,a,s in ((0,15.2,1.08),(1,17.4,1.08),(2,19.45,1.08),(3,23.95,1.08),(4,27.0,1.08),(5,29.25,1),(6,30.35,1),(7,31.45,1),(8,32.6,1.08),(9,35.9,1.08),(10,38.1,1.08),(11,40.95,1.08))]
for n,a,s in P:
    subprocess.run(f"ffmpeg -y -v error -i {n}.wav -af atempo={s} -ar {SR} -ac 1 q.wav",shell=True,check=True); y,_=sf.read("q.wav",dtype="float32"); y*=.8/abs(y).max(); j=int(a*SR)
    if a<end: print("OVERLAP",n,a,end)
    end=a+len(y)/SR; o[j:j+len(y)]+=y[:len(o)-j]
print("end",end); sf.write("voice2.wav",o,SR)
