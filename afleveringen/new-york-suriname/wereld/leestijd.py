# leestijd.py [GRENS] : per bronregel hoeveel seconden de camera rustig genoeg is om het voorwerp echt te zien (beeldpunten per beeld, op 1920 breed)
import json,sys,numpy as np
D=__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/';G=float(sys.argv[1]) if len(sys.argv)>1 else 9;V={}
for m,a,b in json.load(open(D+'stukken.json')):
    try:J=json.load(open(D+'tempo_%s.json'%m))
    except Exception:continue
    for i,x in enumerate(J['r']):V[J['a']+i]=x
R=[]
for a,b,_,r in json.load(open(D+'teksten.json')):
    f=[V[n] for n in range(int(a*24)-6,int(b*24)+7) if n in V]
    if not f:continue
    R.append((sum(x<G for x in f)/24,min(f),a,b,r[0]))
for s,m,a,b,r in sorted(R)[:int(sys.argv[2]) if len(sys.argv)>2 else 34]:print('%d:%04.1f tot %d:%04.1f  rustig %.2f s (laagste %.1f)  %s'%(a//60,a%60,b//60,b%60,s,m,r))
print(len(R),'regels; middelste rustige tijd %.1f s'%np.median([q[0] for q in R]))
