#!/bin/bash
# versie 1 en versie 3 naast elkaar, met het geluid van versie 3
cd "$(dirname "$0")"; O=../oplevering; F=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf
ffmpeg -v error -y -i ../opening-V1/Opening-V1.mp4 -i $O/Opening-V3.mp4 -filter_complex "[0:v]scale=960:540:flags=lanczos,drawtext=fontfile=$F:text='Versie 1':x=16:y=14:fontsize=24:fontcolor=white:box=1:boxcolor=black@0.55:boxborderw=8[a];[1:v]scale=960:540:flags=lanczos,drawtext=fontfile=$F:text='Versie 3':x=16:y=14:fontsize=24:fontcolor=white:box=1:boxcolor=black@0.55:boxborderw=8[b];[a][b]hstack=inputs=2[v]" -map "[v]" -map 1:a -c:v libx264 -preset medium -crf 23 -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart -shortest $O/Vergelijking-V1-V3.mp4
/tmp/claude-0/s/482401277063/scratchpad/map3d/v/bin/python vellen.py $O/Opening-V3-Contact-Sheet.jpg 5 512 $O/Opening-V3.mp4
/tmp/claude-0/s/482401277063/scratchpad/map3d/v/bin/python vellen.py $O/Vergelijking-V1-V2-V3.jpg 2 400 ../opening-V1/Opening-V1.mp4="Versie 1" $O/Opening-V2.mp4="Versie 2" $O/Opening-V3.mp4="Versie 3"
echo "KLAAR vergelijking" >> lever.log
