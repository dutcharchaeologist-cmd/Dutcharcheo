# gelcheck.py : waar is het geluid (zonder stem) het hardst, en waar zit het te dicht op de stem?
import numpy as np
from scipy.io import wavfile
R=48000;y=wavfile.read('mx/ruw.wav',mmap=True)[1];v=wavfile.read('vo3.wav',mmap=True)[1];n=min(len(y),len(v))//4800;db=lambda x:20*np.log10(np.sqrt((x**2).mean(-1))+1e-7)
E=np.zeros(n);V=np.zeros(n)
for a in range(0,n,2000):
    b=min(n,a+2000);w=v[a*4800:b*4800].astype(np.float32)/32768;m=y[a*4800:b*4800].mean(1);E[a:b]=db((m-w).reshape(-1,4800));V[a:b]=db(w.reshape(-1,4800))
print('hardste geluiden zonder stem:');i=np.argsort(-E);k=[]
for j in i:
    if all(abs(j-q)>15 for q in k):k.append(int(j))
    if len(k)>=16:break
print('  '.join(f"{int(j/10//60)}:{j/10%60:04.1f} {E[j]:.0f}" for j in sorted(k)))
s=(V>-26);r=V-E;print('stem boven geluid: midden %.0f dB, 5%% laagste %.0f dB'%(np.median(r[s]),np.percentile(r[s],5)));L=np.where(s&(r<9))[0];g=[]
for j in L:
    if not g or j-g[-1][1]>8:g.append([int(j),int(j)])
    else:g[-1][1]=int(j)
print('te dicht op de stem:',' '.join(f"{a/10:.1f}-{b/10:.1f}" for a,b in g if b-a>=2)[:900])
p=np.abs(y).max(1);print('boven 0 dB:',int((p>1).sum()),'monsters')
w=E.reshape(-1);print('stilste stukken zonder stem',' '.join(f"{a}:{np.median(E[a*10:a*10+100]):.0f}" for a in range(0,790,30)))
