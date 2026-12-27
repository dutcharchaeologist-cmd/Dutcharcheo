#!/bin/bash
# stel.sh NAAM [van tot] : film samenstellen: beelden met teksten in stukken van 100 s (3 tegelijk), dan in een keer aan elkaar met het geluid, plus een 720p-voorproef
cd /tmp/claude-0/s/482401277063/scratchpad/kaap/film; P=/tmp/claude-0/s/482401277063/scratchpad/map3d/v/bin/python; N=$1; D=stuk5; mkdir -p $D
een(){ i=$1; a=$((i*100)); b=$((a+100)); [ $i = 7 ] && b=791; [ -f $D/$i.ok ] && return; VS=5 PR=medium CRF=${CRF:-17} nice -n 6 $P plakken2.py $D/$i.mp4 $a $b && touch $D/$i.ok; }
export -f een; export P D CRF
printf '%s\n' ${STUKKEN:-0 1 2 3 4 5 6 7} | xargs -P ${PAR:-3} -I{} bash -c 'een {}' > $D/log.txt 2>&1
for i in 0 1 2 3 4 5 6 7; do [ -f $D/$i.ok ] || { echo "stuk $i mist"; exit 1; }; done
for i in 0 1 2 3 4 5 6 7; do echo "file '$i.mp4'"; done > $D/lijst.txt
ffmpeg -v error -y -f concat -safe 0 -i $D/lijst.txt -i mix4.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -t 791 -movflags +faststart ../oplevering/$N.mp4 && echo "klaar $N"
ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,duration -of csv=p=0 ../oplevering/$N.mp4
