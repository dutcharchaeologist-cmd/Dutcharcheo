#!/bin/bash
# klein.sh MODULE UIT VAN TOT BREEDTE N : reken een stuk met N rekenaars en maak er een filmpje van
cd "$(dirname "$0")"; export NODE_PATH=$(npm root -g); M=$1;U=$2;A=$3;B=$4;W=$5;N=${6:-3}; mkdir -p $U
for i in $(seq 0 $((N-1))); do (for r in 1 2 3; do node render.js $M $U $i/$N/$A/$B $W >> $U.log 2>&1 && break; done) & done; wait
ffmpeg -y -loglevel error -framerate 24 -start_number $A -i $U/%05d.jpg -c:v libx264 -crf 20 -pix_fmt yuv420p $U.mp4; echo "KLAAR $(ls $U | wc -l) $(date +%T)"
