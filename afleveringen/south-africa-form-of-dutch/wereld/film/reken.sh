#!/bin/bash
# reken.sh MODULE UITMAP VAN TOT [BREEDTE] [EXTRA]   : vier rekenaars naast elkaar, hervat vanzelf wat nog mist
cd "$(dirname "$0")"; export NODE_PATH=$(npm root -g); M=$1; U=$2; A=$3; B=$4; W=${5:-1920}; X=${6:-}; mkdir -p "$U"
for poging in 1 2 3 4 5 6; do
  for k in 0 1 2 3; do node render.js $M $U $k/4/$A/$B $W "$X" >> "$U.log" 2>&1 & sleep 1.5; done; wait
  n=0; for ((f=A;f<B;f++)); do [ -s "$U/$(printf %05d $f).jpg" ] || n=$((n+1)); done; echo "poging $poging, mist $n $(date +%T)" >> "$U.log"; [ $n = 0 ] && break
done; echo AF >> "$U.log"
