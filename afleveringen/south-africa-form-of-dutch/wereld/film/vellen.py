# vellen.py UIT.jpg KOLOMMEN BREEDTE film1.mp4[=naam] [film2.mp4=naam ...]  : overzichtsvel; bij meer films staan ze per tijdstip naast elkaar
import sys,subprocess,io
from PIL import Image,ImageDraw,ImageFont
from concurrent.futures import ThreadPoolExecutor
U,K,B=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);M=[(q.split('=')+[''])[:2] for q in sys.argv[4:]]
T=[0,2,4,6,7.6,8.9,11.2,13,15,16.6,18.5,21,22.6,24.6,26,28.6,31.9,35,38.8,40.6,42.6,46,48.7,51,53.6,54.4,55,57,60,65]
F='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf';f=ImageFont.truetype(F,max(12,B//30));H=B*9//16
def pak(a):
    m,t=a;d=subprocess.run(['ffmpeg','-v','error','-ss','%.3f'%t,'-i',m,'-frames:v','1','-vf',f'scale={B}:{H}:flags=lanczos','-f','image2pipe','-c:v','png','-'],capture_output=True).stdout;return Image.open(io.BytesIO(d)).convert('RGB')
J=[(m,t) for t in T for m,_ in M]
with ThreadPoolExecutor(3) as ex:P=list(ex.map(pak,J))
n=len(M);k=K if n==1 else n*K;R=(len(T)+K-1)//K if n>1 else (len(J)+k-1)//k;s=Image.new('RGB',(k*B+(0 if n==1 else (K-1)*16),R*(H+4)),(14,14,16));d=ImageDraw.Draw(s)
for i,((m,t),im) in enumerate(zip(J,P)):
    if n==1:x,y=(i%k)*B,(i//k)*(H+4);lab=f'0:{int(t):02d}' if t<60 else f'1:{int(t)-60:02d}'
    else:q=i//n;x,y=(q%K)*(n*B+16)+(i%n)*B,(q//K)*(H+4);lab=f'{M[i%n][1]}  '+(f'0:{int(t):02d}' if t<60 else f'1:{int(t)-60:02d}')
    s.paste(im,(x,y));w=d.textlength(lab,font=f);d.rectangle((x,y,x+w+12,y+B//22),fill=(14,14,16));d.text((x+6,y+3),lab,font=f,fill=(255,214,120))
s.save(U,quality=88);print(U,s.size)
