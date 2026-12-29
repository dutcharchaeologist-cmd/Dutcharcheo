import json,numpy as np,shutil,os,sys
p='afv/lo3mo.mens';o='afv/lo3mo_ruw.bak'
if not os.path.exists(o):shutil.copy(p,o)
b=open(o,'rb').read();n=int(np.frombuffer(b[:4],'<i4')[0]);k=json.loads(b[4:4+n]);B=bytearray(b[4+n:])
d=[d for d in k['delen'] if d['naam']=='jas'][0];q=np.frombuffer(B,'<f4',d['n']*3,d['pos']).reshape(-1,3).copy()
for x in np.arange(-.1,.09,.02):
    m=abs(q[:,0]-x)<.01;print(round(x,2),[(round(z,2),round(float(q[m&(abs(abs(q[:,2])-z)<.01),1].max(initial=0)),3)) for z in np.arange(0,.1,.02)])
Y0=float(sys.argv[1]);F=float(sys.argv[2]);m=(q[:,1]>Y0);print('punten',m.sum(),'top',q[:,1].max());q[m,1]=Y0+(q[m,1]-Y0)*F
B[d['pos']:d['pos']+d['n']*12]=q.astype('<f4').tobytes();open(p,'wb').write(b[:4+n]+bytes(B))
