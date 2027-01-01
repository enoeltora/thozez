import sys, json, numpy as np, soundfile as sf
sys.path.insert(0,"/home/claude/idlib"); import idvoice
P=['Tanpa Einstein, petamu bisa nyasar sampai ke laut.', 'Satelit GPS itu sebenarnya jam.', 'HP-mu menghitung telatnya sinyal, jadi jarak.', 'Tapi di atas sana, gravitasi lebih lemah. Waktu berjalan lebih cepat.', 'Cuma tiga puluh delapan mikrodetik sehari.', 'Tapi buat sinyal secepat cahaya, itu lebih dari sepuluh kilometer.', 'Makanya, jam satelit sengaja dilambatkan sebelum terbang.', 'Part delapan: kenapa HP kenal wajahmu? Follow, biar nggak ketinggalan.']
D=[]
for i,s in enumerate(P):
    x,sr=idvoice.synth(s); x=np.asarray(x,np.float32).squeeze(); k=np.where(abs(x)>.024*abs(x).max())[0]; x=x[max(0,k[0]-200):k[-1]+1200]; sf.write(f"p{i}.wav",x,sr); D.append(round(len(x)/sr,2)); print(i,D[-1],s,flush=True)
json.dump(D,open("dur.json","w")); print(sum(D))
