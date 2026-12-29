#!/bin/bash
# wacht tot alle gewiste beelden er weer zijn
cd /tmp/claude-0/s/482401277063/scratchpad/kaap/film
while :; do n=$(python3 - <<'PY'
import os
D='/tmp/claude-0/s/482401277063/scratchpad/kaap/film/';T=0
for m,a,b in (('e2',1551,1964),('e3',1950,2718),('e4',2714,3336),('e5',3332,6182),('e6',6162,8592),('e7',8592,10840),('e8',10840,13589),('e9',13589,15886),('e10',15886,18984)):
    h=set(os.listdir(D+m));T+=sum(1 for f in range(a,b) if f'{f:05d}.jpg' not in h)
print(T)
PY
); [ "$n" = 0 ] && break; sleep 10; done; echo "alle beelden klaar $(date -u +%T)"
