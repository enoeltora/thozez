import sys, json, numpy as np, soundfile as sf
sys.path.insert(0,"/home/claude/idlib"); import idvoice
P=['Kok bikin chip HP butuh ledakan?', 'Lima puluh ribu kali, setiap detik.', 'Tetes timah cair super kecil ditembak laser sampai gepeng.', 'Laser kedua meledakkannya, jauh lebih panas dari permukaan Matahari.', 'Ledakan itu memancarkan cahaya khusus.', 'Cermin mengarahkannya, dan cahaya itu menggambar pola chip.', 'Makin pendek gelombangnya, makin kecil polanya. Jadi, ledakan itu lampunya.', 'Part lima: ledakan di mesin motormu. Follow, biar nggak ketinggalan.']
D=[]
import os
for i,s in enumerate(P):
    x,sr=idvoice.synth(s); x=np.asarray(x,np.float32).squeeze(); k=np.where(abs(x)>.024*abs(x).max())[0]; x=x[max(0,k[0]-200):k[-1]+1200]; sf.write(f"p{i}.wav",x,sr); D.append(round(len(x)/sr,2)); print(i,D[-1],s,flush=True)
json.dump(D,open("dur.json","w")); print(sum(D))
