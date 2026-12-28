#!/bin/bash
# inpak.sh STUK... : maakt van de volle beelden een schoon tussenbestand, een overzichtsvel en een flitstest, en ruimt daarna de losse beelden op
cd "$(dirname "$0")"; mkdir -p seg; P=/tmp/claude-0/s/482401277063/scratchpad/map3d/v/bin/python
for M in "$@"; do
 read A B < <(python3 -I -c "
import json
for m,a,b in json.load(open('/tmp/claude-0/s/482401277063/scratchpad/ny/film/stukken.json')):
    if m=='$M':print(a,b)")
 z=$(find hd_$M -name "*.jpg" -size -70k | sort | tr "\n" " "); [ -n "$z" ] && { echo "LEGE beelden in $M: $z (weggehaald, opnieuw rekenen)"; find hd_$M -name "*.jpg" -size -70k -delete; continue; }
 n=$(ls hd_$M/*.jpg | wc -l); [ "$n" == "$((B-A))" ] || { echo "MIST beelden in $M: $n van $((B-A))"; continue; }
 $P flits.py hd_$M $A $B > seg/$M.flits.txt 2>&1
 nice -n 5 ffmpeg -y -loglevel error -framerate 24 -start_number $A -i hd_$M/%05d.jpg -c:v libx264 -preset medium -crf ${CRF:-16} -pix_fmt yuv420p -g 48 seg/$M.mp4
 k=$(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 seg/$M.mp4 | tr -d ',')
 if [ "$k" == "$((B-A))" ]; then rm -r ./hd_$M; echo "$(date +%T) $M klaar, $k beelden, $(du -m seg/$M.mp4 | cut -f1) MB"; else echo "FOUT bij inpakken van $M: $k"; fi
done
