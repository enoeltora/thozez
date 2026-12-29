import sys, json, numpy as np, soundfile as sf
sys.path.insert(0,"/home/claude/idlib"); import idvoice
P=['Nyamuknya sudah kabur. Gatalnya baru mulai.', 'Kenapa?', 'Nyamuk menyuntikkan air liur ke kulitmu.', 'Sel penjagamu melawan, lalu melepas histamin.', 'Pembuluh darah jadi bocor, kulitmu bengkak.', 'Begitu kena saraf, otakmu merasa gatal.', 'Digaruk? Di tikus, malah makin meradang.', 'Jadi, gatal itu alarm tubuhmu sendiri.', 'Part sembilan: kenapa nyamuk ngiung di telinga? Follow, biar nggak ketinggalan.']
D=[]
for i,s in enumerate(P):
    x,sr=idvoice.synth(s); x=np.asarray(x,np.float32).squeeze(); k=np.where(abs(x)>.024*abs(x).max())[0]; x=x[max(0,k[0]-200):k[-1]+1200]; sf.write(f"p{i}.wav",x,sr); D.append(round(len(x)/sr,2)); print(i,D[-1],s,flush=True)
json.dump(D,open("dur.json","w")); print(sum(D))
