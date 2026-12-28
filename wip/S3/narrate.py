import sys, json, numpy as np, soundfile as sf
sys.path.insert(0,"/home/claude/idlib"); import idvoice
P=["Gimana kalau semua orang dikasih satu miliar?", "Kaya semua? Belum tentu.", "Bayangkan, sepuluh orang, sepuluh telur.", "Satu orang, satu koin. Satu telur, satu koin.", "Sekarang, uangnya dikali sepuluh.", "Semua rebutan, tapi telurnya tetap sepuluh.", "Akhirnya satu telur, harganya sepuluh koin.", "Uangnya nambah, barangnya nggak. Yang naik, cuma harganya.", "Zimbabwe pernah mencetak uang seratus triliun dolar.", "Semua jadi miliarder. Telurnya tetap sepuluh."]
D=[]
for i,s in enumerate(P):
    x,sr=idvoice.synth(s); x=np.asarray(x,np.float32).squeeze(); k=np.where(abs(x)>.024*abs(x).max())[0]; x=x[max(0,k[0]-200):k[-1]+1200]; sf.write(f"p{i}.wav",x,sr); D.append(round(len(x)/sr,2)); print(i,D[-1],s,flush=True)
json.dump(D,open("dur.json","w")); print(sum(D))
