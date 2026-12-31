import sys, json, numpy as np, soundfile as sf
sys.path.insert(0,"/home/claude/idlib"); import idvoice
P=['Semua HP ganti tahun hampir bersamaan. Kok bisa?', 'Padahal, jam di dalamnya sering meleset.', 'Ia menghitung getaran kristal kecil. Tiap kristal sedikit beda.', 'Dibiarkan sebulan, bisa meleset setengah menit.', 'Makanya, HP-mu rutin bertanya ke server.', 'Server itu mengikuti jam atom.', 'Jawabannya datang, jam HP-mu dibetulkan.', 'Jadi, semua HP menyontek jam yang sama.', 'Part tujuh: kenapa peta HP-mu butuh Einstein? Follow, biar nggak ketinggalan.']
D=[]
for i,s in enumerate(P):
    if len(sys.argv)>1 and str(i) not in sys.argv[1:]: continue
    x,sr=idvoice.synth(s); x=np.asarray(x,np.float32).squeeze(); k=np.where(abs(x)>.024*abs(x).max())[0]; x=x[max(0,k[0]-200):k[-1]+1200]; sf.write(f"p{i}.wav",x,sr); D.append(round(len(x)/sr,2)); print(i,D[-1],s,flush=True)
#(D,open("dur.json","w")); print(sum(D))
