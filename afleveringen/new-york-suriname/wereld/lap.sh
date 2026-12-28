#!/bin/bash
# lap.sh STUK MAP VAN TOT [VAN TOT]... : vervangt beelden VAN tot TOT (op sleutelbeelden) in seg/STUK.mp4 door de nieuwe beelden uit MAP, zonder de rest opnieuw in te pakken
cd "$(dirname "$0")"; M=$1; H=$2; shift 2; P=${PY:-python3}
read A B < <(python3 -I -c "
import json
for m,a,b in json.load(open('$PWD/stukken.json')):
    if m=='$M':print(a,b)")
T=seg/lap_$M; mkdir -p $T; : > $T/lijst.txt; w=$A; i=0
stuk(){ # bestaande beelden $1 tot $2, kaal overgenomen
 [ "$1" -lt "$2" ] || return 0; i=$((i+1)); ffmpeg -y -v error -ss $(python3 -I -c "print(($1-$A)/24)") -i seg/$M.mp4 -c copy -frames:v $(($2-$1)) $T/$i.mp4; echo "file '$i.mp4'" >> $T/lijst.txt; }
while [ -n "$1" ]; do
 for ((f=$1;f<$2;f++)); do p=$H/$(printf %05d $f).jpg; [ -s $p ] && [ $(stat -c %s $p) -gt 70000 ] || { echo "MIST $p"; exit 1; }; done
 stuk $w $1; i=$((i+1)); ffmpeg -y -v error -framerate 24 -start_number $1 -i $H/%05d.jpg -frames:v $(($2-$1)) -c:v libx264 -preset medium -crf 16 -pix_fmt yuv420p -g 48 $T/$i.mp4; echo "file '$i.mp4'" >> $T/lijst.txt; w=$2; shift 2
done
stuk $w $B
ffmpeg -y -v error -f concat -safe 0 -i $T/lijst.txt -c copy $T/heel.mp4; k=$(ffprobe -v error -count_frames -select_streams v -show_entries stream=nb_read_frames -of csv=p=0 $T/heel.mp4 | tr -d ',')
echo "$M: $k beelden van $((B-A))"; cat $T/lijst.txt | tr '\n' ' '
