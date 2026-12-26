import sys,os
B='/tmp/claude-0/s/482401277063/scratchpad/';sys.path.insert(0,B+'tafel');import mont as m,numpy as np
from PIL import Image
from scipy import ndimage as nd
A=sys.argv;OUT=A[1]
m.CR[:]=[('Rijksmuseum, NG-NM-825',9.9,13.3),('N. Visscher, Orbis terrarum nova et accuratissima tabula · Rijksmuseum',14.3,17.4),('Relief exaggerated · illustrative model',18.0,21.3),('East India House, Amsterdam, 1663–64 · Rijksmuseum',23.0,26.2),('Batavia, c. 1662 · Rijksmuseum',28.0,30.3),('Illustrative model',36.6,39.2),('Illustrative documents',44.6,49)]
m.TX[:]=[(s,g,x,y,a,34.35 if abs(b-35.1)<.01 else b,k,o) for s,g,x,y,a,b,k,o in m.TX]
HIT=[(.5,7),(1.15,9),(1.8,14),(22.35,4),(27.75,5),(45.27,6),(56.12,8)]+[(t,3) for t in(42.55,42.85,43.15,43.45,43.75)]
def beeld(f):
    t=f/24;c=m.ld(f'{B}wereld/fr/{f:04d}.jpg');sx=sy=0
    for a,k in HIT:
        q=t-a
        if 0<=q<.5:e=k*np.exp(-q*11);sx+=e*np.sin(q*95+a);sy+=e*np.cos(q*83)
    if abs(sx)+abs(sy)>.3:c=nd.shift(c,(sy,sx,0),order=1,mode='nearest')
    c=c*m.VG;m.tekst(c,t);r=np.random.default_rng(f);g=nd.gaussian_filter(r.standard_normal((360,640)).astype(np.float32),.7);g=np.repeat(np.repeat(g,2,0),2,1)[...,None];c=c+g*.022*(.30+np.sqrt(np.clip(c.mean(2,keepdims=True),0,1)))
    return (np.clip(c,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True);k,n=map(int,A[A.index('--deel')+1].split('/')) if '--deel' in A else (0,1)
    for f in ([int(v) for v in A[A.index('--beelden')+1].split(',')] if '--beelden' in A else range(m.NF)[k::n]):Image.fromarray(beeld(f)).save(f'{OUT}/{f:04d}.jpg',quality=96,subsampling=0)
    print('KLAAR',flush=True)
