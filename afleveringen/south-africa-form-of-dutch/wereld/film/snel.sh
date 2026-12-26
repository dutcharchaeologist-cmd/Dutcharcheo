#!/bin/bash
# snel.sh MODULE MAP VAN TOT STAP BREEDTE [extra] : een stuk renderen op de achtergrond, meldt zich in snel.log
cd /tmp/claude-0/s/482401277063/scratchpad/kaap/film; export NODE_PATH=$(npm root -g); mkdir -p $2
timeout 1500 node render.js $1 $2 $(seq -s, $3 $5 $(($4-1))) $6 "$7" 2>&1 | grep "FOUT\|rror" | grep -v 404 | cut -c1-300 >> snel.log; echo "$(date +%T) $1 $2 $3-$4 klaar: $(ls $2 | wc -l)" >> snel.log
