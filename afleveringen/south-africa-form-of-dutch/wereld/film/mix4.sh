#!/bin/bash
# mix4.sh : het geluid van de hele film in stukken, daarna een vaste sterkte over het geheel (-14 LUFS, piek onder -1 dB)
cd /tmp/claude-0/s/482401277063/scratchpad/kaap/film; P=/tmp/claude-0/s/482401277063/scratchpad/map3d/v/bin/python; mkdir -p mx; rm -f mx/klaar
for i in 0 1 2 3 4 5 6 7; do a=$((i*100)); b=$((a+100)); [ $i = 7 ] && b=791; VS=4 nice -n 10 $P mengen4.py mx/$i.npy $a $b; done > mx/log.txt 2>&1
nice -n 10 $P - >> mx/log.txt 2>&1 <<'PY'
import numpy as np,subprocess,re
from scipy.io import wavfile
from scipy import signal as sg
R=48000;y=np.concatenate([np.load('mx/%d.npy'%i) for i in range(8)]);y=y[:791*R]
wavfile.write('mx/ruw.wav',R,y.astype(np.float32))
def meet(f):
    r=subprocess.run(['ffmpeg','-hide_banner','-i',f,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr;s=r[r.rindex('Summary'):];return float(re.search(r'I:\s+(-?[\d.]+)',s).group(1)),float(re.search(r'Peak:\s+(-?[\d.]+)',s).group(1)),float(re.search(r'LRA:\s+(-?[\d.]+)',s).group(1))
I,TP,L=meet('mx/ruw.wav');g=-14-I;print('ruw',I,TP,L,'erbij',round(g,2))
subprocess.run(['ffmpeg','-v','error','-y','-i','mx/ruw.wav','-af','volume=%.2fdB,aresample=192000,alimiter=limit=%.4f:attack=4:release=60:level=disabled,aresample=48000'%(g,10**(-1.6/20)),'-ar','48000','-c:a','pcm_s16le','mix4.wav'],check=True)
print('klaar',meet('mix4.wav'))
PY
touch mx/klaar
