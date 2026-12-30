import sys, json, numpy as np, soundfile as sf
sys.path.insert(0,"/home/claude/idlib"); import idvoice
P=['Matamu tertutup, tapi kok muncul bintang?', 'Di dalam matamu ada retina, lapisan sel peka cahaya.', 'Kena cahaya, selnya menyala, dan mengirim sinyal ke otak.', 'Waktu dikucek, jarimu menekan bola mata, dan selnya ikut menyala.', 'Otakmu salah kira. Bintang itu tekanan, yang dikira cahaya.', 'Jangan ditekan keras. Kalau kilatan muncul sendiri, segera ke dokter mata.', 'Part lima: kenapa matamu berkedut? Follow, biar nggak ketinggalan.']
D=[]
import os
for i,s in enumerate(P):
    x,sr=idvoice.synth(s); x=np.asarray(x,np.float32).squeeze(); k=np.where(abs(x)>.024*abs(x).max())[0]; x=x[max(0,k[0]-200):k[-1]+1200]; sf.write(f"p{i}.wav",x,sr); D.append(round(len(x)/sr,2)); print(i,D[-1],s,flush=True)
json.dump(D,open("dur.json","w")); print(sum(D))
