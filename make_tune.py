"""Draws the date-day tune (8 bars, 100 bpm) and saves music.mp3. The page loops 2.0s to 21.2s."""
import numpy as np, subprocess, wave
R=44100;S=.15;LEN=128*S;DUR=22.2
mix=np.zeros((int(R*(DUR+3)),2));rng=np.random.default_rng(7)
hz=lambda m:440*2**((m-69)/12)
def put(t,x,v,a,d,pan):
    n=len(x);tt=np.arange(n)/R
    e=np.where(tt<a,tt/a,(.0001/v)**((tt-a)/d))*v
    q=(pan+1)*np.pi/4;i=int(t*R)
    mix[i:i+n]+=(x*e)[:,None]*np.array([np.cos(q),np.sin(q)])
def osc(t,f,v,a,d,pan=0,drop=0):
    tt=np.arange(int((a+d)*R))/R
    fr=np.where(tt<.05,drop*(f/drop)**(tt/.05),f) if drop else np.full(len(tt),f)
    put(t,np.sin(2*np.pi*np.cumsum(fr)/R),v,a,d,pan)
def hiss(t,v,d,lo,hi,pan):
    n=int((d+.004)*R);F=np.fft.rfft(rng.standard_normal(n));f=np.fft.rfftfreq(n,1/R);F[(f<lo)|(f>hi)]=0
    x=np.fft.irfft(F,n);put(t,x/np.abs(x).max(),v,.004,d,pan)
def keys(t,m,v,p):osc(t,hz(m),v,.012,1.1,p);osc(t,hz(m)*2,v*.22,.008,.5,p);osc(t,hz(m)*1.003,v*.5,.02,1.2,-p)
def pluck(t,m,v,p):osc(t,hz(m),v,.004,.5,p);osc(t,hz(m)*4,v*.2,.002,.09,p)
chords=[[53,57,60,64],[52,55,59,62],[50,57,60,65],[48,55,59,64],[53,57,60,64],[55,59,62,64],[57,60,64,67],[55,60,64,67]]
bass=[41,40,38,36,41,43,45,43]
mel=[(2,76),(5,79),(8,81),(14,79),(18,76),(22,74),(34,72),(37,74),(40,76),(46,74),(50,72),(54,67),(66,76),(69,79),(72,81),(76,84),(78,81),(82,79),(86,76),(98,76),(101,74),(104,72),(110,69),(114,72),(118,74)]
for n in range(2):
    for i in range(128):
        t=(n*128+i)*S+(.012 if i%2 else 0)
        if t>=DUR:break
        b,k=i>>4,i%16
        if k in(0,6,11):
            for j,m in enumerate(chords[b]):keys(t+j*.008,m,.1 if k else .15,(j-1.5)*.3)
        if k in(0,3,6,10):
            f=hz(bass[b]+(12 if k==10 else 0));osc(t,f,.22 if k==10 else .4,.01,.38,0,f*1.7);osc(t,f*2,.07,.01,.25)
        if k in(0,8,14):osc(t,48,.3 if k==14 else .55,.003,.2,0,130)
        if k in(3,6,12):osc(t,820,.06,.001,.05,.25);hiss(t,.1,.05,1300,2700,.25)
        hiss(t,.06 if k%4==2 else .028,.045,6000,10000,-.3)
    for i,m in mel:
        for e,v,q in((0,.2,.15),(3,.07,-.5),(6,.03,.5)):
            t=(n*128+i+e)*S
            if t<DUR:pluck(t,m,v,q)
mix=mix[:int(R*DUR)];mix=np.tanh(mix*1.1);mix*=.8/np.abs(mix).max()
a,b=int(2*R),int((2+LEN)*R);w=2000
print('peak',np.abs(mix).max(),'rms',np.sqrt((mix**2).mean()),'join tonal diff',np.abs(mix[a:a+w]-mix[b:b+w]).max())
with wave.open('tune.wav','wb') as f:
    f.setnchannels(2);f.setsampwidth(2);f.setframerate(R);f.writeframes((mix*32767).astype('<i2').tobytes())
subprocess.run(['ffmpeg','-y','-loglevel','error','-i','tune.wav','-b:a','112k','music.mp3'],check=True)
