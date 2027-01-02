import json
S=json.load(open("seg.json")); W=json.load(open("words.json")); s=[a for a,b in S]; e=[b for a,b in S]; w=lambda i:W[i][1]
T=e[7]+.5; BPM=88; KEY=38; MODE="min"; FX_DB=-5.
PROG=[(0,(7,12,15,19)),(-4,(7,12,16,19)),(3,(4,9,12,16)),(-2,(5,9,14,17))]
SECTIONS=[(0,s[1],.55),(s[1],s[3],.5),(s[3],s[6],.72),(s[6],s[7],.45),(s[7],T,.6)]
TF=s[3]+.42; HIT=s[4]+.98
CUES=[("impact",.02,{"db":-3}),("chime",.06,{"n":8,"db":-8}),("whoosh",.5,{"d":.7,"peak":.3,"db":-4,"lo":300,"hi":1400}),("swell",.5,{"d":.45,"db":-12}),
 ("rumble",s[2],{"d":2.4,"db":-10}),("swell",e[2]-.3,{"d":1.5,"db":-10}),
 ("crack",TF-.03,{"db":-8}),("impact",TF,{"db":-2}),("chime",TF+.04,{"n":9,"db":-7}),("whoosh",TF,{"d":.8,"peak":.25,"db":-4,"lo":320,"hi":1500}),
 ("whoosh",s[4]-.1,{"d":1.5,"peak":.5,"db":-5,"lo":160,"hi":760})]
CUES+=[("land",s[4]+x,{"n":3+i,"db":-7}) for i,x in enumerate((.1,.4,.75,1.2))]
CUES+=[("crack",HIT-.02,{"db":-10}),("swell",e[4]-1.15,{"d":1.1,"db":-9}),("impact",e[4]-1.15,{"db":-6}),("chime",e[4]-1.1,{"n":6,"db":-9}),
 ("whoosh",(s[5]+e[5])/2-.2,{"d":1.8,"peak":.55,"db":-6,"lo":180,"hi":900}),("land",e[5]-.9,{"n":5,"db":-5}),("chime",e[5]-.88,{"n":7,"db":-9}),
 ("whoosh",s[6]+.3,{"d":1.3,"peak":.5,"db":-6,"lo":160,"hi":760}),("land",s[6]+.9,{"n":4,"db":-5}),("chime",s[6]+1.25,{"n":10,"db":-9}),
 ("whoosh",s[7]+.95,{"d":1.1,"peak":.5,"db":-6,"lo":200,"hi":900}),("chime",s[7]+1.2,{"n":8,"db":-8})]
big={8+1,13,16,18,22,27,30,35,38,42,45,51,52}                          # big serif words: soft sweep; small words: one quiet note
for i in range(6,len(W)):
    if i in big: CUES+=[("whoosh",w(i),{"d":.6,"peak":.5,"db":-13,"lo":220,"hi":900}),("chime",w(i)+.2,{"n":5+i%5,"db":-15})]
    else: CUES+=[("tick",w(i)-.03,{"n":3+(i*2)%6,"db":-15})]
