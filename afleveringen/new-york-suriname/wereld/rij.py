# rij.py [lengte] : maakt rij.txt met alle blokken van de film (STUK A B), klaar voor ./pool5.sh 4 rij.txt
import json,os,sys
D=os.path.dirname(os.path.abspath(__file__))+'/';L=int(sys.argv[1]) if len(sys.argv)>1 else 170;Q=[]
for m,a,b in json.load(open(D+'stukken.json')):
    n=max(1,round((b-a)/L));Q+=['%s %d %d'%(m,a+(b-a)*k//n,a+(b-a)*(k+1)//n) for k in range(n)]
open(D+'rij.txt','w').write('\n'.join(Q)+'\n');print(len(Q),'blokken')
