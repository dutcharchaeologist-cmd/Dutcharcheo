#!/bin/bash
# klein.sh MAP BREEDTE N "module van tot stap" ... : snelle kijkversie, N rekenaars tegelijk
cd "$(dirname "$0")"; export NODE_PATH=$(npm root -g); U=$1; B=$2; N=$3; shift 3; mkdir -p $U
for s in "$@"; do set -- $s; seq $2 $4 $3 | awk -v m=$1 'BEGIN{c=0}{l=l (l?",":"") $1;c++;if(c==40){print m,l;l="";c=0}}END{if(l)print m,l}'; done | xargs -P $N -L 1 sh -c 'timeout 900 node render.js $0 '$U' $1 '$B' 2>&1 | grep "FOUT\|rror" | grep -v 404 | cut -c1-300'
echo "KLAAR $U $(ls $U | wc -l)" >> klein.log
