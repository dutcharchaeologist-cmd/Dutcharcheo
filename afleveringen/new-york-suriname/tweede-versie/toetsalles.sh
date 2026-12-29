#!/bin/bash
# toetsalles.sh nummers... : van elk shot twee of drie testbeelden, scène voor scène, daarna een beeldvel
cd ../nieuw
for m in "$@";do
 T=$(python3 -I -c "
import json,sys
for r in json.load(open('shotlijst.json')):
    if r['m']==int(sys.argv[1]):
        a,d=r['t0'],r['t1']-r['t0']
        for k in((.18,.55,.92) if d>4.6 else (.3,.88)):print('%.3f'%(a+k*d),end=' ')" $m)
 ./toets.sh p$m w_p$m "$T" 640
 nice -n 10 ${PY:-python3} vel.py w_p$m vel_p$m.jpg 6 420
 echo "p$m getest $(date -u +%H:%M:%S)"
done
