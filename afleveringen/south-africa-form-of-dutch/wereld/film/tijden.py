# tijden.py MODULE van tot : wat gebeurt er wanneer (uit de code van de scene)
import re,sys
s=open(sys.argv[1]+'.js').read();A,B=float(sys.argv[2]),float(sys.argv[3]);R=[]
for m in re.finditer(r'(s5|ss|klap|val|cl)\(\(?t[,-]\s*([0-9.]+)[^,)]{0,14}[,)]\s*/?\s*([0-9.]+)?',s):
    a=float(m.group(2));R.append((a,m.group(3) or '',s[max(0,m.start()-46):m.start()].replace('\n',' ')))
R=[r for r in R if A<=r[0]<=B];R.sort(key=lambda r:r[0]);u=set()
for a,b,c in R:
    k=(a,b)
    if k in u:continue
    u.add(k);print(f"{a:7.2f}-{b:7s} {c[-44:]}")
