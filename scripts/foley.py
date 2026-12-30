"""Render an original non-musical Foley library. Python 3 + numpy."""
import wave, numpy as np
from pathlib import Path
A=Path(__file__).resolve().parents[1]/'assets'
R=48000
rng=np.random.default_rng(74)
def write(file,x):
    with wave.open(str(file),'wb') as f:
        f.setparams((1 if x.ndim==1 else x.shape[1],2,R,0,'NONE',''))
        f.writeframes((np.clip(x,-1,1)*32766).astype('<i2').tobytes())
def band(n,l,h):
    f=np.fft.rfftfreq(n,1/R)
    y=np.fft.irfft(np.fft.rfft(rng.standard_normal(n))*np.minimum(1,(f/l)**2)/np.maximum(1,(f/h)**3),n)
    return y/y.std()
def save(name,x):
    write(A/(name+'.wav'),x*.78/np.max(abs(x)))
def time(s):return np.arange(round(s*R))/R
def burst(t,start,tail):
    a=np.maximum(0,t-start)
    return (1-np.exp(-a*1100))*np.exp(-a/tail)
if __name__=='__main__':
    t=time(.48)
    for i in range(4):
        y=0
        for start,amp in [(.004,1),(.078+.008*i,.47)]:
            f=88+i*7
            y+=amp*burst(t,start,.059)*(band(len(t),55,185)*.45+np.sin(6.283*t*f)+.24*band(len(t),470,1740))
            y+=.25*burst(t,start,.012)*band(len(t),850,3400)
        save('step'+str(i),y)
    for name,l,h in [('sleeve',260,1360),('turn',115,690),('reach',350,2500)]:
        save(name,band(len(t),l,h)*np.sin(np.pi*t/.48)**3*(1+.17*np.sin(54*t)))
    for name,duration in [('paper',.48),('fold',.73),('release',.28)]:
        t=time(duration)
        y=band(len(t),960,5900)*.12
        for a in rng.uniform(0,duration*.77,22):
            y+=burst(t,a,rng.uniform(.004,.024))*band(len(t),580,4200)*rng.uniform(.15,.9)
        save(name,y*np.sin(np.pi*t/duration))
    t=time(12)
    tracks=[]
    for i in range(2):
        y=.25*band(len(t),70,340)+.56*band(len(t),440,3100)+.12*band(len(t),1900,6700)
        for start in rng.uniform(.01,11.91,360):
            a=int(start*R);u=time(.085)
            y[a:a+len(u)]+=burst(u,0,.013)*(np.sin(6.28*u*(rng.uniform(480,2200)+3200*u))+band(len(u),640,3600)*.46)*rng.uniform(.25,2.6)
        tracks.append(y)
    save('window-rain',np.stack(tracks,axis=1))
    save('room',band(len(t),55,230)+.28*band(len(t),250,1400))
    t=time(4)
    save('distant-thunder',(band(len(t),31,104)+.12*band(len(t),92,380))*sum(burst(t,a,b) for a,b in [(.1,.8),(.22,.9),(.79,.6),(1.21,.64)])*np.sin(np.pi*t/4))
