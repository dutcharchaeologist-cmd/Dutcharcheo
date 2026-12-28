#!/bin/bash
# pool5.sh N RIJ : N rekenaars halen blokken uit de rij ("STUK A B"); een aparte inpakker loopt ernaast, zodat niemand op het inpakken hoeft te wachten
cd "$(dirname "$0")"; export NODE_PATH=$(npm root -g); N=$1; Q=$2; mkdir -p seg blok; rm -f blok/af5
haal(){ flock blok/slot bash -c "l=\$(head -1 '$Q'); [ -n \"\$l\" ] && sed -i 1d '$Q'; echo \"\$l\""; }
werk(){ while :; do read M A B < <(haal); [ -z "$M" ] && break; mkdir -p hd_$M; echo "$(date +%T) [$1] $M $A-$B"
  for r in 1 2 3 4; do node render.js $M hd_$M 0/1/$A/$B 1920 >> hd_$M.log 2>&1 && break; sleep 3; done; done; }
vol(){ python3 -I -c "
import json,os
D='$PWD/'
for m,a,b in json.load(open(D+'stukken.json')):
    if os.path.isdir(D+'hd_'+m) and not os.path.exists(D+'blok/houd_'+m) and sum(x.endswith('.jpg') for x in os.listdir(D+'hd_'+m))==b-a:print(m)"; }
pak(){ while :; do L=$(vol); for M in $L; do nice -n 3 ./inpak.sh $M; done; [ -z "$L" ] && [ -e blok/af5 ] && break; [ -z "$L" ] && sleep 15; done; }
pak & P=$!; W=(); for ((i=1;i<=N;i++)); do werk $i & W+=($!); sleep 2; done; wait "${W[@]}"; touch blok/af5; wait $P; echo "KLAAR $(date +%T)"
