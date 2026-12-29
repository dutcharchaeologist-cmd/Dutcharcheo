# proefstuk.py UIT.mp4 : losse proefstukken achter elkaar, met stem, bronregel en een korte zwarte overgang (geen onderdeel van de film zelf)
import sys,subprocess,os,numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy import ndimage as nd
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.abspath(__file__)));UIT=sys.argv[1]
# map, eerste en laatste beeld, bronregel
L=[('hkud3',2296,2474,'Illustrative reconstruction. Table Mountain from modern elevation data.'),
('kam1',3040,3181,"Her words: the Commander's journal, 21 June 1658. Our translation. Illustrative scene."),
('stg1',3398,3531,"After the Commander's journal, March 1658. Illustrative reconstruction."),
('veil2',7226,7372,'After M.D. Teenstra, eyewitness, 1825. Illustrative reconstruction.'),
('trk2',7992,8131,'Relief from modern elevation data. Illustrative scene.')]
ss=lambda x,a,b:(lambda t:t*t*(3-2*t))(float(np.clip((x-a)/(b-a),0,1)))
F=ImageFont.truetype('tex/LibreCaslonText_wght.ttf',27);F.set_variation_by_axes([430])
def regel(s):
    m=80;asc,des=F.getmetrics();x=m;W=int(F.getlength(s)+.5*len(s))+2*m;im=Image.new('L',(W,asc+des+2*m),0);d=ImageDraw.Draw(im)
    for i,c in enumerate(s):d.text((x,m),c,font=F,fill=255);x+=F.getlength(s[:i+1])-F.getlength(s[:i])+.5
    a=np.asarray(im).astype(np.float32)/255;return a,np.clip(nd.gaussian_filter(a,17)*2.2+nd.gaussian_filter(a,5)*.75,0,1),m
R=[regel(q[3]) for q in L]
def beeld(k):
    i,f=k;d,a,b,_=L[i];c=np.asarray(Image.open(f'{d}/{f:05d}.jpg').convert('RGB')).astype(np.float32)/255;t=(f-a)/24;n=(b-a)/24;T,S,m=R[i];h,w=T.shape;X,Y=1920-64-w+m,1080-74-m;q=ss(t,1.0,1.6)*(1-ss(t,n-.9,n-.45))
    if q>0:
        y1,x1=min(1080,Y+h),min(1920,X+w);sl=(slice(0,y1-Y),slice(0,x1-X));k_=c[Y:y1,X:x1];k_*=1-S[sl][...,None]*q*.62;k_+=(np.array((1.,.978,.925),np.float32)-k_)*(T[sl]*q)[...,None]*.92
    v=ss(t,0,.30)*(1-ss(t,n-.30,n-.02));c=c*v**1.5
    return (np.clip(c,0,1)*255+.5).astype(np.uint8).tobytes()
K=[(i,f) for i,q in enumerate(L) for f in range(q[1],q[2])]
# geluid: de stem op precies dezelfde tijden
import wave
w=wave.open('vo.wav');sr,ch,sw=w.getframerate(),w.getnchannels(),w.getsampwidth();A=np.frombuffer(w.readframes(w.getnframes()),{2:np.int16,4:np.int32}[sw]).reshape(-1,ch).astype(np.float64)/{2:32768,4:2**31}[sw];G=[]
for d,a,b,_ in L:
    s=A[round(a/24*sr):round(b/24*sr)].copy();n=int(.05*sr);s[:n]*=np.linspace(0,1,n)[:,None];s[-n:]*=np.linspace(1,0,n)[:,None];G.append(s)
G=np.concatenate(G);o=wave.open('proefstuk.wav','w');o.setnchannels(ch);o.setsampwidth(2);o.setframerate(sr);o.writeframes((np.clip(G,-1,1)*32767).astype(np.int16).tobytes());o.close()
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','24','-i','-','-i','proefstuk.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000','-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart',UIT],stdin=subprocess.PIPE)
with ThreadPoolExecutor(3) as ex:
    for i in range(0,len(K),24):
        for r in ex.map(beeld,K[i:i+24]):p.stdin.write(r)
p.stdin.close();p.wait();print('klaar',UIT,len(K)/24,'s')
