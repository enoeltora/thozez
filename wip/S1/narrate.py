import sys, json, numpy as np, soundfile as sf
sys.path.insert(0,"/home/claude/idlib"); import idvoice
P=['Tanganmu malah bantu nyamuk kabur.', 'Kok bisa?', 'Tangan yang cepat, mendorong udara di depannya.', 'Udara itu sampai duluan, sebelum tanganmu.', 'Nyamuknya berbelok, lalu ikut terdorong. Mirip peselancar di atas ombak.', 'Di lab, pemukul rapat lebih sering meleset.', 'Dikasih lubang, anginnya lewat. Kenanya dua kali lebih sering.', 'Jadi, nyamuk ikut diselamatkan angin tanganmu sendiri.', 'Part delapan: kenapa gigitannya gatal? Follow, biar nggak ketinggalan.']
D=[]
for i,s in enumerate(P):
    x,sr=idvoice.synth(s); x=np.asarray(x,np.float32).squeeze(); k=np.where(abs(x)>.024*abs(x).max())[0]; x=x[max(0,k[0]-200):k[-1]+1200]; sf.write(f"p{i}.wav",x,sr); D.append(round(len(x)/sr,2)); print(i,D[-1],s,flush=True)
json.dump(D,open("dur.json","w")); print(sum(D))
