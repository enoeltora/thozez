import json
from hcomp import make
W=json.load(open('words.json'))
print(make(dict(dir="/home/claude/hero",audio="hmix.wav",out="hero_look_test.mp4",number=50,label="Cara Kerja 9",title=(["Kenapa earphone","bisa bikin"],"sunyi?",2.35),total=6.05,words=W,emph={"mikrofon","mendengar"},end=None)))
