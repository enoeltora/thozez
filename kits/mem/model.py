import sys; sys.path.insert(0,"/home/claude/real")
from wkit import *
import time
random.seed(9); V=Vector
bg=studio_env(base=(.006,.007,.011),boxes=[(-158,16,7,40,6,(.80,.90,1),5),(8,14,5,30,3,(.72,.85,1),5),(64,10,8,40,5,(.78,.88,1),8),(175,55,34,7,2.6,(1,.97,.93),10),(140,0,10,30,4.0,(1,.58,.30),8),(-122,10,8,40,1.9,(.75,.86,1),12),(-60,38,20,16,.85,(.62,.78,1),20),(30,62,16,8,.5,(.7,.82,1),12)])
SIL=metal("sil",(.44,.455,.49),.20,scr=.06); DRK=metal("drk",(.09,.095,.11),.30,scr=.05); BLK=plain("blk",(.010,.010,.012),.42,.15); GLO=plain("glo",(.010,.010,.013),.10,1.); CUP=metal("cup",(.80,.36,.16),.20,scr=.04); GOLD=metal("gold",(.86,.60,.24),.16,scr=.04); SPR=metal("spr",(.86,.63,.30),.14,scr=.03); MAG=plain("mag",(.70,.010,.016),.24,.8); MAG2=metal("mag2",(.50,.52,.56),.22,scr=.05); PCB=plain("pcb",(.006,.020,.032),.34,.5); CHIP=plain("chip",(.014,.014,.017),.30,.5); PHB=plain("phb",(.016,.019,.028),.22,.8)
def emat(n,c,s): m=plain(n,c,.4); P(m).inputs["Emission Color"].default_value=(*c,1); P(m).inputs["Emission Strength"].default_value=s; return m
def estr(m,s): P(m).inputs["Emission Strength"].default_value=s
def beamat(n,col,pw=2.2):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N=t.nodes.new; e=N("ShaderNodeEmission"); e.inputs[0].default_value=(*col,1); tr=N("ShaderNodeBsdfTransparent"); ad=N("ShaderNodeAddShader"); lw=N("ShaderNodeLayerWeight"); lw.inputs[0].default_value=.5; inv=N("ShaderNodeMath"); inv.operation="SUBTRACT"; inv.inputs[0].default_value=1; pwn=N("ShaderNodeMath"); pwn.operation="POWER"; pwn.inputs[1].default_value=pw; mu=N("ShaderNodeMath"); mu.operation="MULTIPLY"; mu.name="S"; o=N("ShaderNodeOutputMaterial")
    for a,b in((lw.outputs["Facing"],inv.inputs[1]),(inv.outputs[0],pwn.inputs[0]),(pwn.outputs[0],mu.inputs[0]),(mu.outputs[0],e.inputs[1]),(e.outputs[0],ad.inputs[0]),(tr.outputs[0],ad.inputs[1]),(ad.outputs[0],o.inputs[0])): t.links.new(a,b)
    mu.inputs[1].default_value=1; return m
def bset(m,v): m.node_tree.nodes["S"].inputs[1].default_value=v
def glass(n,col=(.92,.96,1),tint=(.55,.75,1)):   # cheap clean glass: see-through with bright coated edges
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N=t.nodes.new; tr=N("ShaderNodeBsdfTransparent"); tr.inputs[0].default_value=(*col,1); g=N("ShaderNodeBsdfGlossy"); g.inputs["Roughness"].default_value=.03; g.inputs[0].default_value=(*tint,1); lw=N("ShaderNodeLayerWeight"); lw.inputs[0].default_value=.22; mx=N("ShaderNodeMixShader"); o=N("ShaderNodeOutputMaterial"); t.links.new(lw.outputs["Fresnel"],mx.inputs[0]); t.links.new(tr.outputs[0],mx.inputs[1]); t.links.new(g.outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],o.inputs[0]); return m
GL=glass("gl",(.95,.97,1),(.20,.30,.44)); GLP=glass("glp",(.80,.72,.95),(.75,.45,1))
def bx(n,x,y,z,mat,par,r=.05,b=.02): return flat(n,sbox(-x/2,-y/2,x/2,y/2).buffer(-r).buffer(r),0,z,mat,par,b)
def glowmat(n,col,pw=2.2,rim=False,noise=None):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N=t.nodes.new; L_=t.links.new; e=N("ShaderNodeEmission"); e.inputs[0].default_value=(*col,1); tr=N("ShaderNodeBsdfTransparent"); ad=N("ShaderNodeAddShader"); lw=N("ShaderNodeLayerWeight"); lw.inputs[0].default_value=.5; inv=N("ShaderNodeMath"); inv.operation="SUBTRACT"; inv.inputs[0].default_value=1; pwn=N("ShaderNodeMath"); pwn.operation="POWER"; pwn.inputs[1].default_value=pw; mu=N("ShaderNodeMath"); mu.operation="MULTIPLY"; mu.name="S"; o=N("ShaderNodeOutputMaterial"); L_(lw.outputs["Facing"],inv.inputs[1]); L_(lw.outputs["Facing"] if rim else inv.outputs[0],pwn.inputs[0]); s=pwn.outputs[0]
    if noise:
        tc=N("ShaderNodeTexCoord"); no=N("ShaderNodeTexNoise"); no.noise_dimensions="4D"; no.name="NO"; no.inputs["Scale"].default_value=noise; no.inputs["Detail"].default_value=5; no.inputs["Distortion"].default_value=.8; mr=N("ShaderNodeMapRange"); mr.inputs[1].default_value=.38; mr.inputs[2].default_value=.70; a=N("ShaderNodeMath"); a.operation="MULTIPLY"; L_(tc.outputs["Object"],no.inputs[0]); L_(no.outputs[0],mr.inputs[0]); L_(s,a.inputs[0]); L_(mr.outputs[0],a.inputs[1]); s=a.outputs[0]
    L_(s,mu.inputs[0]); mu.inputs[1].default_value=1; L_(mu.outputs[0],e.inputs[1]); L_(e.outputs[0],ad.inputs[0]); L_(tr.outputs[0],ad.inputs[1]); L_(ad.outputs[0],o.inputs[0]); return m
# ---------- pictures for the chip surfaces ----------
def image(n,A,cs="Non-Color"):
    H,W=A.shape[:2]; im=bpy.data.images.new(n,W,H,float_buffer=True); im.colorspace_settings.name=cs; im.pixels.foreach_set(A.astype(np.float32).ravel()); im.pack(); return im
def cpu_pic(W=1040,H=1280):
    """processor layout: many equal blocks, each with small parts inside; rgb = colour, a = lamp number of the block"""
    R=np.random.RandomState(3); A=np.zeros((H,W,4)); A[...,:3]=(.030,.034,.046); cw,ch=104,128; L=np.zeros((H,W)); pal=[(.10,.12,.20),(.16,.12,.20),(.08,.16,.19),(.20,.17,.13)]
    for j in range(H//ch):
        for i in range(W//cw):
            x0,y0=i*cw,j*ch; mid=i in(4,5) and False; c=np.array(pal[(i//2+j//2)%3]); A[y0+5:y0+ch-5,x0+5:x0+cw-5,:3]=c*.55; q=R.rand()*.9+.05
            T=np.random.RandomState(7)
            for b in range(26):
                w,h=T.randint(8,40),T.randint(6,30); x,y=x0+T.randint(8,cw-48),y0+T.randint(8,ch-38); k=c*T.uniform(.5,1.7); A[y:y+h,x:x+w,:3]=k; A[y:y+h:3,x:x+w,:3]=k*.5
            L[y0+22:y0+ch-22,x0+20:x0+cw-20]=q; L[y0+22:y0+ch-22:6,x0+20:x0+cw-20]=0; L[y0+22:y0+ch-22,x0+20:x0+cw-20:10]=0
    A[H//2-9:H//2+9,:,:3]=(.20,.19,.17); A[:,W//2-7:W//2+7,:3]=(.20,.19,.17); A[:22,:,:3]=(.15,.16,.18); A[-22:,:,:3]=(.15,.16,.18); A[...,3]=L; return A
def mem_pic(W=900,H=720):
    """memory chip: big calm fields of storage, a strip of wires through the middle"""
    A=np.zeros((H,W,4)); A[...,3]=1; A[...,:3]=(.05,.055,.07); pal=[(.13,.17,.27),(.17,.15,.27),(.12,.20,.26),(.19,.17,.24)]
    for j in range(4):
        for i in range(8):
            x,y=14+i*110,16+j*158+(56 if j>1 else 0); c=np.array(pal[(i+j)%4]); A[y:y+146,x:x+102,:3]=c; A[y:y+146:5,x:x+102,:3]=c*.6; A[y+70:y+76,x:x+102,:3]=.33; A[y:y+146,x+48:x+53,:3]=c*.3
    A[H//2-26:H//2+26,:,:3]=(.10,.10,.115); return A
def picmat(n,im,sx,sy,rough,metallic,lamp=False):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; N=t.nodes.new; L=t.links.new; b=P(m); I=b.inputs; tc=N("ShaderNodeTexCoord"); mp=N("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(1/sx,1/sy,1); mp.inputs["Location"].default_value=(.5,.5,0); tx=N("ShaderNodeTexImage"); tx.image=im; tx.extension="EXTEND"; L(tc.outputs["Object"],mp.inputs[0]); L(mp.outputs[0],tx.inputs[0]); L(tx.outputs[0],I["Base Color"]); I["Roughness"].default_value=rough; I["Metallic"].default_value=metallic; I["Coat Weight"].default_value=.6; I["Coat Roughness"].default_value=.04
    if lamp: # each block blinks by itself; W = time, S = strength, B = how many are awake
        q=N("ShaderNodeMath"); q.operation="MULTIPLY_ADD"; q.inputs[1].default_value=61.7; q.name="W"; q.inputs[2].default_value=0; L(tx.outputs[1],q.inputs[0]); n1=N("ShaderNodeTexNoise"); n1.noise_dimensions="2D"; n1.inputs["Scale"].default_value=1; n1.inputs["Detail"].default_value=0
        cb=N("ShaderNodeCombineXYZ"); a=N("ShaderNodeMath"); a.operation="MULTIPLY"; a.inputs[1].default_value=977.; L(tx.outputs[1],a.inputs[0]); L(a.outputs[0],cb.inputs[0]); v=N("ShaderNodeValue"); v.name="T"; L(v.outputs[0],cb.inputs[1]); L(cb.outputs[0],n1.inputs[0]); mr=N("ShaderNodeMapRange"); mr.name="B"; mr.interpolation_type="SMOOTHSTEP"; L(n1.outputs[0],mr.inputs[0]); gt=N("ShaderNodeMath"); gt.operation="GREATER_THAN"; gt.inputs[1].default_value=.02; L(tx.outputs[1],gt.inputs[0]); m1=N("ShaderNodeMath"); m1.operation="MULTIPLY"; L(mr.outputs[0],m1.inputs[0]); L(gt.outputs[0],m1.inputs[1]); m2=N("ShaderNodeMath"); m2.operation="MULTIPLY"; m2.name="S"; L(m1.outputs[0],m2.inputs[0]); L(m2.outputs[0],I["Emission Strength"]); I["Emission Color"].default_value=(1,.085,.03,1)
    return m
def togl(m,col=(.90,.94,1),rim=(.34,.46,.72)):
    """adds a switch: solid to clear glass"""
    t=m.node_tree; out=[n for n in t.nodes if n.type=="OUTPUT_MATERIAL"][0]; s=out.inputs[0].links[0].from_socket; N=t.nodes.new; mix=N("ShaderNodeMixShader"); mix.name="GL"; gl=N("ShaderNodeBsdfTransparent"); gl.inputs[0].default_value=(*col,1); g2=N("ShaderNodeBsdfGlossy"); g2.inputs["Roughness"].default_value=.05; g2.inputs[0].default_value=(*rim,1); lw=N("ShaderNodeLayerWeight"); lw.inputs[0].default_value=.24; m2=N("ShaderNodeMixShader"); t.links.new(lw.outputs["Fresnel"],m2.inputs[0]); t.links.new(gl.outputs[0],m2.inputs[1]); t.links.new(g2.outputs[0],m2.inputs[2]); t.links.new(s,mix.inputs[1]); t.links.new(m2.outputs[0],mix.inputs[2]); t.links.new(mix.outputs[0],out.inputs[0]); mix.inputs[0].default_value=0; return m
def gset(m,v): m.node_tree.nodes["GL"].inputs[0].default_value=v
def flow(n,ax,k,sp,base,dens=.5):
    """wire with small packets of light running along it. T = time, S = strength"""
    m=metal(n,base,.22,scr=.03); t=m.node_tree; N=t.nodes.new; L=t.links.new; tc=N("ShaderNodeTexCoord"); sx=N("ShaderNodeSeparateXYZ"); L(tc.outputs["Object"],sx.inputs[0]); o=[q for q in range(3) if q!=ax]
    at=N("ShaderNodeAttribute"); at.attribute_name="ph"; a=N("ShaderNodeMath"); a.operation="MULTIPLY"; a.inputs[1].default_value=k; L(sx.outputs[ax],a.inputs[0]); v=N("ShaderNodeValue"); v.name="T"; b=N("ShaderNodeMath"); b.operation="ADD"; L(a.outputs[0],b.inputs[0]); L(v.outputs[0],b.inputs[1]); c=N("ShaderNodeMath"); c.operation="ADD"; L(b.outputs[0],c.inputs[0]); L(at.outputs["Fac"],c.inputs[1]); f=N("ShaderNodeMath"); f.operation="FRACT"; L(c.outputs[0],f.inputs[0]); mr=N("ShaderNodeMapRange"); mr.interpolation_type="SMOOTHSTEP"; mr.inputs[1].default_value=1-dens; mr.inputs[2].default_value=1; L(f.outputs[0],mr.inputs[0]); s=N("ShaderNodeMath"); s.operation="MULTIPLY"; s.name="S"; L(mr.outputs[0],s.inputs[0]); s.inputs[1].default_value=0; L(s.outputs[0],P(m).inputs["Emission Strength"]); P(m).inputs["Emission Color"].default_value=(1,.10,.03,1); return m
def phase(o,f): # one phase number for every wire (by vertex)
    me=o.data; a=me.attributes.new("ph","FLOAT","POINT"); a.data.foreach_set("value",[f(v.co) for v in me.vertices])
def bset2(m,T=None,S=None):
    if T is not None: m.node_tree.nodes["T"].outputs[0].default_value=T
    if S is not None: m.node_tree.nodes["S"].inputs[1].default_value=S
# ---------- materials ----------
SUB=plain("sub",(.012,.030,.030),.30,.6); INT=metal("int",(.16,.17,.21),.16,scr=.03); DSIDE=metal("dside",(.13,.135,.155),.20,scr=.04); MBD=plain("mbd",(.007,.012,.016),.42,.4); CAPB=plain("capb",(.16,.10,.065),.42,.3); TIN=metal("tin",(.52,.53,.55),.26,scr=.05); RING_=metal("rng",(.30,.315,.35),.22,scr=.05); CHK=plain("chk",(.022,.023,.027),.45,.2)
CPU=picmat("cpu",image("cpu",cpu_pic(),"Linear Rec.709"),2.3,2.9,.20,.85,True); mi=image("memi",mem_pic(),"Linear Rec.709")
MEMT=togl(picmat("memt",mi,.90,.72,.18,.85)); MEMS=togl(metal("mems",(.20,.21,.25),.18,scr=.03)); BASET=togl(metal("bset",(.34,.27,.17),.22,scr=.04)); MEMT2=picmat("memt2",mi,.90,.72,.18,.85); MEMS2=metal("mems2",(.20,.21,.25),.18,scr=.03); CAPT=metal("capt",(.17,.175,.20),.16,scr=.03)
LANE=flow("lane",0,1.6,1,(.80,.42,.20),.42); LANE2=flow("lane2",0,1.6,1,(.80,.42,.20),.42); TSV=flow("tsv",2,1.5,1,(.86,.46,.22),.42); BUMP=metal("bump",(.80,.66,.42),.20,scr=.03)
# ---------- board ----------
ROOT=empty("root")
flat("mb",sbox(-60,-60,60,60),-.42,.16,MBD,ROOT,.02)
flat("sub",sbox(-4.1,-3.3,4.1,3.3).buffer(-.12).buffer(.12),-.22,.24,SUB,ROOT,.02)
flat("rng",sbox(-4.0,-3.2,4.0,3.2).buffer(-.12).buffer(.12).difference(sbox(-3.42,-2.62,3.42,2.62).buffer(-.10).buffer(.10)),-.02,.16,RING_,ROOT,.03)
flat("intp",sbox(-3.02,-2.02,3.02,2.02).buffer(-.03).buffer(.03),-.065,.07,INT,ROOT,.012)          # top at z=-.03
ZI=-.03
def mlcc(x,y,r=0,s=1.,z=-.10,par=ROOT):
    e=empty("c",par); e.location=(x,y,z); e.rotation_euler=(0,0,r); box("cb",(.11*s,.085*s,.075*s),(0,0,.04*s),CAPB,b=.008*s,par=e)
    for q in(1,-1): box("ce",(.035*s,.09*s,.08*s),(q*.062*s,0,.04*s),TIN,b=.01*s,par=e)
for q in range(17):
    for sy in(1,-1): mlcc(-2.9+.3625*q,sy*2.33,math.pi/2)
for q in range(9):
    for sx in(1,-1): mlcc(sx*3.22,-1.9+.475*q,0)
RR=random.Random(5)
for sx,sy,nx,ny in((-1,0,2,7),(1,0,2,7)):
    for i in range(nx):
        for j in range(ny): x=sx*(5.3+1.15*i); y=-4.0+1.32*j; flat("chk",sbox(-.47,-.50,.47,.50).buffer(-.1).buffer(.1),-.12,.46,CHK,ROOT,.05).location=(x,y,-.10); flat("cht",sbox(-.30,-.32,.30,.32).buffer(-.1).buffer(.1),0,.02,RING_,ROOT,.006).location=(x,y,.135)
for sy in(1,-1):
    for i in range(9): x=-4.6+1.15*i; lathe("ec",[(0,0),(.30,0),(.30,.03),(.27,.06),(.27,.50),(.25,.53),(0,.53)],RING_ if (i%3) else TIN,ROOT,64,.02).location=(x,sy*4.6,-.34)
    for i in range(36): mlcc(-5.2+.30*i,sy*3.85,math.pi/2 if i%5 else 0,1.1,-.34)
# ---------- processor ----------
DZ=.20; die=flat("die",sbox(-1.15,-1.45,1.15,1.45),ZI+.02+DZ/2,DZ,DSIDE,ROOT,.008); top=obj("dtop",[(-1.135,-1.435,0),(1.135,-1.435,0),(1.135,1.435,0),(-1.135,1.435,0)],[(0,1,2,3)],CPU,par=ROOT); top.location=(0,0,ZI+.02+DZ+.0015)
# ---------- memory towers ----------
NL=8; TH=.052; GP=.020; BH=.07; TX,TY=2.28,1.30
def plate(n,x,y,th,side,topm,par): # thin chip: clean edge, picture on top
    o=flat(n,sbox(-x/2,-y/2,x/2,y/2),th/2,th,side,par,.004,2)
    p=None
    if topm: p=obj(n+"t",[(-x/2+.006,-y/2+.006,0),(x/2-.006,-y/2+.006,0),(x/2-.006,y/2-.006,0),(-x/2+.006,y/2-.006,0)],[(0,1,2,3)],topm,par=par); p.location=(0,0,th+.001)
    return o,p
def multi(n,vs,fs,mat,par,ang=40): return obj(n,vs,fs,mat,ang,par)
def cyls(n,pts,r,z0,z1,mat,par,N=10):
    vs=[];fs=[]
    for x,y in pts:
        b=len(vs); vs+=[(x+r*math.cos(2*math.pi*i/N),y+r*math.sin(2*math.pi*i/N),z) for z in(z0,z1) for i in range(N)]; fs+=[(b+i,b+(i+1)%N,b+N+(i+1)%N,b+N+i) for i in range(N)]+[tuple(b+N+i for i in range(N)),tuple(b+N-1-i for i in range(N))]
    return multi(n,vs,fs,mat,par)
VPT=[(-.36+.72*i/11,-.10+.20*j/3) for i in range(12) for j in range(4)]; ph={(round(x,3),round(y,3)):RR.random() for x,y in VPT}; near=lambda c: ph[min(ph,key=lambda q:(q[0]-c.x)**2+(q[1]-c.y)**2)]
TW=[]; HERO=None
bm0=None
for sx in(-1,1):
    for j,y in enumerate((-TY,0,TY)):
        hero=(sx==-1 and j==0); e=empty("tw",ROOT); e.location=(sx*TX,y,ZI+.02); a,b=(MEMS,MEMT) if hero else (MEMS2,MEMT2)
        plate("base",.98,.80,BH,BASET if hero else MEMS2,None,e); LY=[]
        for k in range(NL):
            l=empty("ly",e); l.location=(0,0,BH+GP+k*(TH+GP)); sd,tp=plate("dr",.90,.72,TH,a,b if (hero or k==NL-1) else None,l)
            if hero or True:
                if bm0 is None: o=cyls("bp",VPT+[(-.40+.08*i,s*.30) for i in range(11) for s in(1,-1)],.0125,-GP,0,BUMP,l,8); bm0=o.data
                else: o=bpy.data.objects.new("bp",bm0); sc.collection.objects.link(o); o.parent=l
            LY.append((l,sd,tp,o))
        if hero:
            HERO=(e,LY)
        else: pass
        TW.append((e,sx,y,LY))
HE,HL=HERO; VIA=[]
for k,(l,sd,tp,bp) in enumerate(HL): VIA.append(None)
HT=BH+NL*(TH+GP); VI=cyls("via",VPT,.0115,.004,HT-.006,TSV,HE,10); phase(VI,near)
# ---------- data lanes between tower and processor ----------
NLN=48; LW=.0062; PITCH=.0158; LNS=[]
def lanes(n,ids,mat,x0,x1,y0,par):
    vs=[];fs=[]
    for i in ids:
        y=(i-(NLN-1)/2)*PITCH; b=len(vs); vs+=[(x0,y-LW/2,0),(x1,y-LW/2,0),(x1,y+LW/2,0),(x0,y+LW/2,0)]; fs.append((b,b+1,b+2,b+3))
    o=multi(n,vs,fs,mat,par); o.location=(0,y0,ZI+.0025); R=np.random.RandomState(11); q=R.rand(NLN); phase(o,lambda c: float(q[int(round(c.y/PITCH+(NLN-1)/2))])); return o
FEW=(15,24,33)
for e,sx,y,LY in TW:
    x0,x1=sorted((sx*1.17,sx*(TX-.50))); h=(sx==-1 and y<0); LNS.append((lanes("la",[i for i in range(NLN) if i in FEW],LANE,x0,x1,y,ROOT),lanes("lb",[i for i in range(NLN) if i not in FEW],LANE2,x0,x1,y,ROOT),sx,h))
LG=[area((-5,-7,7),(-.5,-.5,0),4.2,520,(.82,.91,1),9),area((7,-4,5),(0,0,0),3.0,300,(.80,.90,1),8),area((2,8,6),(0,0,0),4.,200,(.66,.82,1),9),area((-7.5,2.5,1.6),(-2,0,.1),1.4,90,(1,.60,.32),4)]
LG[2].visible_glossy=False; LG[0].data.energy=560
CG=area((0,0,1.1),(0,0,0),2.2,0,(1,.16,.06),2.6); CG.visible_glossy=False
def bg_plane():
    m=bpy.data.materials.new("bdm"); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N=t.nodes.new; e=N("ShaderNodeEmission"); o=N("ShaderNodeOutputMaterial"); tc=N("ShaderNodeTexCoord"); g=N("ShaderNodeTexGradient"); g.gradient_type="SPHERICAL"; mp=N("ShaderNodeMapping"); mp.vector_type="TEXTURE"; mp.inputs["Scale"].default_value=(24,34,1); c=N("ShaderNodeValToRGB"); c.color_ramp.interpolation="EASE"; q=c.color_ramp.elements; q[0].color=(.0010,.0011,.0017,1); q[1].color=(.020,.026,.042,1)
    for a,b in ((tc.outputs["Object"],mp.inputs[0]),(mp.outputs[0],g.inputs[0]),(g.outputs[0],c.inputs[0]),(c.outputs[0],e.inputs[0]),(e.outputs[0],o.inputs[0])): t.links.new(a,b)
    camera((0,-5,1),(0,0,1),50,2); q=obj("bdp",[(-90,-110,0),(90,-110,0),(90,110,0),(-90,110,0)],[(0,1,2,3)],m,par=sc.camera); q.location=(0,0,-60); q.visible_glossy=False; q.visible_diffuse=False
bg_plane(); setup(540,960,int(os.environ.get("SMP","8"))); sc.view_settings.exposure=-.30; sc.cycles.adaptive_threshold=.08; sc.cycles.adaptive_min_samples=4; sc.cycles.transparent_max_bounces=28
def kids(o): return [c for k in o.children for c in [k]+kids(k)]
