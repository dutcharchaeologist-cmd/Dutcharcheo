# mixfilm.py UIT.wav VAN TOT : stem, sfeer en effecten samen op -14 LUFS, ware piek onder -1 dBTP. meet ook hoe ver het geluid onder de stem blijft
import sys,subprocess,re,json,numpy as np
from scipy.signal import butter,sosfilt,resample_poly
from scipy.ndimage import minimum_filter1d,uniform_filter1d,maximum_filter1d
D=(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/');SR=48000;U,A,B=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]);n=int((B-A)*SR)
def lees(p,ch):
    r=subprocess.run(['ffmpeg','-v','error','-ss',str(A),'-t',str(B-A),'-i',D+p,'-f','f32le','-ac',str(ch),'-ar',str(SR),'-'],capture_output=True).stdout;x=np.frombuffer(r,np.float32).reshape(-1,ch).copy()[:n];return np.pad(x,((0,n-len(x)),(0,0)))
v=lees('vo_h.wav',1);s=lees('spoor_sfeer.wav',2);f=lees('spoor_effect.wav',2)
e=np.sqrt(uniform_filter1d(v[:,0]**2,int(.03*SR)));aan=maximum_filter1d((e>10**(-42/20)).astype(np.float32),int(.24*SR));st=SR//200;y=0.;L=[]
for a in aan[::st]:y+=(a-y)*(1-np.exp(-1/(200*(.06 if a>y else .30))));L.append(y)
k=np.interp(np.arange(n),np.arange(len(L))*st,L).astype(np.float32)
def duik(g,db):
    b=np.stack([sosfilt(butter(1,[1000,4200],'band',fs=SR,output='sos'),g[:,c]).astype(np.float32) for c in(0,1)],1);return (g-b*(.30*k)[:,None])*(10**(-db*k/20))[:,None]
s=duik(s,7.).astype(np.float32);f=duik(f,6.).astype(np.float32);m=(v+s+f).astype(np.float32)
def meet(x):
    r=subprocess.run(['ffmpeg','-hide_banner','-nostats','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','ebur128=peak=true','-f','null','-'],input=x.astype(np.float32).tobytes(),capture_output=True).stderr.decode();q=r[r.rfind('Summary'):];return float(re.search(r'I:\s*(-?[\d.]+)',q)[1]),float(re.search(r'Peak:\s*(-?[\d.]+)',q)[1]),float(re.search(r'LRA:\s*(-?[\d.]+)',q)[1])
def grens(x,db=-2.6,blok=20):
    # in blokken van 20 s met overlap, zodat het weinig geheugen kost
    c=10**(db/20);w=int(.005*SR);R=np.ones(len(x),np.float32);o=4*w
    for i in range(0,len(x),blok*SR):
        a,b=max(0,i-o),min(len(x),i+blok*SR+o);p=np.abs(resample_poly(x[a:b],4,1,axis=0)).max(1);p=p[:(b-a)*4].reshape(-1,4).max(1);r=np.minimum(1,c/np.maximum(p,1e-9));r=uniform_filter1d(minimum_filter1d(r,2*w+1),2*w+1);R[i:min(len(x),i+blok*SR)]=r[i-a:i-a+min(len(x),i+blok*SR)-i]
    return x*R[:,None],R
x=m;g=1.;GG=np.ones(n,np.float32)
for _ in range(4):
    I,P,_l=meet(x);q=10**((-14-I)/20);g*=q;x,R_=grens(x*q);GG*=(q*R_).astype(np.float32)
print('mix: I %.1f LUFS, ware piek %.1f dBTP, LRA %.1f, versterking %.1f dB'%(*meet(x),20*np.log10(g)))
# verhouding stem / rest per zin
h=butter(2,[150,8000],'band',fs=SR,output='sos');vv=sosfilt(h,v[:,0]);gg=sosfilt(h,(s+f).mean(1));R=[]
for i,z in enumerate(json.load(open(D+'zinnen.json'))):
    a,b=int((z['van']-A)*SR),int((z['tot']-A)*SR)
    if a<0 or b>n:continue
    R.append((20*np.log10((np.sqrt((vv[a:b]**2).mean())+1e-9)/(np.sqrt((gg[a:b]**2).mean())+1e-9)),i))
R.sort();print('stem boven geluid: mediaan %.0f dB; krapst'%np.median([r[0] for r in R]),[(i,round(float(r),1)) for r,i in R[:12]])
subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-c:a','pcm_s24le',D+U],input=x.astype(np.float32).tobytes())

if '--sporen' in sys.argv:
    import os;os.makedirs(D+'oplevering/losse-sporen',exist_ok=True)
    for naam,y_ in (('1-stem',v),('2-sfeer',s),('3-effecten',f)):
        y=(y_*GG[:,None]).astype(np.float32);subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac',str(y.shape[1]),'-i','-','-c:a','flac','-sample_fmt','s32','-bits_per_raw_sample','24',D+'oplevering/losse-sporen/%s.flac'%naam],input=y.tobytes());print(naam,round(os.path.getsize(D+'oplevering/losse-sporen/%s.flac'%naam)/1e6),'MB')
    print('som van de sporen wijkt hoogstens %.5f af van de mix'%float(np.abs((v+s+f)*GG[:,None]-x).max()))
