"""Twee films waarin hetzelfde voorwerp staat, in elkaar laten overlopen. python zwenk.py PLAN.json UITMAP [--beelden|--deel k/n]"""
import sys,os,json,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy import ndimage as nd
A=sys.argv;L=json.load(open(A[1]));BS=os.path.dirname(os.path.abspath(A[1]));OUT=A[2];os.makedirs(OUT,exist_ok=True);W,H=1280,720;FPS=24;NF=int(L['seconden']*FPS)
def film(f):
    r=subprocess.run(['ffmpeg','-v','error','-i',os.path.join(BS,f),'-vf',f'fps={FPS},scale={W}:{H}:flags=lanczos','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE,check=True).stdout;return np.frombuffer(r,np.uint8).reshape(-1,H,W,3)
V1,V2=film(L['film1']),film(L['film2']);ss=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
C=lambda p:complex(*p);p1,q1=map(C,L['lijn1']);p2,q2=map(C,L['lijn2']);g=(q2-p2)/(q1-p1);m1,m2=(p1+q1)/2,(p2+q2)/2     # scherm -> film2: z=m2+(s-m1)*g
f1,f2=L['begin1'],L['begin2'];tm=L['match'];lg=np.log(g)
def beeld2(t):
    e=float(np.clip((t-tm)/L['uitzoomen'],0,1));e=e**3*(e*(6*e-15)+10);h=np.exp(lg*(1-e));c=(m2+(complex(W/2,H/2)-m1)*g);k0=abs(g);mid=complex(W/2,H/2);c=mid+(c-mid)*(1-abs(h))/(1-k0)
    s=max(0,t-tm-.1);v=L.get('tempo2',.8);n=f2+FPS*v*(s-1.0*(1-np.exp(-s/1.0)));im=Image.fromarray(V2[int(np.clip(n,0,len(V2)-1))]);o=c-mid*h
    return np.asarray(im.transform((W,H),Image.AFFINE,(h.real,-h.imag,o.real,h.imag,h.real,o.imag),Image.BICUBIC)).astype(np.float32)/255
el=np.hypot((xx-m1.real-10)/L['houd'][0],(yy-m1.imag+L['houd'][2])/L['houd'][1]);hs=nd.gaussian_filter((el<1).astype(np.float32),45)
F=ImageFont.truetype(os.path.join(BS,L.get('letter','EBGaramond-Italic.ttf')),22)
def bij(s):
    im=Image.new('L',(W,H));d=ImageDraw.Draw(im);d.text((W-24-d.textlength(s,font=F),H-44),s,font=F,fill=195);return np.asarray(im).astype(np.float32)[...,None]/255
B1,B2=bij(L['tekst1']),bij(L['tekst2'])
for f in ([int(v) for v in A[A.index('--beelden')+1].split(',')] if '--beelden' in A else (lambda k,n:range(NF)[k::n])(*map(int,(A[A.index('--deel')+1] if '--deel' in A else '0/1').split('/')))):
    t=f/FPS;c=V1[min(len(V1)-1,f1+f)].astype(np.float32)/255
    if t>tm-.9:
        a=ss(t,tm-.9,tm+.05);b=ss(t,tm-.22,tm+.22);w=(a*(1-hs)+b*hs)[...,None];c=c*(1-w)+beeld2(t)*w if t<tm+.4 else beeld2(t)
    k1=1-float(ss(t,tm-1.2,tm-.8));k2=float(ss(t,tm+1.5,tm+2.2));k=B1*k1+B2*k2;c=c*(1-k)+np.array([.91,.81,.63],np.float32)*k
    Image.fromarray((np.clip(c,0,1)*255+.5).astype(np.uint8)).save(f'{OUT}/{f:04d}.png')
print('KLAAR',flush=True)
