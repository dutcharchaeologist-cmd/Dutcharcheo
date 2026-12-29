# stand.py : hoeveel van de film is berekend en ingepakt
import json,os
D=(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/');L={'%d%s'%(r['m'],r['id']):r for r in json.load(open(D+'hdbron/shotlijst.json'))};S=set(os.listdir(D+'seg'));H=set(int(x[:5]) for x in os.listdir(D+'hdf') if x.endswith('.jpg'));V=open(D+'vrij.txt').read().split()
fr=lambda k:(round(L[k]['t0']*24),round(L[k]['t1']*24));kl=[k for k in L if '%05d_p%d_%s.mp4'%(fr(k)[0],L[k]['m'],L[k]['id']) in S];n=sum(b-a for a,b in map(fr,kl));los=sum(1 for k in L if k not in kl for q in range(*fr(k)) if q in H)
print('ingepakt %d van %d shots, %d beelden; los klaar %d; nog te rekenen %d van 18960; niet vrij: %s'%(len(kl),len(L),n,los,18960-n-los,[k for k in L if k not in V]))
for m in range(1,13):
    o=[k for k in L if L[k]['m']==m and k not in kl]
    if o:print('scene',m,'open:',' '.join(o))
