# naden.py UIT f1-f2/stap ... : samengestelde beelden (met teksten) zoals ze in de film komen
import sys,os
os.environ.setdefault('VS','5');A_=sys.argv[:];sys.argv=['x','/dev/null','0','1'];s=open('plakken2.py').read();i=s.index('def beeld(f):');j=s.index('\n',s.index('return',i));
# neem alles tot en met de functie beeld
k=s.find('\nif __name__',i);k=k if k>0 else s.find('\np=subprocess',i);k=k if k>0 else s.find('\nwith ',i);k=k if k>0 else s.find('\nP=',i)
exec(s[:k] if k>0 else s[:j]);from PIL import Image,ImageDraw
F=[]
for x in A_[2:]:
    a,b=x.split('-');b,*r=b.split('/');F+=list(range(int(a),int(b)+1,int(r[0]) if r else 1))
n=(len(F)+5)//6;W=Image.new('RGB',(1920,180*n));d=ImageDraw.Draw(W)
for i,f in enumerate(F):
    b=beeld(f);b=b if isinstance(b,np.ndarray) else np.frombuffer(b,np.uint8).reshape(1080,1920,3);b=(np.clip(b,0,1)*255).astype(np.uint8) if b.dtype!=np.uint8 else b
    W.paste(Image.fromarray(b).resize((320,180),Image.LANCZOS),((i%6)*320,(i//6)*180));d.text(((i%6)*320+4,(i//6)*180+3),str(f),fill=(255,230,80))
W.save(A_[1],quality=90);print(W.size)
