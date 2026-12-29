#!/bin/bash
# lever.sh VERSIE  : zet beelden, tekst en geluid van een versie bij elkaar in de map oplevering
cd "$(dirname "$0")"; V=$1; O=../oplevering; P=/tmp/claude-0/s/482401277063/scratchpad/map3d/v/bin/python
VS=$V BIT=11500k PR=medium $P plakken2.py beeld$V.mp4 0 66.29 && ffmpeg -v error -y -i beeld$V.mp4 -i mix$V.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -movflags +faststart -shortest $O/Opening-V$V.mp4 && ffmpeg -v error -y -i $O/Opening-V$V.mp4 -vf scale=1280:720:flags=lanczos -c:v libx264 -preset medium -crf 23 -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart $O/Opening-V$V-Preview.mp4 && $P keur.py $O/Opening-V$V.mp4 > keur$V.txt; echo "KLAAR $V" >> lever.log
