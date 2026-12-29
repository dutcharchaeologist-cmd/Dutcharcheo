# pingtest.py : zit er in een los geluid een heldere toon die blijft nazingen (een ping of bel)?
import sys,csv,numpy as np,subprocess
from scipy.signal import stft
D=(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/');SR=48000
def lees(n):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',D+'geluid2/'+n+'.mp3','-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout,np.float32)
def toon(x,naam):
    f,t,Z=stft(x,SR,nperseg=4096,noverlap=3072);P=20*np.log10(np.abs(Z)+1e-9);b=(f>900)&(f<12000);P=P[b];f=f[b]
    med=np.stack([np.median(P[max(0,i-24):i+25],0) for i in range(len(f))]);top=P.max();Q=(P-med>16)&(P>top-38);best=(0,0,0)
    for i in range(len(f)):
        r=q=0
        for v in Q[i]:
            r=r+1 if v else 0;q=max(q,r)
        d=q*1024/SR
        if d>best[0]:best=(d,f[i],float((P[i]-med[i]).max()))
    return '%-10s lengte %.1f s, langste heldere toon %.2f s bij %.0f Hz (%.0f dB boven de omgeving)'%(naam,len(x)/SR,*best)
L=[r for r in csv.reader(open(D+'geluidslijst_film.csv'))][1:];N={}
for r in L:N[r[1]]=N.get(r[1],0)+1
for n in sorted(N):print(toon(lees(n),n),'|',N[n],'keer')
