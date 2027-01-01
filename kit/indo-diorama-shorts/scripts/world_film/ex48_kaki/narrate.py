import sys, json, numpy as np, soundfile as sf
sys.path.insert(0,"/home/claude/idlib"); import idvoice
P=['Kenapa nyamuk suka banget kakimu?', 'Bakteri di kakimu memang bikin aroma yang memikat.', 'Tapi lihat. Saat orang duduk, hampir semua gigitan kena kaki.', 'Begitu dia berbaring, gigitannya menyebar di sisi badan dekat lantai.', 'Ternyata, nyamuk malaria di tes ini menggigit yang paling dekat lantai.', 'Nyamuk demam berdarah beda. Dia lebih suka kepala dan bahu.', 'Part sebelas: kenapa nyamuk kalah sama kipas? Follow, biar nggak ketinggalan.']
D=[]
for i,s in enumerate(P):
    x,sr=idvoice.synth(s); x=np.asarray(x,np.float32).squeeze(); k=np.where(abs(x)>.024*abs(x).max())[0]; x=x[max(0,k[0]-200):k[-1]+1200]; sf.write(f"p{i}.wav",x,sr); D.append(round(len(x)/sr,2)); print(i,D[-1],s,flush=True)
json.dump(D,open("dur.json","w")); print(sum(D))
