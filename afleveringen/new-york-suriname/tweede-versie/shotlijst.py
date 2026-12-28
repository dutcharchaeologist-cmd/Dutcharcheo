# shotlijst uit de scènes: begin, eind, naam, stukken
import re,json
D=(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/');ST={1:0,2:11.35,3:64.9,4:111.7,5:212.3,6:252.7,7:342.7,8:437.4,9:525.8,10:593.7,11:654.4,12:703.3,13:790}
R=[]
for n in range(1,13):
    s=open(D+f'p{n}.js').read();V=[(float(a),b) for a,b in re.findall(r"\{van:(-?[\d.]+),id:'(\w+)'",s)];P=[]
    for m in re.finditer(r"\{id:'(\w+)',s:'(\w+)',n:(?:'(\w+)'|(\w+)).*?in:\[([^\]]*)\]\}",s):P.append((m[1],m[2],m[3] or m[4],re.findall(r"'(\w+)'",m[5]),float(o[1]) if (o:=re.search(r'op:([\d.]+)',m[0])) else None))
    for i,(a,b) in enumerate(V):
        t0=a if a>0 else ST[n];t1=V[i+1][0] if i+1<len(V) else ST[n+1];R.append(dict(m=n,id=b,t0=round(t0,2),t1=round(t1,2),st=[(p[2],p[4]) for p in P if b in p[3]]))
json.dump(R,open(D+'shotlijst.json','w'),indent=0)
if __name__=='__main__':
    for r in R:print('p%d %-3s %7.2f %7.2f %5.2f '%(r['m'],r['id'],r['t0'],r['t1'],r['t1']-r['t0']),' '.join(f"{a}{'@%.2f'%b if b else ''}" for a,b in r['st']))
