# vlagtoets.py [MAP MET BEELDEN] : legt voor de negen momenten de vlaggen in de code naast forten.json, en maakt een vel met de beelden erbij
import json,re,sys,os
D=(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/');F=json.load(open((__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/')+'../forten.json'))['momenten'];Z=json.load(open(D+'zinnen.json'));z=lambda i:Z[i]['van'];e=lambda i:Z[i]['tot'];S=json.load(open(D+'stukken.json'))
def lijst(m):
    t=open(D+m+'.js').read();q=re.search(r"vlaggen:\{ny:(\[\[.*?\]\]),su:(\[\[.*?\]\])\}",t);f=lambda s:[(eval(a,{'z':z,'e':e}),b.strip("'")) for a,b in re.findall(r"\[([^\[\],]+),('?\w+'?)\]",s)];return f(q[1]),f(q[2])
def op(t):
    m=next(m for m,a,b in S if a/24<=t<b/24);n,s=lijst(m);w=lambda L:[v for a,v in L if a<=t][-1];return m,w(n),w(s)
# filmtijd waarop elk moment te zien is (kaart of maquette), gekozen op de rustige beelden
T={'m1':[(108.5,'coast and two flags')],'m2':[(228.5,'whole sea chart')],'m3':[(339.5,'Fort Zeelandia')],'m4':[(349.5,'the famous trade?')],'m5':[(404.0,'October 1667')],'m6':[(418.6,'spring 1668')],'m7':[(437.5,'map of early 1672')],'m8':[(521.0,'both Dutch')],'m9':[(626.5,'after November 1674')]}
if __name__=='__main__':
    R=[];ok=True
    for q in F:
        for t,oms in T.get(q['id'],[]):
            m,n,s=op(t);n='NL' if n=='WIC' else n;g=n==q['manhattan'] and s==q['suriname'];ok&=g;R.append([q['id'],q['label'],'%d:%04.1f'%(t//60,t%60),round(t*24),m,n,s,q['manhattan'],q['suriname'],'goed' if g else 'FOUT']);print(*R[-1])
    print('alle momenten kloppen' if ok else 'ER KLOPT IETS NIET')
    if len(sys.argv)>1:
        import cv2,numpy as np
        V=[]
        for r in R:
            c=[]
            for p in (sys.argv[1]%dict(m=r[4],f=r[3]),):
                i=cv2.imread(p)
                if i is None:i=np.zeros((360,640,3),np.uint8)
                i=cv2.resize(i,(640,360),interpolation=cv2.INTER_AREA);cv2.rectangle(i,(0,0),(640,24),(0,0,0),-1);cv2.putText(i,'%s %s  Manhattan %s  Suriname %s'%(r[2],r[1],r[7],r[8]),(6,17),0,.5,(90,230,255),1);c.append(i)
            V.append(c[0])
        while len(V)%3:V.append(np.zeros((360,640,3),np.uint8))
        cv2.imwrite(D+'vlaggenvel.jpg',np.vstack([np.hstack(V[i:i+3]) for i in range(0,len(V),3)]),[1,88])
