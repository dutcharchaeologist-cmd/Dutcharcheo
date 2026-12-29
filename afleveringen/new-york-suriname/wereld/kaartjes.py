# kaartjes.py : kaartjes met een vertaling of een getal, gezet in dezelfde letter. geen nagemaakte documenten: het zijn duidelijk moderne kaartjes met de bron eronder
import json,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
from fontTools.ttLib import TTFont
import os
D=(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/')
for a,b in(('fell.woff2','fell.ttf'),('fell-i.woff2','fell-i.ttf')):
    if not os.path.exists(D+b):
        p=D+'tex/'+a
        if os.path.exists(p):f=TTFont(p);f.flavor=None;f.save(D+b)
R=D+('fell.ttf' if os.path.exists(D+'fell.ttf') else 'fell-i.ttf');I=D+'fell-i.ttf'
def kaart(naam,regels,onder=None,w=1900,fs=150,kl=(42,24,16),pad=110,f2=.50):
    F=ImageFont.truetype(R,fs);G=ImageFont.truetype(I,int(fs*f2));d0=ImageDraw.Draw(Image.new('RGB',(8,8)));tw=max(d0.textlength(r,font=F) for r in regels);tw=max(tw,d0.textlength(onder,font=G) if onder else 0);w=int(tw+pad*2);lh=int(fs*1.16);h=int(pad*1.5+lh*len(regels)+(fs*(f2+.22) if onder else 0))
    rg=np.random.default_rng(len(naam));a=np.full((h,w,3),(240,232,212),np.float32);n=cv2.resize(rg.random((h//60+2,w//60+2)).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC);a*=(.965+.06*n)[...,None];a+=rg.normal(0,2.4,(h,w,1));im=Image.fromarray(np.clip(a,0,255).astype(np.uint8));d=ImageDraw.Draw(im);d.rectangle([34,34,w-34,h-34],outline=(138,42,26),width=5)
    y=int(pad*.70)
    for r in regels:d.text(((w-d.textlength(r,font=F))/2,y),r,font=F,fill=kl);y+=lh
    if onder:d.text(((w-d.textlength(onder,font=G))/2,y+int(fs*.10)),onder,font=G,fill=(122,32,22))
    q=np.asarray(im)[...,::-1];cv2.imwrite(D+'tex/%s.jpg'%naam,q,[1,94]);A=np.full((h,w),255,np.uint8);A[:3]=A[-3:]=0;A[:,:3]=A[:,-3:]=0;cv2.imwrite(D+'tex/%s_a.png'%naam,A);json.dump(dict(w=w,h=h),open(D+'tex/%s.json'%naam,'w'));print(naam,w,h)
if __name__=='__main__':
    kaart('p_k_brief74',['“without the hope of receiving','anything in exchange for it”'],'The letter to King Charles II, in English translation')
    kaart('p_k_art6',['“shall be restored to the','former lord and owner”'],'Treaty of Westminster, 1674, article 6, translated')
    kaart('p_k_1757',['“looked upon by many','as a bad exchange”'],'From the page above, London, 1757')
    kaart('p_k_1757b',['“but it now appears,','that we have made','an excellent bargain”'],'The same English page, London, 1757')
    kaart('p_k_vrij',['“recognized as','free people”'],'Proposed peace articles, 1759, translated')
    kaart('p_k_over',['“to bring and','hand over”'],'Proposed peace articles, 1759, article 4, translated')
    kaart('p_k_teneat',['“let each side keep','and possess”'],'Peace of Breda, 1667, article 3, translated')
    kaart('p_n_lenape',['Lenape'],pad=90);kaart('p_n_kalina',['Kali’na'],pad=90);kaart('p_n_lokono',['Lokono'],pad=90)
    kaart('p_k_260',['“two hundred and sixty','thousand guilders”'],'Sale of Suriname, 1682, as printed in 1770, translated')
    kaart('p_k_200',['Each mark: 1,000 people'],'About 213,000 in total, 1668 to 1830',fs=130,f2=.70);kaart('p_k_300',['“three hundred guilders”'],'Bill of exchange, abolition payments, 1863, translated',f2=.56)
