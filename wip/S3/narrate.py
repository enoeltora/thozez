import sys, json, numpy as np, soundfile as sf
sys.path.insert(0,"/home/claude/idlib"); import idvoice
P=['Bintik yang melayang di matamu ini, apa?', 'Dia ada di dalam bola matamu.', 'Matamu berisi gel. Serat halusnya bisa menggumpal.', 'Saat cahaya masuk, bayangan gumpalan itu jatuh ke retina.', 'Jadi, yang kamu lihat cuma bayangannya.', 'Dikejar, dia kabur, karena gelnya ikut bergoyang.', 'Biasanya aman. Tapi kalau mendadak banyak, atau ada kilatan, segera ke dokter mata.', 'Part empat: kenapa dikucek muncul bintang? Follow, biar nggak ketinggalan.']
D=[]
import os
for i,s in enumerate(P):
    x,sr=idvoice.synth(s); x=np.asarray(x,np.float32).squeeze(); k=np.where(abs(x)>.024*abs(x).max())[0]; x=x[max(0,k[0]-200):k[-1]+1200]; sf.write(f"p{i}.wav",x,sr); D.append(round(len(x)/sr,2)); print(i,D[-1],s,flush=True)
json.dump(D,open("dur.json","w")); print(sum(D))
