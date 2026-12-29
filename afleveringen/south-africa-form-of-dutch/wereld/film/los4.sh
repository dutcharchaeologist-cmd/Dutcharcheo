#!/bin/bash
# los4.sh : stem en geluiden als losse sporen, even hard als in de film, zodat de maker er muziek onder kan zetten
cd /tmp/claude-0/s/482401277063/scratchpad/kaap/film; P=/tmp/claude-0/s/482401277063/scratchpad/map3d/v/bin/python; mkdir -p mx
for i in 0 1 2 3 4 5 6 7; do a=$((i*100)); b=$((a+100)); [ $i = 7 ] && b=791; echo "$i $a $b"; done | xargs -P ${PAR:-2} -L 1 sh -c 'LOS=1 VS=4 nice -n 10 '$P' mengen4.py mx/$0.npy $1 $2'
nice -n 10 $P - <<'PY'
import numpy as np,re,subprocess
from scipy.io import wavfile
R=48000;g=float(re.search(r'erbij (-?[\d.]+)',open('mx/log.txt').read()).group(1));print('erbij',g)
for n in ('stem','geluid'):
    y=np.concatenate([np.load('mx/%d_%s.npy'%(i,n)) for i in range(8)])[:791*R]*10**(g/20);print(n,len(y)/R,'piek %.2f'%np.abs(y).max());wavfile.write('mx/%s.wav'%n,R,np.clip(y,-1,1).astype(np.float32))
    subprocess.run(['ffmpeg','-v','error','-y','-i','mx/%s.wav'%n,'-c:a','libmp3lame','-b:a','256k','../oplevering/How-Dutch-Became-Afrikaans-%s.mp3'%{'stem':'losse-stem','geluid':'losse-geluiden'}[n]],check=True)
PY
rm -f mx/*_stem.npy mx/*_geluid.npy; ls -la ../oplevering | grep losse
