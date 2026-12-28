import sys, json, numpy as np, soundfile as sf
sys.path.insert(0,"/home/claude/idlib"); import idvoice
P=['Kok rice cooker tahu nasinya sudah matang?', 'Ternyata, dia nggak tahu.', 'Di bawah panci, ada magnet yang menempel ke ferit.', 'Selama masih ada air, suhunya mentok sekitar seratus derajat.', 'Airnya habis, suhunya naik. Feritnya kepanasan, dan melepas magnet.', 'Pernya mendorong. Klik!', 'Jadi, yang dia tahu cuma: airnya sudah habis.', 'Part tiga: kok HP tahu letak jarimu? Follow, biar nggak ketinggalan.']
D=[]
import os
for i,s in enumerate(P):
    if i not in (3,4,6): D.append(0); continue
    x,sr=idvoice.synth(s); x=np.asarray(x,np.float32).squeeze(); k=np.where(abs(x)>.024*abs(x).max())[0]; x=x[max(0,k[0]-200):k[-1]+1200]; sf.write(f"p{i}.wav",x,sr); D.append(round(len(x)/sr,2)); print(i,D[-1],s,flush=True)
json.dump(D,open("dur.json","w")); print(sum(D))
