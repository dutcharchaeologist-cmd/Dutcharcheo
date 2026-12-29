"""Montage opening versie 2. python mont.py UITMAP [--beelden ..|--deel k/n]"""
import sys,os,glob,json,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy import ndimage as nd
A=sys.argv;OUT=A[1];os.makedirs(OUT,exist_ok=True);W,H=1280,720;FPS=24;NF=1366;B='/tmp/claude-0/s/482401277063/scratchpad/';F_=B+'verf/EBGaramond-Italic.ttf'
ss=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
ld=lambda p:np.asarray(Image.open(p).convert('RGB').resize((W,H),Image.LANCZOS)).astype(np.float32)/255
O=3.4;KC=[(13.45,.9),(14.2,1.9),(15.5,5.0),(16.7,6.7),(21.9,11.0)]
def film(n,t):
    f=sorted(glob.glob(n));return ld(f[int(np.clip(t*FPS,0,len(f)-1))])
def bron(f):
    t=f/FPS
    if t<.5 or 2.45<=t<3.2:return None
    if 13.45<=t<21.9:return film(B+'verf/duik/*.png',float(np.interp(t,*zip(*KC))))
    if 35.2<=t<39.3:return film(B+'tafel/schip24/*.png',5.2+(t-35.2)*1.25)
    if 39.3<=t<41.3:return film(B+'tafel/kaars24/*.png',t-39.3)
    if t>=56.2:return None
    p=f'{B}tafel/vol/{f:04d}.png'
    if not os.path.exists(p):p=f'{B}tafel/fr/{f:04d}.png'
    if not os.path.exists(p):p=f'{B}tafel/fr/{f-1:04d}.png'
    return ld(p)
FT={}
def woord(s,g):
    k=(s,g)
    if k not in FT:
        f=ImageFont.truetype(F_,g);w=int(f.getlength(s))+90;im=Image.new('L',(w,int(g*1.6)));ImageDraw.Draw(im).text((40,g*.12),s,font=f,fill=255);FT[k]=(np.asarray(im).astype(np.float32)/255,f.getlength(s))
    return FT[k]
IV,GO,OR=(1,.94,.80),(.98,.80,.50),(1,.50,.16)
def rij(ws,g,x,y,uit,mid=False,kl=IV,fo=.18):
    """woorden komen elk op hun eigen moment binnen en staan dan stil"""
    sp=g*.24;L=[woord(w[0],g)[1] for w in ws];T=sum(L)+sp*(len(ws)-1);x=x*W-(T/2 if mid else 0);R=[]
    for w,l in zip(ws,L):R.append((w[0],g,x,y*H,w[1],uit,w[2] if len(w)>2 else kl,fo));x+=l+sp
    return R
TX=[]
TX+=rij([('1616',n_(.24))],250,.055,.50,7.95)
sys.path.insert(0,B+'tafel');from stem import nieuw as n_
TX+=rij([('Why',n_(11.90)),('did',n_(12.20)),('Australia',n_(12.38))],118,.5,.19,17.0,True)
TX+=rij([('never',n_(12.88)),('become',n_(13.30)),('Dutch?',n_(13.68),OR)],118,.5,.36,17.0,True)
TX+=rij([('a',n_(17.10)),('desert',n_(17.28))],150,.06,.62,20.2)
TX+=rij([('settlements',n_(27.12))],150,.06,.62,30.35)
TX+=rij([('a',n_(31.54)),('colony',n_(31.68))],150,.06,.62,35.1)
TX+=rij([('promising',n_(36.24))],150,.05,.04,39.25)
TX+=rij([('They',n_(37.5)),('still',n_(37.68)),('said',n_(37.94))],96,.07,.30,41.1,kl=IV)
TX+=rij([('no.',n_(38.30),(.96,.90,.80))],210,.065,.40,41.1)
CR=[('Rijksmuseum, NG-NM-825',9.9,13.3),('N. Visscher, Orbis terrarum nova et accuratissima tabula · Rijksmuseum',14.3,17.2),('Relief exaggerated',17.8,21.8),('East India House, Amsterdam, 1663–64 · Rijksmuseum',22.9,26.4),('Batavia, c. 1662 · Rijksmuseum',27.4,30.4),('Illustrative model',35.6,39.2),('Illustrative documents',44.6,49)]
def plak(c,m,x,y,kl,a,sch=.85):
    x,y=int(round(x))-40,int(round(y));h,w=m.shape;x0,y0,x1,y1=max(0,x),max(0,y),min(W,x+w),min(H,y+h)
    if x1<=x0 or y1<=y0:return
    q=m[y0-y:y1-y,x0-x:x1-x][...,None]*a;s=np.clip(nd.gaussian_filter(m,9)*1.7,0,1)[y0-y:y1-y,x0-x:x1-x][...,None]*a*sch;r=c[y0:y1,x0:x1];r=r*(1-s);c[y0:y1,x0:x1]=r*(1-q)+np.array(kl,np.float32)*q
def tekst(c,t):
    for s,g,x,y,t0,t1,kl,fo in TX:
        if not t0<=t<t1:continue
        k=min(1,(t-t0+1/FPS)/.13);u=min(1,(t1-t)/fo);m=woord(s,g)[0];b=7*(1-k)+9*(1-u)
        plak(c,nd.gaussian_filter(m,b) if b>.3 else m,x,y,kl,k*u)
    if 9.95<=t<13.3:                                            # jaartallen razen voorbij: 1616 tot Cook in 1770
        q=np.clip((t-9.95)/2.75,0,1);j=int(round(1616+154*(1-(1-q)**2.2)));v=(154*2.2*(1-q)**1.2/2.75)/FPS;g=190;m,l=woord(str(j),g);bl=min(9,v*2.2)
        plak(c,nd.gaussian_filter1d(m,bl,axis=0) if bl>.4 else m,W*.95-l,H*.24,GO if j==1770 else IV,ss(t,9.93,10.05)*(1-ss(t,13.1,13.3)))
        if t>=n_(9.98):
            k=min(1,(t-n_(9.98))/.13);m,l=woord('Captain Cook',64);plak(c,nd.gaussian_filter(m,6*(1-k)) if k<1 else m,W*.945-l,H*.56,IV,k*(1-ss(t,13.1,13.3)))
    for s,a,b in CR:
        q=ss(t,a,a+.4)*(1-ss(t,b-.4,b))
        if q>0:m,l=woord(s,19);plak(c,m,W-24-l,H-40,(.88,.80,.64),q*.9,.8)
SN=[13.45,21.9,35.2];HIT=[(.5,9),(1.15,12),(1.8,18),(12.72,5),(45.27,7),(56.12,14)]+[(t,4) for t in(42.55,42.85,43.15,43.45,43.75)]
VG=(1-.42*ss(np.hypot((xx-W/2)/W,(yy-H/2)/H),.30,.72))[...,None]
def beeld(f):
    t=f/FPS;c=bron(f);c=np.zeros((H,W,3),np.float32) if c is None else c.copy()
    if 13.45<=t<16.9:c=c*np.array([1.10,1.0,.84],np.float32)
    if 13.45<=t<17:c*=1-.22*(1-ss(t,16.2,17))
    for s in SN:                                                 # zwiep over de las
        d=(t-s)*FPS+.5
        if abs(d)<4.6:n=int(190*(1-abs(d)/4.6)**1.5);c=nd.uniform_filter1d(c,n,axis=1,mode='nearest') if n>2 else c;c*=1+.12*(1-abs(d)/4.6)
    if 39.3<=t<41.3:c*=float(1-ss(t,41.12,41.28))
    if 41.3<=t<41.75:c*=float(.15+.85*ss(t,41.3,41.75))*(1+.5*float(np.exp(-((t-41.42)/.05)**2)))
    sx=sy=0
    for a,m in HIT:
        q=t-a
        if 0<=q<.5:e=m*np.exp(-q*11);sx+=e*np.sin(q*95+a);sy+=e*np.cos(q*83)
    if abs(sx)+abs(sy)>.3:c=nd.shift(c,(sy,sx,0),order=1,mode='nearest')
    if 1.95<t<2.45:c*=float(1-ss(t,2.1,2.44))
    if t>=3.2 and t<3.6:c*=float(ss(t,3.2,3.55))
    c*=VG;tekst(c,t);r=np.random.default_rng(f);g=nd.gaussian_filter(r.standard_normal((H//2,W//2)).astype(np.float32),.7);g=np.repeat(np.repeat(g,2,0),2,1)[...,None];c=c+g*.020*(.35+np.sqrt(np.clip(c.mean(2,keepdims=True),0,1)))
    return (np.clip(c,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    for f in ([int(v) for v in A[A.index('--beelden')+1].split(',')] if '--beelden' in A else (lambda k,n:range(NF)[k::n])(*map(int,(A[A.index('--deel')+1] if '--deel' in A else '0/1').split('/')))):Image.fromarray(beeld(f)).save(f'{OUT}/{f:04d}.png')
    print('KLAAR',flush=True)
