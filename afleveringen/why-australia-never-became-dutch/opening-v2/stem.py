import json,subprocess,numpy as np
from scipy.io import wavfile
SR=48000;D='/tmp/claude-0/s/482401277063/scratchpad/';K=1.05
BL=[(0,7.02,0),(7.10,11.02,6.72),(11.36,14.42,10.35),(14.62,16.5,13.05),(16.60,20.3,14.8),(20.46,25.72,18.6),(25.82,28.5,23.6),(28.62,32.4,27.0),(32.52,37.1,31.7),(37.42,39.25,36.16-.0),(39.54,43.2,38.05),(43.34,48.1,41.5),(48.34,51.45,46.1),(51.46,55.0,49.5)]
def nieuw(o):          # tijd in de eigen opname -> tijd in de film
    a,b,s=[x for x in BL if x[0]<=o+1e-6][-1];return 3.4+s+(o-a)/K
if __name__=='__main__':
    f="highpass=f=70,atempo=%s,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=140:makeup=2,loudnorm=I=-17:TP=-2:LRA=8"%K
    r=subprocess.run(['ffmpeg','-v','error','-i',D+'voice/eigen.mp3','-af',f,'-ac','1','-ar',str(SR),'-f','f32le','-'],stdout=subprocess.PIPE,check=True).stdout;x=np.frombuffer(r,np.float32);V=np.zeros(int(56.9*SR),np.float32);e=0
    for a,b,s in BL:
        y=x[int(a/K*SR):int(b/K*SR)].copy();n=int(.012*SR);y[:n]*=np.linspace(0,1,n);n=int(.05*SR);y[-n:]*=np.linspace(1,0,n);i=int((3.4+s)*SR);V[i:i+len(y)]+=y;print(round(3.4+s,2),'-',round(3.4+s+len(y)/SR,2),'OVERLAP' if 3.4+s<e-.02 else '');e=3.4+s+len(y)/SR
    wavfile.write(D+'tafel/stem.wav',SR,(np.clip(V,-1,1)*32767).astype(np.int16))
