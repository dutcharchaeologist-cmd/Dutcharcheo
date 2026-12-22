"""Waterverf-overgang op oud papier. Werkt met elke foto, kaart of film.
python waterverf.py PLAN.json UITMAP [--beelden "0,60,120"] [--deel 0/3]
Lagen in PLAN.json worden van onder naar boven gestapeld; zie templates/waterverf.json."""
import sys,os,json,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy import ndimage as nd
A=sys.argv;PL=json.load(open(A[1]));OUT=A[2];BASE=os.path.dirname(os.path.abspath(A[1]));os.makedirs(OUT,exist_ok=True)
W,H=PL.get('maat',[1280,720]);U=H/720;FPS=PL.get('fps',24);NF=int(PL['seconden']*FPS)
FT=os.path.join(BASE,PL.get('letter','EBGaramond-Italic.ttf'));C=lambda *c:np.array(c,np.float32)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
def nz(s,seed):
    s=max(1,int(round(s*U)));a=np.random.default_rng(seed).standard_normal((H//s+8,W//s+8)).astype(np.float32);a=nd.gaussian_filter(a,1.1);a=nd.zoom(a,s,order=3)[:H,:W];return (a-a.mean())/a.std()
def fbm(b,seed,g=.55):
    o=0;k=1
    while b>=2:o=o+k*nz(b,seed+b);k*=g;b//=2
    return o/o.std()
ss=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
ip=lambda t,k:float(np.interp(t,[a for a,_ in k],[b for _,b in k]))
def papier(seed=3):
    ed=np.minimum(np.minimum(xx,W-xx),np.minimum(yy,H-yy))/(170*U)+.33*fbm(64,seed+6)
    p=C(.930,.872,.757)*(1+.016*fbm(128,seed)+.006*fbm(8,seed+2,.8))[...,None];p*=1-(1-ss(ed,-.25,1.1))[...,None]*C(.13,.21,.34)
    p*=1-ss(fbm(32,seed+18),1.5,2.6)[...,None]*C(.06,.10,.17);return np.clip(p*(1+.014*fbm(4,seed+28,.9)+.02*nz(2,seed+74))[...,None],0,1)
def was(seed,kl,l_licht=True):      # losse waterverf-was in eigen kleuren, bedoeld als achtergrond
    n=ss(fbm(256,seed,.6)+(yy/H-.5)*1.6,-1.6,1.6);q=np.linspace(0,1,len(kl));k=np.array(kl,np.float32);c=np.stack([np.interp(n,q,k[:,i]) for i in range(3)],2)
    w=ss(fbm(128,seed+1,.62),.15,.9)[...,None];k=.72 if l_licht else 0;c=c*(1-w*k)+C(.95,.93,.88)*w*k                        # wolkige lichte plekken
    r=fbm(64,seed+2,.6);c*=1-(np.exp(-(r/.05)**2)*.13)[...,None]                                       # opgedroogde randjes
    return np.clip(c*(1+.035*fbm(4,seed+3,.9))[...,None],0,1)
def veld(cx,cy,sx,sy,seed,vrij=None):
    cx,sx=cx*W,sx*W;cy,sy=cy*H,sy*H
    wx=xx+34*U*fbm(64,seed);wy=yy+34*U*fbm(64,seed+1);d=np.sqrt(((wx-cx)/sx)**2+((wy-cy)/sy)**2)+.060*fbm(128,seed+2)+.016*fbm(8,seed+3)
    if vrij:
        x0,y0,x1,y1=vrij;b=np.maximum(np.maximum(x0*W-xx,xx-x1*W)/(110*U),np.maximum(y0*H-yy,yy-y1*H)/(90*U));d+=.36*(1-ss(b+.25*fbm(64,seed+4),-.1,1.1))
    r=np.random.default_rng(seed);n1,n2=nz(32,seed+5),nz(8,seed+6)
    for _ in range(190):
        a=r.uniform(0,2*np.pi);q=r.uniform(.35,1.6);x=cx+np.cos(a)*q*sx;y=cy+np.sin(a)*q*sy;rad=U*r.choice([2.5,4,7,12,24,40],p=[.25,.25,.22,.15,.09,.04])
        x0,x1,y0,y1=[int(v) for v in(max(0,x-rad*2),min(W,x+rad*2),max(0,y-rad*2),min(H,y+rad*2))]
        if x1<=x0 or y1<=y0:continue
        z=np.s_[y0:y1,x0:x1];e=np.sqrt((xx[z]-x)**2+(yy[z]-y)**2)/rad*(1+.13*n1[z]+.05*n2[z]);s=d[z];np.copyto(s,np.minimum(s,(q-.10)+.64*np.maximum(e-.55,0)**2+(e>1.15)*9))
    return d
def verf(img,o,F,T):   # drie lagen: bleek, half, vol; elke laag droogt op met een donker randje
    a=np.zeros((H,W),np.float32);rim=a.copy()
    for off,k0,wd in((0,.26,.010),(-.055,.36,.012),(-.13,1.,.05)):
        x=T+off-F;k=ss(x,0,wd);a=a+(1-a)*k0*k;rim+=np.exp(-np.maximum(x,0)/.012)*(x>0)*(.10 if off else .07)
    a=a[...,None];c=o*(.42+.58*np.clip(img*1.12,0,1))*(1-a)+img*a;m=ss(T-F,0,.010)[...,None]
    return np.clip((o*(1-m)+c*m)*(1-rim[...,None]*C(.75,.6,.45)),0,1)
class Bron:
    def __init__(s,l):
        s.l=l;b=l['bron'];s.v=None
        if b=='papier':s.i=papier(l.get('zaad',3))
        elif b=='was':s.i=was(l.get('zaad',5),l['kleuren'],l.get('licht_was',True))
        elif b.lower().endswith(('.mp4','.mov','.webm')):
            f=os.path.join(BASE,b);r=subprocess.run(['ffmpeg','-v','error','-i',f,'-vf',f'fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE,check=True).stdout
            s.v=np.frombuffer(r,np.uint8).reshape(-1,H,W,3)
        else:
            im=Image.open(os.path.join(BASE,b)).convert('RGB');k=max(W/im.width,H/im.height);im=im.resize((round(im.width*k),round(im.height*k)),Image.LANCZOS);x,y=(im.width-W)//2,(im.height-H)//2;s.i=np.asarray(im.crop((x,y,x+W,y+H))).astype(np.float32)/255
    def at(s,t):return s.i if s.v is None else s.v[int(np.clip(t*FPS,0,len(s.v)-1))].astype(np.float32)/255
RAG,BL=26*U*nz(8,61),.88+.09*np.clip(fbm(8,63),-1.5,1.3)
class Tekst:
    def __init__(s,l):
        im=Image.new('L',(W,H));d=ImageDraw.Draw(im);f=ImageFont.truetype(FT,int(l['grootte']*U));s.x=l['x']*W-(d.textlength(l['tekst'],font=f)/2 if l.get('midden') else 0);d.text((s.x,l['y']*H),l['tekst'],font=f,fill=255);s.w=d.textlength(l['tekst'],font=f);s.m=np.asarray(im).astype(np.float32)/255;s.l=l;s.c=C(*l.get('kleur',(.17,.095,.05)))
    def op(s,c,t):
        a,b=s.l['van'],s.l['tot']
        if t<=a:return c
        q=s.x-60*U+(s.w+230*U)*min(1,(t-a)/(b-a));k=(s.m*ss(q-xx-RAG,0,46*U)*BL)[...,None];return c*(1-k)+s.c*k
class Voorwerp:        # uitgesneden echte foto (rond of met eigen alfakanaal), blijft onbewerkt
    def __init__(s,l):
        im=Image.open(os.path.join(BASE,l['bron'])).convert('RGBA');a=np.asarray(im).astype(np.float32)/255
        if 'cirkel' in l:
            cx,cy,r=[v*im.width for v in l['cirkel']];Y,X=np.mgrid[0:im.height,0:im.width];a[...,3]=np.clip((r-np.hypot(X-cx,Y-cy))/2+.5,0,1);im=Image.fromarray((a*255).astype(np.uint8)).crop([int(v) for v in(cx-r-2,cy-r-2,cx+r+2,cy+r+2)])
        s.im=im;s.l=l
    def op(s,c,t):
        l=s.l;h=l['hoogte']*H*(1+l.get('groei',0)*t);w=h*s.im.width/s.im.height;x,y=l['x']*W-w/2,l['y']*H-h/2;k=s.im.height/h
        o=np.asarray(s.im.resize((round(w),round(h)),Image.LANCZOS,reducing_gap=3) if False else s.im.transform((W,H),Image.AFFINE,(k,0,-x*k,0,k,-y*k),Image.BICUBIC)).astype(np.float32)/255
        o=np.concatenate([o[...,:3]*(ip(t,l['licht']) if 'licht' in l else 1)*(np.array([1,1-.25*(1-ip(t,l['licht'])),1-.55*(1-ip(t,l['licht']))],np.float32) if 'licht' in l else 1),o[...,3:]],2);a=o[...,3:];sh=nd.shift(nd.gaussian_filter(a[::4,::4,0],5*U),(3.5*U,2.5*U),order=1);sh=nd.zoom(sh,4,order=1)[:H,:W,None]
        c=c*(1-.55*sh*C(.75,.85,1));return c*(1-a)+o[...,:3]*a
class Verf:
    def __init__(s,l):s.l=l;s.b=Bron(l);s.F=veld(*l['midden'],*l['spreiding'],l.get('zaad',100),l.get('vrij'));s.k=[Voorwerp(x) for x in l.get('voorwerpen',[])]
    def op(s,c,t):
        t0=s.l['tijden'][0][0]
        if t<t0:return c
        T=ip(t,s.l['tijden'])
        if T<s.F.min():return c
        i=s.b.at(t-t0)
        for k in s.k:i=k.op(i,t-t0)
        rand=s.l.get('witte_rand',0)
        if rand:h=ss(T+rand-s.F,0,rand)[...,None];c=c*(1-h)+(c*.35+PAP*.65)*h
        return i if T-.2>s.F.max() else verf(i,c,s.F,T)
class Los:          # echte foto die zelf uit de verf komt, bovenop de vorige laag
    def __init__(s,l):s.l=l;s.v=Voorwerp(l);s.F=veld(l['x'],l['y'],*l['spreiding'],l.get('zaad',700))
    def op(s,c,t):
        t0=s.l['tijden'][0][0]
        if t<t0:return c
        T=ip(t,s.l['tijden']);i=s.v.op(c,t-t0)
        if T-.2>s.F.max():return i
        d=np.clip(np.abs(i-c).max(2)*60,0,1)[...,None];return c*(1-d)+verf(i,c,s.F,T)*d
class Foto:         # foto of film met rustige zoom: zoom=[[t,breedte,cx,cy],..] als deel van de foto
    def __init__(s,l):
        s.l=l;b=l['bron'];s.f=b.lower().endswith(('.mp4','.mov','.webm'))
        if s.f:s.b=Bron(l)
        else:
            im=Image.open(os.path.join(BASE,b)).convert('RGB');k=min(1,W*1.5/(im.width*min(z[1] for z in l['zoom'])));s.im=im.resize((round(im.width*k),round(im.height*k)),Image.LANCZOS)
        s.vg=(1-l.get('rand',.45)*ss(np.hypot((xx-W/2)/W,(yy-H/2)/H),.22,.72))[...,None]*C(*l.get('tint',(1,.94,.83)))*l.get('licht',1)
    def op(s,c,t):
        l=s.l
        if t<l['van']:return c
        if s.f:i=s.b.at(t-l['van']+l.get('begin',0))
        else:
            q=[z[0] for z in l['zoom']];e=np.interp(t,q,np.arange(len(q)));n=min(int(e),len(q)-2) if len(q)>1 else 0;f=e-n;f=f*f*(3-2*f) if len(q)>1 else 0
            z=[l['zoom'][n][j]*(1-f)+l['zoom'][min(n+1,len(q)-1)][j]*f for j in(1,2,3)];k=z[0]*s.im.width/W;x=z[1]*s.im.width-k*W/2;y=z[2]*s.im.height-k*H/2
            i=np.asarray(s.im.transform((W,H),Image.AFFINE,(k,0,x,0,k,y),Image.BICUBIC)).astype(np.float32)/255
        a=float(ss(t,l['van'],l['van']+l.get('fade',.6)));return c*(1-a)+i*s.vg*a
class Bijschrift:   # rustige tekst die in- en uitfadet
    def __init__(s,l):
        im=Image.new('L',(W,H));d=ImageDraw.Draw(im);f=ImageFont.truetype(FT,int(l['grootte']*U));w=d.textlength(l['tekst'],font=f);u=l.get('uitlijnen','links');x=l['x']*W-(w if u=='rechts' else w/2 if u=='midden' else 0);d.text((x,l['y']*H),l['tekst'],font=f,fill=255)
        s.m=np.asarray(im).astype(np.float32)/255;s.s=np.clip(nd.gaussian_filter(s.m,7*U)*1.5,0,1)*l.get('schaduw',.7);s.l=l;s.c=C(*l.get('kleur',(.95,.86,.68)))
    def op(s,c,t):
        l=s.l;a=float(ss(t,l['van'],l['van']+l.get('fade',.5))*(1-ss(t,l['tot']-l.get('fade',.5),l['tot'])))
        if a<=0:return c
        c=c*(1-a*s.s[...,None]);k=(a*s.m)[...,None];return c*(1-k)+s.c*k
class Vellen:       # papieren die op tafel schuiven; 'dicht' = gesloten brief met lakzegel
    def __init__(s,l):
        s.l=l;s.v=[];n=0
        for v in l['vellen']:
            h=int(v['hoogte']*H);w=int(h*v.get('verhouding',.72));S=3;r=np.random.default_rng(n+3);pp=(papier(40+n)[:min(H,h),:min(W,w)]*255).astype(np.uint8);im=Image.fromarray(pp).resize((w*S,h*S),Image.BICUBIC).convert('RGBA');d=ImageDraw.Draw(im,'RGBA')
            sh=np.linspace(0,1,h*S)[:,None]*np.linspace(0,1,w*S)[None];g=Image.fromarray((np.clip(.0+.20*sh,0,1)*255).astype(np.uint8));im.paste((60,35,15,255),(0,0),g)
            if v.get('dicht'):
                for a,b in(((0,.0),(.5,.46)),((1,.0),(.5,.46)),((0,1),(.40,.38)),((1,1),(.60,.38))):d.line([(a[0]*w*S,a[1]*h*S),(b[0]*w*S,b[1]*h*S)],fill=(85,55,28,150),width=2*S)
                R=.115*h*S;cx,cy=w*S/2,.47*h*S;p=[(cx+R*(1+.07*np.sin(5*q)+.05*np.sin(9*q+1))*np.cos(q),cy+R*(1+.07*np.sin(5*q)+.05*np.sin(9*q+1))*np.sin(q)) for q in np.linspace(0,2*np.pi,90)]
                d.polygon([(x+3*S,y+4*S) for x,y in p],fill=(40,15,8,110));d.polygon(p,fill=(128,22,18,255));d.ellipse([cx-R*.68,cy-R*.68,cx+R*.68,cy+R*.68],fill=(146,30,24,255),outline=(92,12,10,255),width=2*S);d.arc([cx-R*.9,cy-R*.9,cx+R*.9,cy+R*.9],190,290,fill=(205,92,78,190),width=2*S)
            else:
                f=ImageFont.truetype(FT,int(h*.21*S));tx=v['tekst'];d.text((w*S/2,h*.13*S),tx,font=f,fill=(44,24,12,235),anchor='mt')
                for j in range(int(v.get('regels',7))):
                    y=h*S*(.44+.063*j);x1=w*S*(.86 if j<v.get('regels',7)-1 else .5);X=np.arange(w*S*.14,x1,3*S);Y=y+np.cumsum(r.normal(0,.5*S,len(X)))*.25+1.1*S*np.sin(X/(2.3*S)+r.uniform(0,6))*r.uniform(.5,1,len(X))
                    al=np.repeat(r.random(len(X)//9+1)>.16,9)[:len(X)]
                    for q in range(len(X)-1):
                        if al[q]:d.line([(X[q],Y[q]),(X[q+1],Y[q+1])],fill=(70,42,22,120),width=S)
            im=im.rotate(v['draai'],expand=True,resample=Image.BICUBIC).resize([max(1,z//S) for z in im.rotate(v['draai'],expand=True).size],Image.LANCZOS);s.v.append((v,im));n+=1
    def op(s,c,t):
        Z=1+s.l.get('groei',.0)*max(0,t-s.l['vellen'][0]['van'])
        for v,im in s.v:
            if t<=v['van']:continue
            e=min(1,(t-v['van'])/v.get('duur',.55));e=1-(1-e)**3;px=W/2+(v['x']*W-W/2)*Z;py=H/2+(v['y']*H-H/2)*Z+(1-e)*H*.75;w,h=im.width*Z,im.height*Z;hg=1-e
            o=np.asarray(im.transform((W,H),Image.AFFINE,(1/Z,0,-(px-w/2)/Z,0,1/Z,-(py-h/2)/Z),Image.BICUBIC)).astype(np.float32)/255;a=o[...,3:]
            q=nd.shift(nd.gaussian_filter(a[::4,::4,0],(2.5+8*hg)*U),((2.2+9*hg)*U,(2.6+7*hg)*U),order=1);q=nd.zoom(q,4,order=1)[:H,:W,None];dm=1
            if 'dim' in v:dm=1-(1-v['dim'][2])*float(ss(t,v['dim'][0],v['dim'][1]))
            c=c*(1-.62*q);c=c*(1-a)+np.clip(o[...,:3],0,1)*C(.98,.90,.77)*dm*a
        return c
PAP=papier();SO={'foto':Foto,'bijschrift':Bijschrift,'vellen':Vellen,'verf':Verf,'voorwerp':Los,'tekst':Tekst};KL={}
begin=lambda l:l['van'] if 'van' in l else l['tijden'][0][0] if 'tijden' in l else min(v['van'] for v in l['vellen'])
def laag(n,t):       # lagen pas maken als ze in beeld komen, en daarna weer opruimen
    l=PL['lagen'][n]
    if t<begin(l):return None
    if t>l.get('eind',1e9):KL.pop(n,None);return None
    if n not in KL:KL[n]=SO[l['soort']](l)
    return KL[n]
FR=[int(v) for v in A[A.index('--beelden')+1].split(',')] if '--beelden' in A else list(range(NF))
if '--deel' in A:k,n=map(int,A[A.index('--deel')+1].split('/'));FR=FR[k::n]
for f in FR:
    c=PAP
    for n in range(len(PL['lagen'])):
        l=laag(n,f/FPS)
        if l:c=l.op(c,f/FPS)
    Image.fromarray((np.clip(c,0,1)*255+.5).astype(np.uint8)).save(f'{OUT}/{f:04d}.png')
print('KLAAR',len(FR),flush=True)
