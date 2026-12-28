import sys, json, numpy as np, soundfile as sf
sys.path.insert(0,"/home/claude/idlib"); import idvoice
P=['Jarimu keriput bukan karena menyerap air.', 'Ini ulah sarafmu.', 'Jari yang sarafnya rusak, tetap mulus di air.', 'Lama kena air, saraf menyuruh pembuluh darah menyempit.', 'Isi ujung jarimu ikut menyusut.', 'Tapi kulitnya tetap seluas tadi,', 'jadi ketarik, dan terlipat.', 'Buat apa? Mungkin, biar nggak licin.', 'Di satu tes, kelereng basah jadi lebih cepat dipindah.', 'Jadi, yang bikin keriput itu sarafmu.']
D=[]
for i,s in enumerate(P):
    x,sr=idvoice.synth(s); x=np.asarray(x,np.float32).squeeze(); k=np.where(abs(x)>.024*abs(x).max())[0]; x=x[max(0,k[0]-200):k[-1]+1200]; sf.write(f"p{i}.wav",x,sr); D.append(round(len(x)/sr,2)); print(i,D[-1],s,flush=True)
json.dump(D,open("dur.json","w"))
