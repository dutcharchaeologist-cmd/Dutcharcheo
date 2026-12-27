#!/bin/bash
# naad.sh : rekent rond elke naad hetzelfde beeld in beide stukken
cd "$(dirname "$0")"; export NODE_PATH=$(npm root -g); rm -rf ./naden; mkdir naden
python3 -I - > naden/lijst.txt <<'PY'
import json
S=json.load(open('/tmp/claude-0/s/482401277063/scratchpad/ny/film/stukken.json'))
for a,b in zip(S,S[1:]):print(a[0],b[0],b[1])
PY
grep "$1" naden/lijst.txt | xargs -P 4 -L 1 bash -c 'timeout 100 node render.js $0 naden/$2_a $(($2-1)),$2 640 2>&1 | grep -i "fout\|error\|MIST"; timeout 100 node render.js $1 naden/$2_b $2,$(($2+1)) 640 2>&1 | grep -i "fout\|error\|MIST"'
