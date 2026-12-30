import sys, json, numpy as np, soundfile as sf
sys.path.insert(0,"/home/claude/idlib"); import idvoice
P=['Mesin motormu meledak lima puluh kali, setiap detik.', 'Ini satu ledakannya, diperlambat.', 'Satu, isap. Udara dan bensin masuk.', 'Dua, tekan. Campurannya dijepit sampai sesak.', 'Tiga, busi memercik, dan meledak!', 'Ledakan itu mendorong piston, memutar poros, lalu roda.', 'Empat, buang. Gas panasnya menyembur keluar, dan itulah suara motormu.', 'Jadi, motormu jalan karena tiga ribu ledakan kecil tiap menit.', 'Part enam: kok semua HP ganti tahun barengan? Follow, biar nggak ketinggalan.']
D=[]
for i,s in enumerate(P):
    x,sr=idvoice.synth(s); x=np.asarray(x,np.float32).squeeze(); k=np.where(abs(x)>.024*abs(x).max())[0]; x=x[max(0,k[0]-200):k[-1]+1200]; sf.write(f"p{i}.wav",x,sr); D.append(round(len(x)/sr,2)); print(i,D[-1],s,flush=True)
json.dump(D,open("dur.json","w")); print(sum(D))
