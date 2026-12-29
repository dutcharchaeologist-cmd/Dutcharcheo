# Hele voice-over uit de zeven delen: python stemj.py  ->  voice/vo.wav en voice/woorden.json (tijden in de film)
import json,subprocess,numpy as np
from scipy.io import wavfile
SR=48000;V='/tmp/claude-0/s/482401277063/scratchpad/japan/voice/';D='/tmp/claude-0/s/482401277063/scratchpad/japan/werk/';V0=.6;GAT=1.0
X=[];W=[];T=V0;ST=[]
for i in range(1,8):
    r=subprocess.run(['ffmpeg','-v','error','-i',f'{V}deel-{i}.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],stdout=subprocess.PIPE,check=True).stdout;x=np.frombuffer(r,np.float32)
    ST.append(round(T,3))
    for w in json.load(open(f'{V}deel-{i}.mp3.json')):W.append([w[0],round(T+w[1],2),round(T+w[2],2)])
    X+=[x,np.zeros(int(GAT*SR),np.float32)];T+=len(x)/SR+GAT
x=np.concatenate([np.zeros(int(V0*SR),np.float32)]+X[:-1]);wavfile.write(D+'voice/ruw.wav',SR,(np.clip(x,-1,1)*32767).astype(np.int16))
subprocess.run(['ffmpeg','-v','error','-y','-i',D+'voice/ruw.wav','-af','highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=140:makeup=1.5,loudnorm=I=-17:TP=-2:LRA=8','-ar',str(SR),'-ac','1',D+'voice/vo.wav'],check=True)
json.dump(W,open(D+'voice/woorden.json','w'));json.dump(ST,open(D+'voice/delen.json','w'));print('delen beginnen op',ST,'einde',round(len(x)/SR,2))
