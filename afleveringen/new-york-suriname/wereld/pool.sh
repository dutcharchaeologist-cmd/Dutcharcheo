#!/bin/bash
# pool.sh N RIJ : N rekenaars halen steeds het volgende blok uit de rij (bestand met regels "STUK A B"); klaar stuk wordt vanzelf ingepakt
cd "$(dirname "$0")"; export NODE_PATH=$(npm root -g); N=$1; Q=$2; mkdir -p seg blok
haal(){ flock blok/slot bash -c "l=\$(head -1 '$Q'); [ -n \"\$l\" ] && sed -i 1d '$Q'; echo \"\$l\""; }
werk(){ while :; do read M A B < <(haal); [ -z "$M" ] && break; mkdir -p hd_$M; echo "$(date +%T) [$1] $M $A-$B"
  for r in 1 2 3 4; do node render.js $M hd_$M 0/1/$A/$B 1920 >> hd_$M.log 2>&1 && break; sleep 3; done
  flock blok/pak bash -c "read a b < <(python3 -I -c \"
import json
for m,a,b in json.load(open('/tmp/claude-0/s/482401277063/scratchpad/ny/film/stukken.json')):
    if m=='$M':print(a,b)\"); n=\$(ls hd_$M 2>/dev/null | grep -c jpg\$); if [ \"\$n\" == \"\$((b-a))\" ] && [ ! -e blok/houd_$M ]; then ./inpak.sh $M; fi"
 done; }
for ((i=1;i<=N;i++)); do werk $i & sleep 2; done; wait; echo "KLAAR $(date +%T)"
