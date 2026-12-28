# ondertitels.py : Engelse ondertitels (SRT) uit de opgenomen stem, op woordtijd. jaartallen als cijfers
import json,re
D=(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/');Z=json.load(open(D+'zinnen.json'));W=json.load(open(D+'woorden.json'))
T={'twenty':20,'thirty':30,'forty':40,'fifty':50,'sixty':60,'seventy':70,'eighty':80,'ninety':90};E={w:i for i,w in enumerate('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split())}
def jaar(m):
    a=E[m[1].lower()]*100;b=m[2].lower().split('-');n=T.get(b[0]) if b[0] in T else E.get(b[0],0);return str(a+n+(E[b[1]] if len(b)>1 else 0))
R=re.compile(r'\b(sixteen|seventeen|eighteen|nineteen) ((?:twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)(?:-(?:one|two|three|four|five|six|seven|eight|nine))?)\b',re.I)
def cijfers(s):
    s=re.sub(r'the sixteen twenties','the 1620s',s,flags=re.I);return R.sub(jaar,s)
def tc(t):t=max(0,t);return '%02d:%02d:%02d,%03d'%(t//3600,t//60%60,int(t)%60,round((t%1)*1000)%1000)
def breek(s,n=42):
    if len(s)<=n:return s
    w=s.split();best=None
    for i in range(1,len(w)):
        a,b=' '.join(w[:i]),' '.join(w[i:]);sc=max(len(a),len(b))+(0 if a[-1] in ',;:' else 4)+(6 if w[i-1].lower() in('the','a','of','to','and','in','on','by','their','his') else 0)
        if best is None or sc<best[0]:best=(sc,a+'\n'+b)
    return best[1]
if __name__=='__main__':
    U=[];k=0
    for z in Z:
        tx=z.get('tekst') or z['t'];ws=tx.split();n=len(ws);tt=W[k:k+n];k+=n
        # stukken van hooguit 84 tekens, liefst na een leesteken
        i=0
        while i<n:
            j=i;L=0
            while j<n and L+len(ws[j])+1<=84:L+=len(ws[j])+1;j+=1
            if j<n:
                q=[m for m in range(i+2,j) if ws[m-1][-1] in ',;:.?!"' and sum(len(w)+1 for w in ws[i:m])>24]
                if q:j=q[-1]
                elif n-j<3:j-=3
            U.append([tt[i],tt[j-1],' '.join(ws[i:j])]);i=j
    out=[];van=lambda w:w['van'] if isinstance(w,dict) else w[1];tot=lambda w:w['tot'] if isinstance(w,dict) else w[2]
    for q,(a,b,s) in enumerate(U):
        t0=van(a)-.05;t1=tot(b)+.35
        if q+1<len(U):t1=min(t1,van(U[q+1][0])-.09)
        t1=max(t1,t0+.7);out.append('%d\n%s --> %s\n%s\n'%(q+1,tc(t0),tc(t1),breek(cijfers(s))))
    open(D+'ondertitels-en.srt','w').write('\n'.join(out));print(len(out),'ondertitels; langste regel',max(len(l) for o in out for l in o.split('\n')[2:]));print('\n'.join(out[6:10]))
