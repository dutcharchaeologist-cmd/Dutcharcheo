import json,numpy as np,sys
def lees(p):
    b=open(p,'rb').read();n=int(np.frombuffer(b[:4],'<i4')[0]);return json.loads(b[4:4+n]),b[4+n:]
if __name__=='__main__':
  for p in sys.argv[1:]:
    k,B=lees(p);P=[]
    print(p,k['hand'],k['greep'])
    for d in k['delen']:
        if d['naam'] in('broek','huid','jas','hemd','vest','gordel','manchet'):P.append((d['naam'],np.frombuffer(B,'<f4',d['n']*3,d['pos']).reshape(-1,3)))
    Q=np.concatenate([q for n,q in P if n in('broek','huid')])
    print('     z:',*['%5.2f'%z for z in np.arange(-.24,.25,.04)])
    for x in np.arange(-.04,.33,.03):
        r=[]
        for z in np.arange(-.24,.25,.04):
            m=(abs(Q[:,0]-x)<.015)&(abs(Q[:,2]-z)<.02)&(Q[:,1]<.17);r.append('%5.3f'%Q[m,1].max() if m.any() else '  -  ')
        print('%5.2f'%x,*r)
    for n,q in P:
        if n not in('broek','huid'):
            m=(q[:,1]<.2)&(abs(q[:,2])<.09);print(n,'buik voorkant x',q[m,0].max() if m.any() else None,'laagste',q[:,1].min())
