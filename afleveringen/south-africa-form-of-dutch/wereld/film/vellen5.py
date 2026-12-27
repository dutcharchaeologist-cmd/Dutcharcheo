# vellen5.py UITMAP PROEFMAP van tot stap [extra beelden map:...]: keuringsvellen van proefbeelden, met teksten, tijd en gesproken woorden
import sys,os,json
U_,KM,A_,B_,ST=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]),float(sys.argv[5]);sys.argv=['x','x','0','1'];os.environ.setdefault('VS','5');s=open('plakken2.py').read();exec(s[:s.index("p=subprocess.Popen")])
STUK=[(KM,0,99999,0)]
def lees(p):return np.asarray(Image.open(p).convert('RGB').resize((1920,1080),Image.BICUBIC)).astype(np.float32)/255
W_=json.load(open('woorden.json'));F_=ImageFont.truetype('tex/LibreCaslonText_wght.ttf',15);TT_=[];t=A_;os.makedirs(U_,exist_ok=True)
while t<B_-1e-6:TT_.append(round(t,3));t+=ST
def een(t):
    f=int(round(t*24))
    try:return Image.frombytes('RGB',(1920,1080),beeld(f)).resize((476,268),Image.LANCZOS)
    except Exception as e:return None
with ThreadPoolExecutor(2) as ex:R=list(ex.map(een,TT_))
for i in range(0,len(TT_),24):
    S=Image.new('RGB',(4*480,6*306),(16,16,16));d=ImageDraw.Draw(S)
    for j,t in enumerate(TT_[i:i+24]):
        x,y=(j%4)*480,(j//4)*306;im=R[i+j]
        if im:S.paste(im,(x,y))
        d.text((x+4,y+270),'%d:%04.1f  frame %d'%(int(t//60),t%60,int(round(t*24))),font=F_,fill=(255,214,110));d.text((x+4,y+287),' '.join(q[0] for q in W_ if t-.5<=q[1]<t+ST)[:62],font=F_,fill=(210,210,210))
    p='%s/vel_%03d-%03d.jpg'%(U_,int(TT_[i]),int(TT_[min(len(TT_)-1,i+23)]));S.save(p,quality=87);print(p)
