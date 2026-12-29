# meet4.py : meet van elk geluid de duur, gemiddelde sterkte en waar de klappen zitten
import subprocess,os,json,numpy as np
from concurrent.futures import ThreadPoolExecutor
R=48000;M={}
def doe(f):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','geluid4/'+f,'-ac','1','-ar',str(R),'-f','f32le','-'],capture_output=True).stdout,np.float32).astype(np.float64);n=len(x)//2400;e=np.sqrt((x[:n*2400].reshape(n,2400)**2).mean(1)+1e-12);d=20*np.log10(e);p=20*np.log10(np.abs(x).max()+1e-9);i=np.argsort(-e)[:200];top=[]
    for k in i:
        if all(abs(k-q)>8 for q in top):top.append(int(k))
        if len(top)>=5:break
    return f[:-4],dict(duur=round(len(x)/R,2),rms=round(float(20*np.log10(np.sqrt((x**2).mean())+1e-9)),1),p90=round(float(np.percentile(d,90)),1),piek=round(float(p),1),klap=[round(k*.05,2) for k in sorted(top)])
with ThreadPoolExecutor(4) as ex:
    for n,m in ex.map(doe,sorted(os.listdir('geluid4'))):
        if n!='meet':M[n]=m
json.dump(M,open('meet4.json','w'));print('\n'.join(f"{n:12s} {m['duur']:7.1f}s rms {m['rms']:6.1f} p90 {m['p90']:6.1f} piek {m['piek']:6.1f} klap {m['klap']}" for n,m in M.items()))
