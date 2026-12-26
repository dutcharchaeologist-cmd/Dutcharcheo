# eigen geluidjes voor het proefje (geen muziek): druppels, koperen letters, duik, zee en wind
import numpy as np,wave
from scipy import signal as sg
R=48000;D=18.75;N=int(R*D);rg=np.random.default_rng(4);L=np.zeros(N);Q=np.zeros(N);tt=np.arange(N)/R
def zet(x,t,v=1,p=0.):
    i=int(t*R);x=x[:max(0,N-i)];L[i:i+len(x)]+=x*v*np.sqrt(.5*(1-p));Q[i:i+len(x)]+=x*v*np.sqrt(.5*(1+p))
def ruis(d,lo,hi,o=2):
    x=rg.standard_normal(int(d*R)+2000);s=sg.butter(o,[lo,hi],'band',fs=R,output='sos');return sg.sosfilt(s,x)[2000:]
def env(d,a,b,c=2.):
    n=int(d*R);u=np.arange(n)/R;return np.clip(u/a,0,1)**1.5*np.clip((d-u)/b,0,1)**c
def druppel(f0,s):
    d=.16;u=np.arange(int(d*R))/R;f=f0*(1+1.5*np.clip(u/.07,0,1)**1.4);y=np.sin(2*np.pi*np.cumsum(f)/R)*np.exp(-u*34)*np.clip(u/.002,0,1);z=ruis(d,1800,7000)*np.exp(-u*160)*.10;return (y+z)*s
def koper(s):
    d=1.1;u=np.arange(int(d*R))/R;y=sum(a*np.sin(2*np.pi*f*u+q)*np.exp(-u*k) for f,a,k,q in ((2140,.30,17,0),(3380,.22,22,1),(4710,.14,30,2),(6890,.08,42,.4),(1230,.18,20,.7)));y+=np.sin(2*np.pi*150*u)*np.exp(-u*55)*.9;y+=ruis(d,500,5200)*np.exp(-u*190)*.6;return y*s*np.clip(u/.0008,0,1)
def vlaag(d,lo,hi,s,piek=.5):
    n=int(d*R);u=np.arange(n)/n;e=np.where(u<piek,(u/piek)**2,((1-u)/(1-piek))**1.6);return ruis(d,lo,hi)[:n]*e*s
# kamer en papier
k=ruis(10.2,60,420)*.010*env(10.2,.6,1.2);zet(k,0);zet(vlaag(2.4,180,1500,.055,.45),0.05,1,-.2);zet(vlaag(.5,1800,8000,.018,.3),.25,1,.3)
for f,t,p in ((430,2.45,.35),(500,3.10,.12),(390,3.75,-.10),(560,4.40,-.32)): zet(druppel(f,.42),t,1,p);zet(druppel(f*1.6,.12),t+.09,1,p)
for t,s,p in ((2.89,.20,.35),(3.54,.18,.12),(4.19,.21,-.1),(4.84,.19,-.32),(6.59,.22,.05)): zet(koper(s),t,1,p)
for i in range(4): zet(vlaag(.55,900,5200,.030,.5),5.10+.13*i,1,-.3+.2*i)
# duik in de letter
zet(vlaag(3.0,40,240,.55,.88),7.05);zet(vlaag(2.6,300,2600,.10,.90),7.4)
b=ruis(1.3,60,900)*env(1.3,.01,1.25,2.2)*.42;zet(b,9.72)
for i in range(16): zet(druppel(rg.uniform(170,520),rg.uniform(.05,.16)),9.80+rg.uniform(0,.75),1,rg.uniform(-.7,.7))
# zee: golven op verschillende tempo's, met wind
z=np.zeros((2,N));op=np.clip((tt-9.85)/1.5,0,1)**1.4*np.clip((D-tt)/.9,0,1)
for c in (0,1):
    x=ruis(D,70,900,1)[:N];y=ruis(D,700,6500,1)[:N];m=.55+.45*np.sin(2*np.pi*tt/4.7+c*1.1+.6)*np.sin(2*np.pi*tt/7.3+c);m2=np.clip(m,0,2)**2.2;w=ruis(D,220,760,1)[:N]*(.5+.5*np.sin(2*np.pi*tt/6.1+2+c*.7));z[c]=(x*.085*m+y*.040*m2+w*.030)*op
L+=z[0];Q+=z[1]
# scheepshout, zacht
for t,f,p in ((13.1,310,.4),(16.0,265,.45)):
    d=.7;u=np.arange(int(d*R))/R;fr=f*(1+.10*np.sin(2*np.pi*3.1*u)+.12*u);y=sg.sawtooth(2*np.pi*np.cumsum(fr)/R)*np.sin(np.pi*u/d)**2*(.6+.4*np.sign(np.sin(2*np.pi*41*u)));s=sg.butter(2,[260,1500],'band',fs=R,output='sos');zet(sg.sosfilt(s,y),t,.020,p)
Y=np.stack([L,Q],1);Y=np.tanh(Y*1.15);Y/=max(1e-6,np.abs(Y).max())/.80;w=wave.open('geluid.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(R);w.writeframes((Y*32767).astype('<i2').tobytes());w.close()
for a,b in ((0,2),(2.4,5),(7,9.7),(9.7,10.6),(11,18)): print('%.1f-%.1f s  gemiddeld %.1f dB'%(a,b,20*np.log10(np.sqrt((Y[int(a*R):int(b*R)]**2).mean())+1e-9)))
