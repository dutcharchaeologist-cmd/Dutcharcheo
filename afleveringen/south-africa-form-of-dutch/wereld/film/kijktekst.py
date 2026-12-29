# kijktekst.py UIT KOL tijd tijd ... : losse filmbeelden met de teksten erop
import sys,os
UIT_,KOL=sys.argv[1],int(sys.argv[2]);TT_=[float(x) for x in sys.argv[3:]];sys.argv=['x','x','0','1'];os.environ.setdefault('VS','5')
s=open('plakken2.py').read();exec(s[:s.index("p=subprocess.Popen")])
B_=1920//KOL;H_=B_*9//16;S=Image.new('RGB',(KOL*B_,((len(TT_)+KOL-1)//KOL)*H_))
def een(t):
    try:return Image.frombytes('RGB',(1920,1080),beeld(int(round(t*24)))).resize((B_-4,H_-4),Image.LANCZOS)
    except Exception as e:print(t,str(e)[:80]);return None
with ThreadPoolExecutor(2) as ex:
    for i,im in enumerate(ex.map(een,TT_)):
        if im:S.paste(im,((i%KOL)*B_,(i//KOL)*H_))
S.save(UIT_,quality=88);print(S.size)
