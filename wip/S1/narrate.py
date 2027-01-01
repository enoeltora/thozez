import sys, json, numpy as np, soundfile as sf
sys.path.insert(0,"/home/claude/idlib"); import idvoice
P=['Matamu berkedut? Itu bukan bola matamu.', 'Di bawah kulit, ada otot melingkari matamu.', 'Biasanya seluruh seratnya menarik bersama, dan kamu berkedip.', 'Waktu kedutan, cuma sekelompok kecil yang menarik, sampai delapan kali per detik.', 'Jadi, itu otot kelopakmu, bergerak tanpa disuruh.', 'Pemicunya bisa kurang tidur, stres, atau kebanyakan kopi.', 'Biasanya hilang sendiri. Kalau berminggu-minggu, periksa ke dokter.', 'Part enam: kenapa matamu merah di foto? Follow, biar nggak ketinggalan.']
D=[]
import os
for i,s in enumerate(P):
    x,sr=idvoice.synth(s); x=np.asarray(x,np.float32).squeeze(); k=np.where(abs(x)>.024*abs(x).max())[0]; x=x[max(0,k[0]-200):k[-1]+1200]; sf.write(f"p{i}.wav",x,sr); D.append(round(len(x)/sr,2)); print(i,D[-1],s,flush=True)
json.dump(D,open("dur.json","w")); print(sum(D))
