import sys, json, numpy as np, soundfile as sf
sys.path.insert(0,"/home/claude/idlib"); import idvoice
P=['Gunung api meledak seperti botol soda.', 'Selama ditutup, gasnya larut. Nggak kelihatan.', 'Begitu dibuka, tekanannya turun. Gasnya jadi gelembung, lalu mendorong isinya keluar.', 'Magma juga menyimpan gas.', 'Makin naik, tekanannya turun. Gelembungnya mengembang ribuan kali lipat.', 'Magma encer gampang melepas gas. Magma kental menahannya, sampai meledak.', 'Jadi, yang meledakkan gunung itu gas.', 'Berikutnya, kenapa peta HP-mu butuh Einstein? Follow, biar nggak ketinggalan.']
D=[]
for i,s in enumerate(P):
    if len(sys.argv)>1 and str(i) not in sys.argv[1:]: continue
    x,sr=idvoice.synth(s); x=np.asarray(x,np.float32).squeeze(); k=np.where(abs(x)>.024*abs(x).max())[0]; x=x[max(0,k[0]-200):k[-1]+1200]; sf.write(f"p{i}.wav",x,sr); D.append(round(len(x)/sr,2)); print(i,D[-1],s,flush=True)
