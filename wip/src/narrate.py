import sys, json, numpy as np, soundfile as sf
sys.path.insert(0,"/home/claude/idlib"); import idvoice
P=["Nyamuk yang gagal kamu tepuk, bisa ingat baumu.",
"Kok bisa?",
"Di lab, nyamuk dikasih bau tubuh manusia,",
"lalu diguncang. Mirip tepukan yang meleset.",
"Besoknya, mereka disuruh pilih jalan.",
"Nyamuk biasa, langsung mengejar bau manusia.",
"Yang pernah diguncang, nggak tertarik lagi.",
"Di otaknya, dopamin menyambungkan bau itu dengan bahaya.",
"Jadi, walaupun meleset, tepukanmu bisa jadi pelajaran.",
"Bau kamu, sama dengan bahaya."]
D=[]
for i,s in enumerate(P):
    x,sr=idvoice.synth(s); x=np.asarray(x,np.float32).squeeze(); k=np.where(abs(x)>.024*abs(x).max())[0]; x=x[max(0,k[0]-200):k[-1]+1200]; sf.write(f"p{i}.wav",x,sr); D.append(round(len(x)/sr,2)); print(i,D[-1],s,flush=True)
json.dump(D,open("dur.json","w")); print(sum(D))
