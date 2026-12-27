# kijklos.py UIT f:rij:kolom ... : uitsnede rond het vak voor f-1,f,f+1 ; twee plekken per rij
import sys
from PIL import Image,ImageDraw
D='/tmp/claude-0/s/482401277063/scratchpad/kaap/film/';exec(open(D+'stukken5.py').read())
def pad(f):
    q=[q for q in STUK if q[1]<=f<q[2]][-1];return '%s%s/%05d.jpg'%(D,q[0],f-(q[3] if len(q)>3 else q[1]))
L=[x.split(':') for x in sys.argv[2:]];n=(len(L)+1)//2;W=Image.new('RGB',(1920,185*n));d=ImageDraw.Draw(W)
for i,(f,y,c) in enumerate([tuple(map(int,x)) for x in L]):
    X=(i%2)*960;Y=(i//2)*185;cx,cy=c*120+60,y*120+60;x0=min(max(0,cx-320),1280);y0=min(max(0,cy-180),720)
    for k,o in enumerate((-1,0,1)):
        im=Image.open(pad(f+o)).convert('RGB').crop((x0,y0,x0+640,y0+360)).resize((320,180),Image.LANCZOS);W.paste(im,(X+k*320,Y));d.text((X+k*320+4,Y+3),'%d'%(f+o),fill=(255,230,80));d.rectangle((X+k*320+(cx-60-x0)//2,Y+(cy-60-y0)//2,X+k*320+(cx+60-x0)//2,Y+(cy+60-y0)//2),outline=(255,60,60))
W.save(sys.argv[1],quality=90)
