import sys, json, numpy as np, soundfile as sf
sys.path.insert(0,"/home/claude/idlib"); import idvoice
P=["Terus, kenapa nggak terasa?","Coba ingat waktu naik pesawat.","Sembilan ratus kilometer per jam, tapi air minummu tetap tenang.","Karena tubuhmu nggak bisa merasakan kecepatan.","Yang terasa cuma perubahannya.","Ngerem.","Ngebut.","Belok.","Bumi melaju mulus, hampir tanpa perubahan.","Makanya, kamu merasa diam.","Padahal tiap dua puluh tiga detik,","kamu melaju sejauh Sabang sampai Merauke."]
D=[]
for i,s in enumerate(P):
    x,sr=idvoice.synth(s); x=np.asarray(x,np.float32).squeeze(); k=np.where(abs(x)>.024*abs(x).max())[0]; x=x[max(0,k[0]-200):k[-1]+1200]; sf.write(f"p{i}.wav",x,sr); D.append(round(len(x)/sr,2)); print(i,D[-1],s,flush=True)
json.dump(D,open("dur.json","w"))
