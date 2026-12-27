# rijtje.py UIT B x0,y0,x1,y1 f1 f2 ... : dezelfde uitsnede van losse beelden naast elkaar, B kolommen
import sys
from PIL import Image,ImageDraw
D='/tmp/claude-0/s/482401277063/scratchpad/kaap/film/';exec(open(D+'stukken5.py').read())
def pad(f):
    q=[q for q in STUK if q[1]<=f<q[2]][-1];return '%s%s/%05d.jpg'%(D,q[0],f-(q[3] if len(q)>3 else q[1]))
k=int(sys.argv[2]);b=tuple(map(int,sys.argv[3].split(',')));F=[]
for x in sys.argv[4:]:
    if '-' in x:a,c=x.split('-');s=1;c,*r=c.split('/');s=int(r[0]) if r else 1;F+=list(range(int(a),int(c)+1,s))
    else:F.append(int(x))
w=1920//k;h=int(w*(b[3]-b[1])/(b[2]-b[0]));n=(len(F)+k-1)//k;W=Image.new('RGB',(1920,h*n));d=ImageDraw.Draw(W)
for i,f in enumerate(F):
    W.paste(Image.open(pad(f)).convert('RGB').crop(b).resize((w,h),Image.LANCZOS),((i%k)*w,(i//k)*h));d.text(((i%k)*w+5,(i//k)*h+4),str(f),fill=(255,230,80))
W.save(sys.argv[1],quality=90);print(W.size)
