#!/bin/bash
# voorproef.sh STAP BREEDTE nummers... : kleine proefversie van hele scènes, vier rekenaars
cd ../nieuw;S=$1;B=$2;shift 2
for m in "$@";do R=$(python3 -I -c "
import json,sys
L=[r for r in json.load(open('shotlijst.json')) if r['m']==int(sys.argv[1])];a=min(r['t0'] for r in L);b=max(r['t1'] for r in L);S=int(sys.argv[2]);a=int(-(-round(a*24)//S)*S);print(a,round(b*24))" $m $S)
 ./voorbeeld.sh p$m vp $R $B "" $S;echo "p$m $(date -u +%H:%M:%S)";done
