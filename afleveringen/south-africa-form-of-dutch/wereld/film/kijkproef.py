# kijkproef.py UIT KOL MAP tijd ... : proefbeelden (elke resolutie) met de teksten erop
import sys,os
UIT_,KOL,KM=sys.argv[1],int(sys.argv[2]),sys.argv[3];TT_=[float(x) for x in sys.argv[4:]];sys.argv=['x','x','0','1'];os.environ.setdefault('VS','5');s=open('plakken2.py').read();exec(s[:s.index("p=subprocess.Popen")])
H_L=sorted(int(f[:-4]) for f in os.listdir(KM) if f.endswith('.jpg'))
def lees(p):
    f=int(p.split('/')[-1][:-4]);n=min(H_L,key=lambda q:abs(q-f));return np.asarray(Image.open('%s/%05d.jpg'%(KM,n)).convert('RGB').resize((1920,1080),Image.BICUBIC)).astype(np.float32)/255
STUK=[(KM,0,99999,0)];B_=1920//KOL;H_=B_*9//16;S=Image.new('RGB',(KOL*B_,((len(TT_)+KOL-1)//KOL)*H_))
for i,t in enumerate(TT_):S.paste(Image.frombytes('RGB',(1920,1080),beeld(int(round(t*24)))).resize((B_-4,H_-4),Image.LANCZOS),((i%KOL)*B_,(i//KOL)*H_))
S.save(UIT_,quality=88);print(S.size)
