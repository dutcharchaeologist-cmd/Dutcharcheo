#!/bin/bash
# filmbeeld.sh NAAM BRON VAN DUUR BREEDTE [filter] : knipt een stukje echt archiefbeeld in losse beelden van 24 per seconde
D=/tmp/claude-0/s/482401277063/scratchpad/ny/film/tex/f_$1; mkdir -p $D; F=${6:-null}
ffmpeg -y -v error -ss $3 -t $4 -i "$2" -an -vf "$F,fps=24,scale=$5:-2:flags=lanczos" -q:v 3 $D/%05d.jpg
N=$(ls $D | grep -c jpg); W=$(ffprobe -v error -show_entries stream=width,height -of csv=p=0 $D/00001.jpg); echo "{\"n\":$N,\"fps\":24,\"w\":${W%,*},\"h\":${W#*,}}" > $D/info.json; cat $D/info.json
