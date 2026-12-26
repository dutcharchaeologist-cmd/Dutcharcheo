#!/bin/bash
# proef.sh MODULE UIT BREEDTE KOLOMMEN DEEL beeld beeld ... : een paar losse beelden met twee rekenaars tegelijk, en daarna een vel (UIT_vel.jpg)
cd /tmp/claude-0/s/482401277063/scratchpad/kaap/film; export NODE_PATH=$(npm root -g); M=$1; U=$2; B=$3; K=$4; D=$5; shift 5; L=("$@"); n=${#L[@]}; h=$(((n+1)/2)); rm -rf ./$U; T=${T:-112}
a=$(IFS=,; echo "${L[*]:0:$h}"); b=$(IFS=,; echo "${L[*]:$h}")
(timeout $T node render.js $M $U $a $B "deel=$D" 2>&1 | grep "FOUT\|rror" | grep -v 404 | cut -c1-900) & [ -n "$b" ] && (timeout $T node render.js $M $U $b $B "deel=$D" 2>&1 | grep "FOUT\|rror" | grep -v 404 | cut -c1-900) & wait
[ "$(ls $U 2>/dev/null | grep -c jpg$)" -gt 0 ] && /tmp/claude-0/s/482401277063/scratchpad/map3d/v/bin/python vel.py $U $K $((1920/K)) || echo "geen beelden"
