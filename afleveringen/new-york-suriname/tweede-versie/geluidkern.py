# geluidkern.py : bouwstenen voor het geluid: sfeer en losse effecten op twee sporen, stem erboven, samen op -14 LUFS
import numpy as np,subprocess,re
from scipy.signal import butter,sosfilt,resample_poly
from scipy.ndimage import minimum_filter1d,uniform_filter1d,maximum_filter1d
W=(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/');SR=48000;rg=np.random.default_rng(1673)
GD='geluid/';AMB={'schip','zee','kamer','wind','woud','vlag','lont','rol'};C={};LOG=[];SP={}
def begin(duur):
    n=int((duur+4)*SR);SP['sfeer']=np.zeros((n,2),np.float32);SP['effect']=np.zeros((n,2),np.float32)
def lees(n):
    r=subprocess.run(['ffmpeg','-v','error','-i',W+GD+n+'.mp3','-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout;return np.frombuffer(r,np.float32).reshape(-1,2).copy()
def luid(x):
    s=butter(2,[60,12000],'band',fs=SR,output='sos');y=sosfilt(s,x.mean(1));b=int(.2*SR);q=[np.sqrt((y[i:i+b]**2).mean()) for i in range(0,max(1,len(y)-b),b)] or [np.sqrt((y**2).mean())];return 20*np.log10(np.percentile(q,70)+1e-9)
def zet(n,t,dur,db,fi=.05,fo=.4,van=0,lp=0,hp=0,pan=0,snel=1.,piek=False,om=False):
    if n not in C:C[n]=lees(n)
    b=C[n];x=b[int(van*SR):int((van+dur*snel)*SR)].copy()
    if len(x)<200:print('LEEG',n,t,'lengte',len(b)/SR);return
    LOG.append((round(t,2),n,round(min(dur,len(x)/SR/snel),2),round(db,1)))
    if om:x=x[::-1].copy()
    if snel!=1:i=np.arange(0,len(x)-1,snel);x=np.stack([np.interp(i,np.arange(len(x)),x[:,k]) for k in(0,1)],1).astype(np.float32)
    if lp:x=sosfilt(butter(2,lp,'low',fs=SR,output='sos'),x,axis=0).astype(np.float32)
    if hp:x=sosfilt(butter(2,hp,'high',fs=SR,output='sos'),x,axis=0).astype(np.float32)
    g=10**((db-(20*np.log10(np.abs(x).max()+1e-9) if piek else luid(x)))/20)
    if not piek:c=10**((db+12)/20)/g;x=c*np.tanh(x/c)
    v=np.ones(len(x),np.float32);a,b_=min(int(fi*SR),len(x)),min(int(fo*SR),len(x));v[:a]=np.sin(np.linspace(0,np.pi/2,max(a,1)))[:a];v[len(v)-b_:]*=np.cos(np.linspace(0,np.pi/2,b_))
    x=x*(g*v)[:,None]*np.array([np.cos((pan+1)*np.pi/4),np.sin((pan+1)*np.pi/4)],np.float32)*1.414;M=SP['sfeer' if n in AMB else 'effect'];i=int(t*SR);j=min(len(M),i+len(x))
    if i<0:x=x[-i:];i=0;j=min(len(M),len(x))
    M[i:j]+=x[:j-i]
P=lambda n,t,db,dur=1.5,**k:zet(n,t,dur,db,piek=True,**{'fi':.004,**k})
def sfeer(n,a,b,db,fi=.35,fo=.35,**k):zet(n,a,b-a,db,fi=fi,fo=fo,**k)
def mix(uit,vo,A,B,db_sfeer=6.,db_effect=4.5):
    n=int((B-A)*SR);r=subprocess.run(['ffmpeg','-v','error','-ss',str(A),'-t',str(B-A),'-i',W+vo,'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout;v=np.frombuffer(r,np.float32).copy()[:n];v=np.pad(v,(0,n-len(v)))
    # stem: heel licht gelijkmatig, een klein beetje warmte weg onder de 110 Hz
    e=np.sqrt(np.maximum(0,uniform_filter1d(v.astype(np.float64)**2,int(.05*SR)))).astype(np.float32);over=np.maximum(0,20*np.log10(e+1e-9)+24)*.35;v=(v*10**(-uniform_filter1d(over,int(.03*SR))/20)).astype(np.float32);del e,over
    act=np.percentile(20*np.log10(np.sqrt(np.maximum(0,uniform_filter1d(v.astype(np.float64)**2,int(.4*SR))))+1e-9),80);v=(v*10**((-19.5-act)/20)).astype(np.float32)[:,None]
    s,f=(SP[k][int(A*SR):int(A*SR)+n] for k in('sfeer','effect'));e=np.sqrt(np.maximum(0,uniform_filter1d(v[:,0].astype(np.float64)**2,int(.03*SR))));aan=maximum_filter1d((e>10**(-40/20)).astype(np.float32),int(.24*SR));st=SR//200;y=0.;L=[]
    for a in aan[::st]:y+=(a-y)*(1-np.exp(-1/(200*(.06 if a>y else .30))));L.append(y)
    k=np.interp(np.arange(n),np.arange(len(L))*st,L).astype(np.float32)
    def duik(g,db):
        b=np.stack([sosfilt(butter(1,[1000,4200],'band',fs=SR,output='sos'),g[:,c]).astype(np.float32) for c in(0,1)],1);return (g-b*(.30*k)[:,None])*(10**(-db*k/20))[:,None]
    s=duik(s,db_sfeer).astype(np.float32);f=duik(f,db_effect).astype(np.float32);m=(v+s+f).astype(np.float32)
    def meet(x):
        r=subprocess.run(['ffmpeg','-hide_banner','-nostats','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','ebur128=peak=true','-f','null','-'],input=x.astype(np.float32).tobytes(),capture_output=True).stderr.decode();q=r[r.rfind('Summary'):];return float(re.search(r'I:\s*(-?[\d.]+)',q)[1]),float(re.search(r'Peak:\s*(-?[\d.]+)',q)[1])
    def grens(x,db=-2.4):
        # piekgrens in blokken van 20 s, met overlap, zodat het in het geheugen past
        c=10**(db/20);w=int(.005*SR);N=len(x);B_=20*SR;O=4096;p=np.empty(N,np.float32)
        for i in range(0,N,B_):
            i0=max(0,i-O);i1=min(N,i+B_+O);q=np.abs(resample_poly(x[i0:i1],4,1,axis=0)).max(1);q=q[:(i1-i0)*4].reshape(-1,4).max(1);j=min(N,i+B_);p[i:j]=q[i-i0:j-i0]
        r=np.minimum(1,c/np.maximum(p,1e-9)).astype(np.float32);r=uniform_filter1d(minimum_filter1d(r,2*w+1),2*w+1);return (x*r[:,None]).astype(np.float32)
    x=m;del m;C.clear()
    for _ in range(4):I,Pk=meet(x);x=grens(x*10**((-14-I)/20))
    print('mix: %.1f LUFS, ware piek %.1f dBTP'%meet(x));h=butter(2,[150,8000],'band',fs=SR,output='sos');vv,gg=sosfilt(h,v[:,0]),sosfilt(h,(s+f).mean(1));w=int(.5*SR);R=[]
    for i in range(0,n-w,w):
        a=np.sqrt((vv[i:i+w]**2).mean())
        if a>10**(-34/20):R.append((20*np.log10(a/(np.sqrt((gg[i:i+w]**2).mean())+1e-9)),round(A+i/SR,1)))
    R.sort();print('stem boven geluid: mediaan %.0f dB; krapst'%np.median([r[0] for r in R]),[(t,round(float(r),1)) for r,t in R[:8]])
    subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-c:a','pcm_s24le',W+uit],input=x.astype(np.float32).tobytes())
