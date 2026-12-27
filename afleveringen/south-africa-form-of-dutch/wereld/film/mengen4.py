# mengen.py UIT.wav VAN TOT   : stem en geluiden voor een stuk film. aanwijzingen staan in cues.py
import sys,json,subprocess,os,numpy as np
from scipy import signal as sg
from scipy.io import wavfile
VS=os.environ.get('VS','2');MAP={'1':'geluid/','2':'geluid2/','3':'geluid3/','4':'geluid4/'}[VS];R=48000;UIT,A0,B=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]);A=A0-1.5;N=int((B-A)*R);rg=np.random.default_rng(5)
C_={}
def laad(n):
    if n not in C_:C_[n]=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',MAP+'%s.mp3'%n,'-ac','2','-ar',str(R),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(np.float64)
    return C_[n]
def filt(x,lo=None,hi=None):
    if lo:x=sg.sosfilt(sg.butter(2,lo,'high',fs=R,output='sos'),x,axis=0)
    if hi:x=sg.sosfilt(sg.butter(2,hi,'low',fs=R,output='sos'),x,axis=0)
    return x
exec(open({'1':'cues.py','2':'cues2.py','3':'cues3.py','4':'cues4.py'}[VS]).read())
# cue: (geluid, filmtijd, begin in bestand, duur, dB, pan, infade, uitfade, {lo,hi,tempo,lus})
bed=np.zeros((N,2));hit=np.zeros((N,2))
for c in CUES:
    n,t,o,d,db,pan,fi,fu=c[:8];k=c[8] if len(c)>8 else {}
    if t+d<A or t>B:continue
    x=laad(n);m=int(d*R);tp=k.get('tempo',1.)
    if tp!=1.:
        q=int(m*tp)+R;s=x[int(o*R):int(o*R)+q];i=np.arange(0,len(s)-1,tp);j=i.astype(int);s=s[j]*(1-(i-j))[:,None]+s[np.minimum(j+1,len(s)-1)]*(i-j)[:,None]
    elif k.get('lus'):
        s=x[int(o*R):];xf=R//2;L=[]
        while sum(len(a) for a in L)<m+xf*4:L.append(s)
        y=L[0].copy();u=np.linspace(0,1,xf)[:,None]
        for a in L[1:]:y[-xf:]=y[-xf:]*np.sqrt(1-u)+a[:xf]*np.sqrt(u);y=np.concatenate([y,a[xf:]])
        s=y
    else:s=x[int(o*R):int(o*R)+m]
    s=s[:m].copy();s=filt(s,k.get('lo'),k.get('hi'));e=np.ones(len(s));a=int(fi*R);b=int(fu*R)
    if a:e[:a]*=np.sin(np.linspace(0,np.pi/2,a))[:len(e)]**1.5
    if b:e[-b:]*=np.cos(np.linspace(0,np.pi/2,min(b,len(e))))**1.5
    if 'env' in k:tt=np.arange(len(s))/R;e*=np.interp(tt,[p[0] for p in k['env']],[p[1] for p in k['env']])
    s=s*e[:,None]*10**(db/20);s[:,0]*=np.sqrt(1-pan);s[:,1]*=np.sqrt(1+pan);i=int((t-A)*R);i0=max(0,-i);i=max(0,i);s=s[i0:i0+N-i];(bed if k.get('bed') else hit)[i:i+len(s)]+=s
sr,v=wavfile.read('vo3.wav' if VS in '34' else 'vo.wav');v=v[max(0,int(A*R)):int(A*R)+N].astype(np.float64)/32768;v=np.pad(v,(max(0,-int(A*R)),0));v=np.pad(v,(0,N-len(v)))
# de omgeving wijkt een beetje als de stem spreekt
env=np.sqrt(sg.sosfiltfilt(sg.butter(1,3,'low',fs=R//100,output='sos'),(v[:N//100*100].reshape(-1,100)**2).mean(1)).clip(0));duck=1-.42*np.clip(env/.045,0,1);duck=np.interp(np.arange(N),np.arange(len(duck))*100+50,duck)
galm=np.zeros((int(.9*R),2));tt=np.arange(len(galm))/R;galm[:]=rg.standard_normal(galm.shape)*np.exp(-tt*7.5)[:,None];galm=filt(galm,250,4200);galm/=np.sqrt((galm**2).sum())
nat=np.stack([sg.fftconvolve(hit[:,c],galm[:,c])[:N] for c in (0,1)],1)*.22
gel=bed*duck[:,None]+hit*(1-.25*(1-duck))[:,None]+nat
if os.environ.get('LOS'):      # losse sporen voor de maker: stem apart en geluiden apart, samen precies de mix
    fo=int(2.0*R);uit=np.ones((N-int(1.5*R),1))
    if B>=790.9:uit[-fo:,0]*=np.cos(np.linspace(0,np.pi/2,fo))
    np.save(UIT.replace('.npy','_stem.npy'),(np.repeat(v[:,None],2,1)[int(1.5*R):]*uit).astype(np.float32));np.save(UIT.replace('.npy','_geluid.npy'),(gel[int(1.5*R):]*uit).astype(np.float32));sys.exit()
y=v[:,None]*1.0+gel
y=y[int(1.5*R):]
if B>=790.9:fo=int(2.0*R);y[-fo:]*=np.cos(np.linspace(0,np.pi/2,fo))[:,None]
np.save(UIT,y.astype(np.float32));q=lambda z:20*np.log10(np.sqrt((z**2).mean())+1e-9);print('%.0f-%.0f stem %.1f dB, omgeving %.1f, tikken %.1f'%(A0,B,q(v),q(bed),q(hit)))
