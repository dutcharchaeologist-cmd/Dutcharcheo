"""Tekst, bronregels, vignet en filmkorrel over de beelden.  python montj.py INMAP UITMAP k/n/a/b [breedte]"""
import sys,os,numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy import ndimage as nd
A=sys.argv;IN,OUT=A[1],A[2];W=int(A[4]) if len(A)>4 else 1280;H=W*9//16;Z=W/1280;FPS=24;B='/tmp/claude-0/s/482401277063/scratchpad/indonesie/werk/';F_=B+'wereld/film/tex/EBGaramond-Italic.ttf'
ss=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
FT={}
def woord(s,g):
    g=int(g*Z);k=(s,g)
    if k not in FT:
        f=ImageFont.truetype(F_,g);w=int(f.getlength(s))+int(90*Z);im=Image.new('L',(w,int(g*1.6)));ImageDraw.Draw(im).text((40*Z,g*.12),s,font=f,fill=255);FT[k]=(np.asarray(im).astype(np.float32)/255,f.getlength(s))
    return FT[k]
IV,GO,OR=(1,.94,.80),(.98,.80,.50),(1,.50,.16);TX=[];CR=[];HIT=[]
def rij(ws,g,x,y,uit,mid=False,kl=IV,fo=.18):
    """woorden komen elk op hun eigen moment binnen en staan dan stil; ws = [(woord, tijd[, kleur])]"""
    sp=g*Z*.24;L=[woord(w[0],g)[1] for w in ws];T=sum(L)+sp*(len(ws)-1);x=x*W-(T/2 if mid else 0)
    for w,l in zip(ws,L):TX.append((w[0],g,x,y*H,w[1],uit,w[2] if len(w)>2 else kl,fo));x+=l+sp
def J(s,a,b,g=150,k=GO,x=.055,y=.60):rij([(w,a+i*.16) for i,w in enumerate(s.split(' '))],g,x,y,b,kl=k)
exec(open(B+'tafel/teksti.py').read())
def plak(c,m,x,y,kl,a,sch=.85):
    x,y=int(round(x))-int(40*Z),int(round(y));h,w=m.shape;x0,y0,x1,y1=max(0,x),max(0,y),min(W,x+w),min(H,y+h)
    if x1<=x0 or y1<=y0:return
    q=m[y0-y:y1-y,x0-x:x1-x][...,None]*a;s=np.clip(nd.gaussian_filter(m,9*Z)*1.7,0,1)[y0-y:y1-y,x0-x:x1-x][...,None]*a*sch;r=c[y0:y1,x0:x1];r=r*(1-s);c[y0:y1,x0:x1]=r*(1-q)+np.array(kl,np.float32)*q
def tekst(c,t):
    for s,g,x,y,t0,t1,kl,fo in TX:
        if not t0<=t<t1:continue
        k=min(1,(t-t0+1/FPS)/.13);u=min(1,(t1-t)/fo);m=woord(s,g)[0];b=(7*(1-k)+9*(1-u))*Z
        plak(c,nd.gaussian_filter(m,b) if b>.3 else m,x,y,kl,k*u)
    for s,a,b in CR:
        q=ss(t,a,a+.4)*(1-ss(t,b-.4,b))
        if q>0:m,l=woord(s,19);plak(c,m,W-24*Z-l,H-40*Z,(.88,.80,.64),q*.9,.8)
VG=(1-.42*ss(np.hypot((xx-W/2)/W,(yy-H/2)/H),.30,.72))[...,None]
def beeld(f):
    t=f/FPS;c=np.asarray(Image.open(f'{IN}/{f:05d}.jpg').convert('RGB').resize((W,H),Image.LANCZOS)).astype(np.float32)/255;sx=sy=0
    for a,k in HIT:
        q=t-a
        if 0<=q<.5:e=k*Z*np.exp(-q*11);sx+=e*np.sin(q*95+a);sy+=e*np.cos(q*83)
    if abs(sx)+abs(sy)>.3:c=nd.shift(c,(sy,sx,0),order=1,mode='nearest')
    c=c*VG;tekst(c,t);r=np.random.default_rng(f);g=nd.gaussian_filter(r.standard_normal((H//2,W//2)).astype(np.float32),.7);g=np.repeat(np.repeat(g,2,0),2,1)[...,None];c=c+g*.021*(.32+np.sqrt(np.clip(c.mean(2,keepdims=True),0,1)))
    return (np.clip(c,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True);k,n,a,b=map(int,A[3].split('/'))
    for f in range(a,b)[k::n]:
        p=f'{OUT}/{f:05d}.jpg'
        if not os.path.exists(p) and os.path.exists(f'{IN}/{f:05d}.jpg'):Image.fromarray(beeld(f)).save(p,quality=95,subsampling=0)
    print('KLAAR',flush=True)
