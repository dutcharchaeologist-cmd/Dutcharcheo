# stemprep.py : de losse stem op de tijd van de video leggen, zonder tikken op de naden. maakt vo.wav (48 kHz) en meet het verschil met de video
import json,numpy as np,subprocess
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.ndimage import uniform_filter1d
L=((__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/')+'../langston/');SR=48000;J=json.load(open(L+'uitlijn.json'))
r=subprocess.run(['ffmpeg','-v','error','-i',L+'stem.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout;s=np.frombuffer(r,np.float32).copy();v=np.fromfile(L+'vid.raw',np.float32).reshape(-1,2).mean(1)
br=[0.]+[b for b,_ in J['breuk']]+[len(s)/SR+1];of=[J['begin']]+[o for _,o in J['breuk']];uit=np.zeros(int(790.5*SR),np.float32);V=[]
for i,o in enumerate(of):
    a,b=int(br[i]*SR),min(len(s),int(br[i+1]*SR));x=s[a:b].copy();n=min(240,len(x)//2);x[:n]*=np.linspace(0,1,n);x[-n:]*=np.linspace(1,0,n)
    # fijn uitlijnen op het monster nauwkeurig, met de luidste twee seconden
    e=uniform_filter1d(x**2,SR//4);m=int(np.argmax(e));q=x[max(0,m-SR):m+SR];p=a+max(0,m-SR)+int(o*SR);w=int(.06*SR);y=v[p-w:p+len(q)+w];d=0
    if len(y)==len(q)+2*w:c=fftconvolve(y,q[::-1],'valid');d=int(np.argmax(c))-w
    V.append(round(d/SR*1000,1));t=a+int(o*SR)+d;uit[t:t+len(x)]+=x
print('fijne verschuiving per stuk in ms',V)
uit=sosfilt(butter(2,65,'high',fs=SR,output='sos'),uit).astype(np.float32)
subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:a','pcm_f32le',((__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/')+'vo.wav')],input=uit.tobytes());print('klaar',len(uit)/SR)
