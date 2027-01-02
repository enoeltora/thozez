import sys, json, numpy as np, soundfile as sf
sys.path.insert(0,"/home/claude/idlib"); import idvoice
P=json.load(open("script.json")); W=[]; out=[]; t=.12; sr=None; seg=[]
for i,(s,gap) in enumerate(P):
    x,sr=idvoice.synth(s); x=np.asarray(x,np.float32).squeeze(); k=np.where(abs(x)>.024*abs(x).max())[0]; x=x[max(0,k[0]-200):k[-1]+1200]; d=len(x)/sr; sf.write(f"p{i}.wav",x,sr)
    ws=s.split(); L=[len(w)+2+(4 if w[-1] in ",.?:" else 0) for w in ws]; c=np.cumsum([0]+L)/sum(L)*d; W+=[[w,round(t+c[j],3),round(t+c[j+1],3)] for j,w in enumerate(ws)]; seg.append([round(t,2),round(t+d,2)]); out.append((t,x)); print(i,seg[-1],s,flush=True); t+=d+gap
T=t+.3; y=np.zeros(int(T*sr)+1,np.float32)
for t0,x in out: i=int(t0*sr); y[i:i+len(x)]+=x[:len(y)-i]
sf.write("nar.wav",y,sr); json.dump(W,open("words.json","w"),ensure_ascii=False); json.dump(seg,open("seg.json","w")); print("TOTAL",T,sr)
