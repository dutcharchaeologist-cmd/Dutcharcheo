# kijkflits.py UIT f:rij:kolom ... : per plek vier beelden naast elkaar (f-2,f-1,f,f+1) met een kader om het vak
import sys
from PIL import Image,ImageDraw
D='/tmp/claude-0/s/482401277063/scratchpad/kaap/film/';exec(open(D+'stukken5.py').read())
def pad(f):
    q=[q for q in STUK if q[1]<=f<q[2]][-1];return '%s%s/%05d.jpg'%(D,q[0],f-(q[3] if len(q)>3 else q[1]))
L=[x.split(':') for x in sys.argv[2:]];W=Image.new('RGB',(1920,270*len(L)));d=ImageDraw.Draw(W)
for r,x in enumerate(L):
    f=int(x[0])
    for k,o in enumerate((-2,-1,0,1)):
        W.paste(Image.open(pad(f+o)).convert('RGB').resize((480,270),Image.LANCZOS),(k*480,r*270));d.text((k*480+6,r*270+4),'%d'%(f+o),fill=(255,230,80))
        if len(x)>2:
            y,c=int(x[1]),int(x[2]);d.rectangle((k*480+c*30,r*270+y*30,k*480+c*30+30,r*270+y*30+30),outline=(255,60,60))
W.save(sys.argv[1],quality=90)
