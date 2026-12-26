# papiervezels voor macro-opnamen: R hoogte, G donkere vezels en spikkels, B wolken. naadloos te herhalen
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as nd
N=2048;rng=np.random.default_rng(8);g=lambda s:(lambda q:(q-q.mean())/q.std())(nd.gaussian_filter(rng.standard_normal((N,N)),s,mode='wrap'))
S=2;H=np.zeros((N,N),np.float32)
def laag(n,l0,l1,b,a):
    im=Image.new('L',(N*S,N*S),0);d=ImageDraw.Draw(im)
    for i in range(n):
        x,y=rng.uniform(0,N*S,2);h=rng.uniform(0,6.283);l=rng.uniform(l0,l1)*S;k=rng.normal(0,1.5)/l;P=[(x,y)];q=14
        for j in range(q):h+=k*l/q+rng.normal(0,.07);x+=np.cos(h)*l/q;y+=np.sin(h)*l/q;P.append((x,y))
        for ox in(-N*S,0,N*S):
            for oy in(-N*S,0,N*S):
                if any(-9<px+ox<N*S+9 and -9<py+oy<N*S+9 for px,py in P):d.line([(px+ox,py+oy) for px,py in P],fill=int(rng.uniform(.45,1)*255),width=b)
    return np.asarray(im.resize((N,N),Image.LANCZOS)).astype(np.float32)/255*a
for n,l0,l1,b,a,s in((5200,60,240,5,.55,1.3),(6200,40,190,4,.65,.9),(5200,50,260,3,.95,.6),(1500,70,300,5,1.2,.8)):H=np.maximum(H*.93,nd.gaussian_filter(laag(n,l0,l1,b,a),s,mode='wrap')+.30*H)
H=H+.10*g(3)+.10*g(14)+.05*g(1);H=(H-np.percentile(H,.5))/(np.percentile(H,99.7)-np.percentile(H,.5));H=np.clip(H,0,1)
D=np.maximum(laag(170,40,200,3,.9),laag(60,8,26,8,1.));D=nd.gaussian_filter(D,.7,mode='wrap');W=np.clip(.5+.16*g(60)+.10*g(22),0,1)
Image.fromarray((np.stack([H,np.clip(D,0,1),W],-1)*255).astype(np.uint8)).save('tex/vezel.png');print(H.mean(),H.std())
Image.fromarray((np.stack([H,np.clip(D,0,1),W],-1)*255).astype(np.uint8)).crop((0,0,900,500)).save('kijkv.png')
