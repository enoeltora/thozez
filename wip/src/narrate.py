import sys, json, numpy as np, soundfile as sf
sys.path.insert(0,"/home/claude/idlib"); import idvoice
P=["Tali lift putus semua. Kamu ikut jatuh?", "Harusnya enggak.", "Di atas, ada roda yang ikut berputar.", "Kalau turunnya terlalu cepat, pemberat di roda ini terlempar keluar, lalu menjepit tali pengaman.", "Talinya berhenti, kabinnya masih turun. Tuas remnya pun tertarik.", "Dua baji baja langsung menjepit relnya.", "Mirip ganjal pintu. Makin didorong, makin menjepit.", "Jadi, yang menahan kamu bukan cuma tali, tapi juga rel di samping lift.", "Lagi pula, talinya empat sampai delapan. Satu saja sudah kuat.", "Masih takut naik lift?"]
D=[]
for i,s in enumerate(P):
    if len(sys.argv)>1 and str(i) not in sys.argv[1:]: continue
    x,sr=idvoice.synth(s); x=np.asarray(x,np.float32).squeeze(); k=np.where(abs(x)>.024*abs(x).max())[0]; x=x[max(0,k[0]-200):k[-1]+1200]; sf.write(f"p{i}.wav",x,sr); print(i,round(len(x)/sr,2),s,flush=True)
