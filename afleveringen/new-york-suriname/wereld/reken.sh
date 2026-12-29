#!/bin/bash
# reken.sh N STUK A B [STUK A B ...] : rekent losse beeldreeksen in volle kwaliteit met N rekenaars tegelijk; bestaande beelden blijven staan, dus altijd veilig opnieuw te starten
cd "$(dirname "$0")"; export NODE_PATH=$(npm root -g); N=$1; shift
while [ $# -ge 3 ]; do M=$1; A=$2; B=$3; shift 3; mkdir -p hd_$M; echo "$(date +%T) $M $A-$B"
 for ((i=0;i<N;i++)); do (for r in 1 2 3 4; do node render.js $M hd_$M $i/$N/$A/$B 1920 >> hd_$M.log 2>&1 && break; done) & done; wait
 n=0; for ((f=A;f<B;f++)); do [ -s hd_$M/$(printf %05d $f).jpg ] && n=$((n+1)); done; echo "$(date +%T) $M $n van $((B-A))"
done; echo KLAAR
