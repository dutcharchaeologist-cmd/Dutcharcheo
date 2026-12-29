# samen.py GELUID.wav UIT.wav VAN TOT : stem en geluid samen, geluid zakt weg onder de stem, op -14 LUFS met ware piek onder -1 dBTP
import sys,subprocess,re,numpy as np
from scipy.signal import butter,sosfilt,resample_poly
from scipy.ndimage import minimum_filter1d,uniform_filter1d,maximum_filter1d
D=(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/');SR=48000;G,U,A,B=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4])
def lees(p,ch):
    r=subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac',str(ch),'-ar',str(SR),'-'],capture_output=True).stdout;return np.frombuffer(r,np.float32).reshape(-1,ch).copy()
n=int((B-A)*SR);v=lees(D+'vo.wav',1)[int(A*SR):int(A*SR)+n];g=lees(D+G,2)[:n]
v=np.pad(v,((0,max(0,n-len(v))),(0,0)));g=np.pad(g,((0,max(0,n-len(g))),(0,0)))
# omhullende van de stem: vooruitkijken 120 ms, loslaten 450 ms
e=np.sqrt(uniform_filter1d(v[:,0]**2,int(.03*SR)));aan=(e>10**(-42/20)).astype(np.float32);aan=maximum_filter1d(aan,int(.24*SR));k=np.zeros(n,np.float32);st=SR//200;blok=aan[::st];y=0.;L=[]
for a in blok:
    y+=(a-y)*(1-np.exp(-1/(200*(.06 if a>y else .30))));L.append(y)
k=np.interp(np.arange(n),np.arange(len(L))*st,L).astype(np.float32);duik=10**(-7.5*k/20)
# de stem krijgt een beetje ruimte: het geluid iets minder rond 1 tot 4 kHz zolang er gesproken wordt
b=sosfilt(butter(1,[1000,4200],'band',fs=SR,output='sos'),g,axis=0).astype(np.float32);g=(g-b*(.30*k)[:,None])*duik[:,None]
m=v*1.0+g
f=int(.02*SR);m[:f]*=np.linspace(0,1,f)[:,None]
def meet(x):
    r=subprocess.run(['ffmpeg','-hide_banner','-nostats','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','ebur128=peak=true','-f','null','-'],input=x.astype(np.float32).tobytes(),capture_output=True).stderr.decode();s=r[r.rfind('Summary'):];return float(re.search(r'I:\s*(-?[\d.]+)',s)[1]),float(re.search(r'Peak:\s*(-?[\d.]+)',s)[1]),float(re.search(r'LRA:\s*(-?[\d.]+)',s)[1])
def grens(x,db=-2.6):
    p=np.abs(resample_poly(x,4,1,axis=0)).max(1);p=p[:len(x)*4].reshape(-1,4).max(1);c=10**(db/20);r=np.minimum(1,c/np.maximum(p,1e-9));w=int(.005*SR);r=minimum_filter1d(r,2*w+1);r=uniform_filter1d(r,2*w+1);return x*r[:,None]
x=m
for _ in range(4):
    I,P,_l=meet(x);x=grens(x*10**((-14-I)/20))
print('stem+geluid: I %.1f LUFS, ware piek %.1f dBTP, LRA %.1f'%meet(x))
subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-c:a','pcm_s24le',D+U],input=x.astype(np.float32).tobytes())
