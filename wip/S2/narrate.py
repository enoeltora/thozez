import sys, json, numpy as np, soundfile as sf
sys.path.insert(0,"/home/claude/idlib"); import idvoice
P=['Kok HP tahu letak jarimu?', 'Padahal, dia nggak bisa melihatnya.', 'Di bawah kaca ada jaring kabel super tipis.', 'Tiap persilangannya punya medan listrik kecil.', 'Jarimu menghantarkan listrik, jadi sebagian medan itu pindah ke jarimu.', 'Sinyal di situ turun. Chip mencari titik terendahnya.', 'Jadi, HP cuma mencari sinyal yang hilang.', 'Part empat: kenapa bikin chip butuh ledakan? Follow, biar nggak ketinggalan.']
D=[]
import os
for i,s in enumerate(P):
    x,sr=idvoice.synth(s); x=np.asarray(x,np.float32).squeeze(); k=np.where(abs(x)>.024*abs(x).max())[0]; x=x[max(0,k[0]-200):k[-1]+1200]; sf.write(f"p{i}.wav",x,sr); D.append(round(len(x)/sr,2)); print(i,D[-1],s,flush=True)
json.dump(D,open("dur.json","w")); print(sum(D))
