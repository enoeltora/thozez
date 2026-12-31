import numpy as np, soundfile as sf, dyn as D
from scipy.signal import butter,sosfiltfilt
SR=48000; n=int(D.T*SR); t=np.arange(n)/SR; tk=np.arange(0,D.T,.02); d=np.array([np.linalg.norm(D.pa(x)-np.array([-.5,-7.5,0])) for x in tk]); g=1/(1+(d/4.5)**2)
g=np.maximum(g*((tk<3)|((tk>14.3)&(tk<21.4))|(tk>27.7)),np.interp(tk,[10.8,11.3,12.6,13.9],[0,.42,.42,0])); g=np.interp(t,tk,np.convolve(np.pad(g,4,mode="edge"),np.ones(9)/9,"valid")); f=465*(1+.035*np.sin(2*np.pi*2.3*t)+.02*np.sin(2*np.pi*5.1*t+1))*(1+.05*g); ph=2*np.pi*np.cumsum(f)/SR
x=sum(np.sin(k*ph+k)/k**1.25 for k in range(1,8))*(1+.18*np.sin(2*np.pi*13*t)); x=sosfiltfilt(butter(1,2600,"lowpass",fs=SR,output="sos"),x)*g; x*=.5/abs(x).max(); p=np.interp(tk,tk,[np.clip(D.pa(q)[0]/12,-.8,.8) for q in tk]); a=(np.interp(t,tk,p)+1)*np.pi/4; sf.write("wing.wav",np.stack([x*np.cos(a),x*np.sin(a)],1),SR)
