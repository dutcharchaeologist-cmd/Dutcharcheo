#!/bin/bash
# overzicht.sh MAP STAP BREEDTE [stukken] : een beeld per STAP beelden, van alle stukken, in een map
cd "$(dirname "$0")"; export NODE_PATH=$(npm root -g); mkdir -p $1
python3 -I - "$2" "$4" <<'PY' > $1.lijst
import json,sys
st=int(sys.argv[1]);W=sys.argv[2].split(',') if len(sys.argv)>2 and sys.argv[2] else None
for m,a,b in json.load(open('/tmp/claude-0/s/482401277063/scratchpad/ny/film/stukken.json')):
    if m=='opening' or (W and m not in W):continue
    F=[f for f in range(a-a%st,b,st) if f>=a]
    k=60
    for i in range(0,len(F),k):print(m,','.join(map(str,F[i:i+k])))
PY
cat $1.lijst | xargs -P ${NP:-4} -L 1 bash -c 'for r in 1 2; do node render.js $0 '$1' $1 '$3' > '$1'_$0.log 2>&1 && break; done'
echo KLAAR $(ls $1 | wc -l)
