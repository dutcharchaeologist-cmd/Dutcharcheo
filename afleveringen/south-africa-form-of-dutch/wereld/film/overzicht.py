# overzicht.py UIT MAP:van:tot:stap ... : overzichtsvel van klare beelden, met tijd en gesproken woorden
import sys,json,os
from PIL import Image,ImageDraw,ImageFont
W=json.load(open('woorden.json'));F=ImageFont.truetype('tex/fell.ttf',19);L=[]
for a in sys.argv[2:]:
    m,v,t,s=a.split(':');L+=[(m,f) for f in range(int(v),int(t),int(s)) if os.path.exists(f'{m}/{f:05d}.jpg')]
K=5;B=376;H=212;n=len(L);S=Image.new('RGB',(K*B,((n+K-1)//K)*(H+44)),(18,18,18));d=ImageDraw.Draw(S)
for i,(m,f) in enumerate(L):
    im=Image.open(f'{m}/{f:05d}.jpg');im.draft('RGB',(B*2,H*2));x=(i%K)*B;y=(i//K)*(H+44);S.paste(im.convert('RGB').resize((B-4,H)),(x,y));t=f/24;w=' '.join(q[0] for q in W if t-1.2<=q[1]<t+1.4);d.text((x+3,y+H+1),f'{int(t//60)}:{t%60:04.1f}  {f}',font=F,fill=(255,214,110));d.text((x+3,y+H+20),w[:52],font=F,fill=(210,210,210))
S.save(sys.argv[1],quality=86);print(S.size,n)
