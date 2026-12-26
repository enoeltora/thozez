import numpy as np, random
from PIL import Image as PI, ImageDraw as PD, ImageFont as PF
rng=np.random.default_rng(2); r=random.Random(3); im=PI.new("L",(600,800),0); d=PD.Draw(im); f=PF.truetype("/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf",112); f.set_variation_by_name("Bold")
for a in range(6):
    for b in range(7): d.text((50+100*a,57+114*b),str(r.randint(0,9)),font=f,fill=255,anchor="mm")
yy,xx=np.nonzero(np.asarray(im)>128)
def one(n):
    k=rng.choice(len(xx),n); return np.stack([((xx[k]+rng.random(n))/600-.5)*1.75,rng.normal(0,.008,n),(.5-(yy[k]+rng.random(n))/800)*2.3+1.62],1)
np.save("dig.npy",np.vstack([one(5000),one(5000)]))
