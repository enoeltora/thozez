import sys, json, numpy as np, soundfile as sf
sys.path.insert(0,"/home/claude/idlib"); import idvoice
P=['Wajahmu baru saja ditembak ribuan titik tak terlihat.', 'Begitulah HP mengenalimu, bahkan di tempat gelap.', 'Di foto yang datar, titiknya tetap rapi.', 'Di wajah asli, titiknya bergeser mengikuti lekuknya.', 'Dari geseran itu, HP menghitung kedalaman tiap titik,', 'lalu menyusun peta tiga dimensi wajahmu.', 'Petanya cocok? HP terbuka.', 'Foto nggak punya kedalaman, jadi ditolak.', 'Part sembilan: kenapa earphone bisa bikin sunyi? Follow, biar nggak ketinggalan.']
D=[]
for i,s in enumerate(P):
    x,sr=idvoice.synth(s); x=np.asarray(x,np.float32).squeeze(); k=np.where(abs(x)>.024*abs(x).max())[0]; x=x[max(0,k[0]-200):k[-1]+1200]; sf.write(f"p{i}.wav",x,sr); D.append(round(len(x)/sr,2)); print(i,D[-1],s,flush=True)
json.dump(D,open("dur.json","w")); print(sum(D))
