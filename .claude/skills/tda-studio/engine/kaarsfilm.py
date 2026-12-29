"""Kaars gaat uit, en brandt weer in een ander jaar. python kaarsfilm.py PLAN.json UITMAP [--beelden ..|--deel k/n]"""
import sys,os,json,numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy import ndimage as nd
A=sys.argv;L=json.load(open(A[1]));BS=os.path.dirname(os.path.abspath(A[1]));OUT=A[2];os.makedirs(OUT,exist_ok=True)
W,H=1280,720;FPS=24;NF=int(L['seconden']*FPS)
lin=lambda f:(np.asarray(Image.open(os.path.join(BS,f)).convert('RGB').resize((W,H),Image.LANCZOS)).astype(np.float32)/255)**2.2
LI,DO=lin(L['licht']),lin(L['donker'])*L.get('nacht',.16);yy,xx=np.mgrid[0:H,0:W].astype(np.float32);ss=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
fx,fy=L['vlam'][0]*W,L['vlam'][1]*H;fh=L['vlam'][2]*H;uit,aan=L['uit'],L['aan'];F=lambda s:ImageFont.truetype(os.path.join(BS,L.get('letter','EBGaramond-Italic.ttf')),s)
def tx(jr,rg):
    im=Image.new('L',(W,H));d=ImageDraw.Draw(im);d.text((92,150),jr,font=F(150),fill=255);d.text((98,330),rg,font=F(42),fill=235);return (np.asarray(im).astype(np.float32)/255)[...,None]
T1,T2=tx(*L['voor']),tx(*L['na']);r=np.random.default_rng(5);rn=nd.gaussian_filter1d(r.standard_normal(NF+50),1.6);rn/=rn.std();sw=nd.gaussian_filter1d(r.standard_normal(NF+50),7);sw/=sw.std()
def niveau(f):
    t=f/FPS;v=1+.045*rn[f]
    if t>uit-.7:v*=1-.45*ss(t,uit-.7,uit-.45)*(1-ss(t,uit-.42,uit-.22));v*=1-float(ss(t,uit-.12,uit+.10))      # windvlaag, dan uit
    if t>=aan:v=(1+.045*rn[f])*float(ss(t,aan,aan+.9))*(1+.25*np.exp(-((t-aan-.35)/.16)**2))
    return max(0,v)
NO=[nd.zoom(nd.gaussian_filter(np.random.default_rng(i).standard_normal((40,24)),1),(H*2/40,W/24),order=3)[:H*2,:W] for i in(1,2)]
for f in ([int(v) for v in A[A.index('--beelden')+1].split(',')] if '--beelden' in A else (lambda k,n:range(NF)[k::n])(*map(int,(A[A.index('--deel')+1] if '--deel' in A else '0/1').split('/')))):
    t=f/FPS;v=niveau(f);c=DO+(LI-DO)*v;gl=np.exp(-np.hypot(xx-fx,(yy-fy+fh*.5)*.9)/(120))[...,None]
    c=c+gl*np.array([.30,.105,.018],np.float32)*v
    if v>.01:                                                                            # vlam
        g=float(ss(t,uit-.7,uit-.45)) if t<uit else 0;h=fh*(.55+.5*min(v,1.1))*(1+.05*rn[f]);u=(fy-yy)/h;ben=(sw[f]*.035+g*.55*(1-ss(t,uit-.42,uit-.2)))*np.clip(u,0,1.3)**1.7*h
        b=np.interp(u,[-.06,0,.10,.25,.45,.7,.9,1.0],[0,.055,.115,.142,.120,.066,.024,0])*fh*(.75+.3*min(v,1));d=np.abs(xx-fx-ben);k=np.clip((b-d)/(b*.45+1.2),0,1)*(b>.3);k=nd.gaussian_filter(k,1.1)
        kern=np.stack([k*3.0,k*(1.35+.5*ss(u,.1,.4)),k*(.35+.7*ss(u,.12,.42)*(1-ss(u,.65,1)))],2);bl=(k*(1-ss(u,.02,.16)))[...,None];kern=kern*(1-.75*bl)+bl*np.array([.05,.14,.5],np.float32);c=c+kern*min(1,v*1.3)
    q=t-uit
    if -.05<q<aan-uit+1.0:                                                               # gloeiende pit en rook
        e=np.exp(-max(q,0)/.55);c=c+np.exp(-((xx-fx)**2+(yy-fy+5)**2)/18)[...,None]*np.array([2.6,.55,.06],np.float32)*e
        hg=(fy-yy);n1=NO[0][(np.arange(H)+int(q*105))%(H*2)][:,int(fx)];n2=NO[1][(np.arange(H)+int(q*150)+300)%(H*2)][:,int(fx)]
        for amp,n,br,st in((46,n1,1.0,.105),(34,n2,1.3,.07)):
            x0=fx+amp*np.clip(hg[:,0]/190,0,1.6)**1.25*n*2.2;w=(2.0+br*np.clip(hg,0,None)*.065);s=np.exp(-((xx-x0[:,None])/w)**2)*(2.2/w)**.55*ss(hg,2,14)*(1-ss(hg,60+q*150,130+q*190))*float(ss(q,0,.25))*float(1-ss(q,1.3,2.4+.5))
            c=c+(s*st)[...,None]*np.array([.80,.86,1.0],np.float32)
    a=T1*float(1-ss(t,uit,uit+.1)) if t<uit+.2 else T2;c=c+a*np.array([.80,.50,.22],np.float32)*(v*(.75+.25*np.exp(-np.hypot(xx-fx,yy-fy)/900))[...,None])
    Image.fromarray((np.clip(1-np.exp(-c*1.25)*1.0 if False else c/(1+.18*c),0,1)**(1/2.2)*255+.5).astype(np.uint8)).save(f'{OUT}/{f:04d}.png')
print('KLAAR',flush=True)
