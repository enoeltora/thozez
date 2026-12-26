import sys,glob; from PIL import Image,ImageDraw
fs=sorted(sys.argv[3:]); n=int(sys.argv[2]); w=int(1500/n) if n>5 else 300; h=w*16//9; r=-(-len(fs)//n); S=Image.new("RGB",(n*w,r*h))
for i,f in enumerate(fs): im=Image.open(f).resize((w,h)); ImageDraw.Draw(im).text((6,4),str(int(f[-8:-4])/30)[:5],fill=(255,255,0)); S.paste(im,(i%n*w,i//n*h))
S.save(sys.argv[1],quality=88)
