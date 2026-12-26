cd /tmp/claude-0/s/482401277063/scratchpad/wereld; export NODE_PATH=$(npm root -g); P=../map3d/v/bin/python; date -u
for k in 0 1 2 3; do node render.js fr $k/4 1280 > w$k.log 2>&1 & done; wait; ls fr | wc -l; for k in 0 1; do node render.js fr $k/2 1280 >> w$k.log 2>&1 & done; wait; ls fr | wc -l; date -u
for k in 0 1 2 3; do $P mont3.py uit --deel $k/4 & done; wait; ls uit | wc -l
ffmpeg -v error -y -framerate 24 -i uit/%04d.jpg -i ../tafel/mix.wav -map 0:v -map 1:a -t 56.9 -c:v libx264 -crf 20 -preset medium -pix_fmt yuv420p -c:a aac -b:a 224k -movflags +faststart ../opening-v3.mp4; ls -la ../opening-v3.mp4; date -u; echo WERELD
