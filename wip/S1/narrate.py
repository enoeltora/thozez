import sys, json, numpy as np, soundfile as sf
sys.path.insert(0,"/home/claude/idlib"); import idvoice
P=['Kenapa nyamuk selalu ngiung di telingamu?', 'Padahal, yang dia cari itu napasmu.', 'Tiap kamu buang napas, ada jejak karbon dioksida. Nyamuk mengikutinya sampai ke kepalamu.', 'Ngiungnya itu suara sayap. Pelan. Jauh sedikit, hilang.', 'Dekat telinga, baru jelas.', 'Jadi, dia mengejar napasmu. Telingamu kebetulan di dekatnya.', 'Yang terbang ke kakimu juga ngiung. Kamu saja nggak dengar.', 'Part sepuluh: kenapa nyamuk suka kaki? Follow, biar nggak ketinggalan.']
D=[]
for i,s in enumerate(P):
    x,sr=idvoice.synth(s); x=np.asarray(x,np.float32).squeeze(); k=np.where(abs(x)>.024*abs(x).max())[0]; x=x[max(0,k[0]-200):k[-1]+1200]; sf.write(f"p{i}.wav",x,sr); D.append(round(len(x)/sr,2)); print(i,D[-1],s,flush=True)
json.dump(D,open("dur.json","w")); print(sum(D))
