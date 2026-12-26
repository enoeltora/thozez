import sys, json, numpy as np, soundfile as sf
sys.path.insert(0,"/home/claude/idlib"); import idvoice
P=["Bunyi kretek ini, bukan tulangmu.","Ini yang terjadi di dalam jarimu.","Ujung tulangmu terbungkus kapsul rapat, berisi cairan licin.","Pas jarimu ditarik, ruangnya melebar mendadak.","Cairannya kalah cepat, jadi muncul rongga gas.","Itulah bunyinya.","Mirip suntikan yang ujungnya kamu tutup.","Tarik, dan gelembungnya muncul sendiri.","Butuh sekitar dua puluh menit, sampai jarimu bisa kretek lagi.","Terus, bikin radang sendi?","Seorang dokter mengkretek tangan kirinya saja, selama lima puluh tahun.","Hasilnya, dua tangannya sama-sama sehat.","Jadi, yang bunyi itu gas, bukan tulang."]
D=[]
for i,s in enumerate(P):
    x,sr=idvoice.synth(s); x=np.asarray(x,np.float32).squeeze(); k=np.where(abs(x)>.024*abs(x).max())[0]; x=x[max(0,k[0]-200):k[-1]+1200]; sf.write(f"p{i}.wav",x,sr); D.append(round(len(x)/sr,2)); print(i,D[-1],s,flush=True)
json.dump(D,open("dur.json","w"))
